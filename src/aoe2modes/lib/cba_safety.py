"""Safety rules shared by the shipping RAM and Speed modes, after lobby remapping."""

import re
from copy import deepcopy

from AoE2ScenarioParser.datasets.conditions import ConditionId
from AoE2ScenarioParser.datasets.effects import EffectId
from AoE2ScenarioParser.datasets.terrains import TerrainId
from AoE2ScenarioParser.datasets.units import UnitInfo

# P3 cell coordinates. Both tiles sit beside the flag pair and clear the rear lane.
PARKING = {UnitInfo.VILLAGER_MALE.ID: (11, 53), UnitInfo.VILLAGER_FEMALE.ID: (11, 55)}
BUILDER_MESSAGE = "Two builders at your rear flags. Use Go to Idle Villager or double-click either one."
KING_HELP = "Move the Backup King to the mark. Wait for the prompt, then return to snow within 12 seconds."
ROUTE_HELP = "Allied route. Enemies are removed on entry."
HAZARD_HELP = "Enemy rear route. Entering units are removed."


def builder_parking(ctx, transform):
    occupied = {(int(u.x), int(u.y)) for group in ctx.um.units for u in group}
    result = {}
    for color in range(1, 9):
        result[color] = {}
        for unit, (x, y) in PARKING.items():
            px, py = transform(color, x, y)
            if (px, py) in occupied or ctx.mm.get_tile(x=px, y=py).terrain_id in TerrainId.water_terrains():
                raise ValueError(f"Blocked rear builder position for P{color}")
            result[color][unit] = (px, py)
    return result


def _area(transform, color, rect):
    a, b = transform(color, *rect[:2]), transform(color, *rect[2:])
    return min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])


def backup_return(ctx, prep, color, transform):
    """Only the actual Backup King can confirm. The white King never enters this chain."""
    mark, = [c for c in prep.conditions if c.condition_type == ConditionId.BRING_OBJECT_TO_AREA]
    area = mark.area_x1, mark.area_y1, mark.area_x2, mark.area_y2
    if area != _area(transform, color, (2, 38, 3, 40)):
        raise ValueError(f"Unexpected Backup King mark for P{color}")
    king, = [u for u in ctx.um.units[color] if u.reference_id == mark.unit_object]
    if (int(king.x), int(king.y)) != transform(color, 0, 39):
        raise ValueError(f"Unexpected Backup King start for P{color}")
    home = _area(transform, color, (0, 38, 1, 40))
    for x in range(home[0], home[2] + 1):
        for y in range(home[1], home[3] + 1):
            tile = ctx.mm.get_tile(x=x, y=y)
            if tile.terrain_id in TerrainId.water_terrains():
                raise ValueError(f"Backup King start for P{color} is water")
            tile.terrain_id = TerrainId.SNOW
            tile.layer = -1
    back = ctx.tm.add_trigger(f"Confirm Scorpion Backup P{color}", looping=1)
    back.conditions = deepcopy(prep.conditions)
    back.condition_order = list(range(len(back.conditions)))
    landing, = [c for c in back.conditions if c.condition_type == ConditionId.BRING_OBJECT_TO_AREA]
    landing.area_x1, landing.area_y1, landing.area_x2, landing.area_y2 = home
    back.new_effect.script_call(message=f"cbaConfirmBackupP{color}")
    return mark.unit_object


def _routes(transform, north):
    # Include the dry, one-cell inside rim and its 2x2 elbow. The previous
    # rectangles ended at 23, leaving a walkable L down row and column 24.
    corners = ((8, 8, 43, 24), (8, 25, 24, 43), (25, 25, 26, 26))
    for c in ((3, 4) if north else (5, 6)):
        for rect in corners:
            yield _area(transform, c, rect)
    # The bridge has two four-wide approaches and a sixteen-wide centre.
    for rect in ((65, 20, 65, 23), (66, 14, 77, 29), (78, 20, 78, 23)):
        yield _area(transform, 3 if north else 5, rect)


def _remove_old_death_zones(ctx):
    old = {t.trigger_id for t in ctx.tm.triggers
           if re.fullmatch(r"No trebs in p[1-8] base(?: \(p[1-8]\))?", t.name)}
    if len(old) != 64:
        raise ValueError("Expected one old Trebuchet rule per Castle row and owner")
    for t in ctx.tm.triggers:
        if any(e.effect_type in (EffectId.ACTIVATE_TRIGGER, EffectId.DEACTIVATE_TRIGGER)
               and e.trigger_id in old for e in t.effects):
            raise ValueError(f"Unexpected reference to a Trebuchet zone in {t.name}")
        if any(c.condition_type == ConditionId.TRIGGER_ACTIVE and c.trigger_id in old for c in t.conditions):
            raise ValueError(f"Unexpected dependency on a Trebuchet zone in {t.name}")
    ctx.tm.remove_triggers(sorted(old))


def protect_rear_routes(ctx, transform):
    _remove_old_death_zones(ctx)
    by_name = {t.name: t for t in ctx.tm.triggers}
    by_name["Allied Route Gate Labels"].effects[0].message = ROUTE_HELP
    by_name["Enemy Route Hazard Labels"].effects[0].message = HAZARD_HELP
    wrappers = []
    for color in range(1, 9):
        # Color determines the side. The native selector only addresses that
        # color's current owner. Cross-check it against the independent XS token.
        check = f"cbaRearOwnerP{color}"
        wrappers.append(f"bool {check}() {{ return(cbaValidRearOwner({color})); }}")
        for owner in range(1, 9):
            trigger = by_name[f"Allied Route Guard P{color} W{owner}"]
            if len(trigger.effects) != 6 or any(e.source_player != owner for e in trigger.effects):
                raise ValueError(f"Unexpected route guard for P{color}")
            trigger.new_condition.script_call(xs_function=check)
            trigger.effects = []
            trigger.effect_order = []
            # Remove by owner, including invulnerable troops, siege and foundations.
            # Never damage any friendly traveller, even after a route endpoint falls.
            for x1, y1, x2, y2 in _routes(transform, north=color > 4):
                trigger.new_effect.remove_object(
                    source_player=owner, object_state=-1, max_units_affected=-1,
                    area_x1=x1, area_y1=y1, area_x2=x2, area_y2=y2,
                )
            notice = by_name[f"Builder Move S{color} W{owner}"]
            chat, = [e for e in notice.effects if e.effect_type == EffectId.SEND_CHAT]
            if chat.source_player != owner:
                raise ValueError("Invalid builder notification owner")
            chat.message = BUILDER_MESSAGE
            gate = by_name[f"Occupied Slot S{color} W{owner}"]
            label, = [e for e in gate.effects if e.effect_type == EffectId.CHANGE_OBJECT_NAME
                      and e.message == "Skorpion King"]
            label.message = "Backup King"
            help_text, = [e for e in gate.effects if e.effect_type == EffectId.CHANGE_OBJECT_DESCRIPTION
                          and "Scorpions" in e.message]
            help_text.message = KING_HELP + " The white King only reports your progress."
    ctx.add_xs("""
bool cbaValidRearOwner(int color = 0) {
    if (color < 1 || color > 8) return(false);
    if (xsTriggerVariable(120 + color) != 1 || xsTriggerVariable(47 + color) != 0) return(false);
    int selector = xsTriggerVariable(39 + color);
    if (selector < 1 || selector > 8) return(false);
    int owner = cbaWorldPlayerForColor(color);
    if (owner < 1 || xsGetPlayerInGame(owner) == false) return(false);
    if (xsGetWorldPlayerId(selector) != owner) return(false);
    return(true);
}
""" + "\n".join(wrappers), label="rear passage owner checks")
    msg = ctx.message_manager
    for old, new in (
        ("Gate entrances remain narrow. Enemy units entering these routes are killed, "
         "even after a teammate is defeated. Use the central battlefield to attack.",
         "Your own and allied bases are safe for all troops, including packed Trebuchets. "
         "Enemy rear shortcuts remove intruders, even after a teammate is defeated. Attack from the arena."),
        ("Move your Skorpion King to the marked side island to call six Scorpions for "
         "50 seconds. Each player can use this backup once.",
         KING_HELP + " Wait to cancel. One use per player.\r\rBUILDERS\r" + BUILDER_MESSAGE),
    ):
        if msg.instructions.count(old) != 1:
            raise ValueError("A player instruction needs updating")
        msg.instructions = msg.instructions.replace(old, new)
