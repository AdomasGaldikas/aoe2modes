"""Embed the same cooperative computer player in both CBA scenarios."""

import tomllib
from dataclasses import dataclass

from AoE2ScenarioParser.datasets.conditions import ConditionId
from AoE2ScenarioParser.datasets.trigger_lists import ObjectClass

from aoe2modes.lib.xs import read_xs


@dataclass(frozen=True)
class Courtyard:
    """Local coordinates start on the Castle line, looking out through the front gates."""

    x: int
    y: int
    dx: int
    dy: int
    castles: tuple[int, ...]
    gates: tuple[int, ...]
    smith: int

    def point(self, side, depth):
        return self.x + self.dx * depth - self.dy * side, self.y + self.dy * depth + self.dx * side

    def plots(self):
        # DE rounds half-tile construction orders up. Whole coordinates
        # keep all eight rotations clear of side walls and leave a central road.
        return tuple(self.point(side, depth) for depth in (10, 15) for side in (-4, 4))

    @classmethod
    def from_units(cls, units):
        castles = [u for u in units if u.unit_const == 82]
        if len(castles) != 4:
            raise ValueError("Expected four original Castles per courtyard")
        x, y = (sum(getattr(u, axis) for u in castles) / 4 for axis in ("x", "y"))
        dx = (x == 19) - (x == 125)
        dy = (y == 19) - (y == 125)
        if abs(dx) + abs(dy) != 1 or (y if dx else x) not in (54, 90):
            raise ValueError("Unexpected arena geometry. Check CBA construction sites")
        gates = [u for u in units if u.unit_const in (64, 88)
                 and dx * (u.x - x) + dy * (u.y - y) == 20.5]
        smith, = [u for u in units if u.unit_const == 103]

        def ordered(group, offsets):
            items = sorted((dx * (u.y - y) - dy * (u.x - x), u.reference_id) for u in group)
            if [offset for offset, _ in items] != offsets:
                raise ValueError("Unexpected Castle or gate row")
            return tuple(ref for _, ref in items)

        return cls(int(x), int(y), dx, dy, ordered(castles, [-6, -2, 2, 6]),
                   ordered(gates, [-4, 0, 4]), smith.reference_id)


def personality(ctx):
    data = ctx.scenario.sections["PlayerDataTwo"]
    source = (ctx.repo.modes / "cba-tactician.per").read_text(encoding="ascii").replace("\n", "\r\n")
    for color in range(1, 9):
        player = ctx.pm.players[color]
        if not player.human:
            raise ValueError(f"P{color} must remain open to a human in the lobby")
        # DE loads the embedded personality for a default AI even when the
        # lobby slot remains switchable. Never force the host to fill a seat.
        player.lock_personality = False
        data.ai_names[color - 1] = "CBA Tactician.ai"
        data.ai_type[color - 1] = 0
        data.ai_files[color - 1].ai_per_file_text = source


# A fixed record per scenario colour. World owners can differ from lobby seats.
FIELDS = """
Owner Bot King Marker Smith University Castle0 Castle1 Castle2 Castle3 Gate0 Gate1 Gate2
Leader LeaderAt LeaderPushUntil LastDamage
Castles Life Damaged Breach GateFocus CastleFocus Scouts Seen Weak Threat Inside Priority
Count Home Ready Phase Since Target Avoid AvoidUntil LastOrder LastFocus Launch Reinforce
Builders BuildAt TrainingAt ResearchAt NextPlot Barracks Range Stable Workshop Foundation
Invaders Mounted Shooters Siege SiegeCount Ping PingUntil HelpUntil PauseUntil Center
Attacks Calls Projects Orders Trained Research Retired Route TargetSince GateDamage
AlarmAt ShelterAt SiegeInside
""".split()


def _geometry(ctx, leader_id):
    rows = []
    all_units = [u for players in ctx.um.units for u in players]
    by_name = {t.name: t for t in ctx.tm.triggers}
    for color in range(1, 9):
        units = ctx.um.units[color]
        base = Courtyard.from_units(units)
        for x, y in base.plots():
            if any(abs(u.x - x) < 2 and abs(u.y - y) < 2 for u in all_units):
                raise ValueError(f"P{color} construction site overlaps a starting object at {(x, y)}")
        prep = by_name[f"Assemble Scorpion Backup P{color}"]
        king, = [c.unit_object for c in prep.conditions
                 if c.condition_type == ConditionId.BRING_OBJECT_TO_AREA]
        if not any(u.unit_const in (434, 838) and u.reference_id == king for u in units):
            raise ValueError(f"Missing Backup King for P{color}")
        marker, = [u.reference_id for u in units if u.unit_const == 548]
        leader, = [u.reference_id for u in units if u.unit_const == leader_id]
        university, = [u.reference_id for u in units if u.unit_const == 209]
        for key, ref in zip(FIELDS[2:13], (king, marker, base.smith, university, *base.castles, *base.gates),
                            strict=True):
            rows.append(f"    tacSet({color}, t{key}, {ref});")
        rows.append(f"    tacSet({color}, tLeader, {leader});")
        for name, x, y in (("Base", base.x, base.y), ("Facing", base.dx, base.dy)):
            rows.append(f"    xsArraySetVector(gTac{name}, {color}, vector({x}, {y}, 0));")
        for plot, (x, y) in enumerate(base.plots()):
            rows.append(f"    xsArraySetVector(gTacPlots, {4 * color + plot}, vector({x}, {y}, -1));")
    return "\n".join(rows)


def configure_ai(ctx):
    with (ctx.mode_dir / "mode.toml").open("rb") as stream:
        settings = tomllib.load(stream)
    if not settings["specialist_balance"]["enabled"]:
        return
    personality(ctx)
    classes = ("ARCHER", "INFANTRY", "CAVALRY", "SIEGE_WEAPON", "CONQUISTADOR", "WAR_ELEPHANT",
               "HERO", "ELEPHANT_ARCHER", "PHALANX", "PETARD", "CAVALRY_ARCHER", "HAND_CANNONEER",
               "TWO_HANDED_SWORDSMAN", "PIKEMAN", "SCOUT", "SPEARMAN", "PACKED_UNIT",
               "UNPACKED_SIEGE_UNIT", "BALLISTA", "RAIDER", "CAVALRY_RAIDER")
    variables = {v.name: v.variable_id for v in ctx.tm.variables}
    rush = "false"
    if "speed_t1seconds" in variables:
        rush = f"xsTriggerVariable({variables['speed_t1seconds'] - 1} + tacTeam(color)) > 0"
    names = "\n".join(f"const int t{field} = {i};" for i, field in enumerate(FIELDS))
    leaders = settings.get("civilization_leaders", {})
    leader_id = leaders["unit_id"] if leaders.get("enabled") else 731
    source = read_xs(ctx.repo.modes / "cba-tactician.xs", {
        "FIELDS": names, "STRIDE": len(FIELDS), "GEOMETRY": _geometry(ctx, leader_id),
        "FIGHTERS": " || ".join(f"kind == {900 + int(ObjectClass[name])}" for name in classes),
        "RUSH": rush,
    })
    if "ramsignaldelivery" in variables:
        for trigger in ctx.tm.triggers:
            if trigger.name.startswith("RAM Signal dispatch — P"):
                trigger.new_effect.script_call(message="tacHearSignal")
        source += f"""
void tacHearSignal() {{
    tacRequest(xsTriggerVariable({variables['ramsignalcursor']}),
               xsTriggerVariable({variables['ramsignaldelivery']}));
}}
"""
    ctx.add_xs(source, label="CBA Tactician computer seats")
    ctx.message_manager.instructions += (
        "\r\rCOMPUTER PLAYERS\rKeep the default AI. It gathers waves, supports allies, defends its own "
        "courtyard and tries to destroy enemy Castles. Its builders stay at home. It never resigns."
    )
