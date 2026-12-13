"""One kill ladder and set of opening upgrades for Speed and RAM."""

import tomllib
from dataclasses import dataclass
from pathlib import Path

from AoE2ScenarioParser.datasets.conditions import ConditionId
from AoE2ScenarioParser.datasets.effects import EffectId
from AoE2ScenarioParser.datasets.techs import TechInfo
from AoE2ScenarioParser.datasets.trigger_lists import Attribute, Operation

from aoe2modes.lib.xs import read_xs


@dataclass(frozen=True)
class Progression:
    ages: dict[int, tuple[int, int]]
    opening: tuple[int, ...]
    second: tuple[int, ...]
    second_civs: tuple[int, ...]
    second_seconds: int
    extra: dict[int, tuple[int, ...]]

    def grants(self, civ):
        later = self.second if civ in self.second_civs else ()
        return self.opening + self.extra.get(civ, ()) + later


def progression(modes: Path, civilizations) -> Progression:
    with (modes / "cba-progression.toml").open("rb") as stream:
        config = tomllib.load(stream)
    smith = config["blacksmith"]
    rules = Progression(
        {int(key): tuple(value) for key, value in config["ages"].items()},
        tuple(smith["opening"]), tuple(smith["second"]), tuple(smith["second_civs"]),
        smith["second_seconds"], {int(key): tuple(value) for key, value in config["extra"].items()},
    )
    if set(rules.ages) != set(civilizations):
        raise ValueError("The age table must cover the entire Castle roster")
    if not (set(rules.extra) | set(rules.second_civs)) <= rules.ages.keys():
        raise ValueError("Opening grants reference an unknown civilization")
    if type(rules.second_seconds) is not int or rules.second_seconds <= 0:
        raise ValueError("Extra upgrades require a positive delay")
    for civ, (castle, imperial) in rules.ages.items():
        if type(castle) is not int or type(imperial) is not int or not 0 < castle < imperial:
            raise ValueError(f"Check the Castle and Imperial thresholds for civilization {civ}")
        grants = rules.grants(civ)
        if len(set(grants)) != len(grants) or any(type(t) is not int or t <= 0 or t in (101, 102, 103)
                                                  for t in grants):
            raise ValueError(f"Check the opening grants for civilization {civ}")
    return rules


def _retire_progression(ctx):
    """Prove the imported subgraph is closed before removing it and remapping trigger IDs."""
    graph = ctx.tm.triggers
    targets = {
        t.trigger_id for t in graph
        if any(e.effect_type == EffectId.RESEARCH_TECHNOLOGY and e.technology in (67, 68, 102, 103)
               for e in t.effects)
    }
    sources = {
        t.trigger_id for t in graph
        if any(e.effect_type == EffectId.ACTIVATE_TRIGGER and e.trigger_id in targets for e in t.effects)
    }
    if (len(targets), len(sources)) != (99 + 64 + 8, 59 * 8):
        raise ValueError("Review the changed imported age and Blacksmith graph")
    remove = sources | targets
    links = (EffectId.ACTIVATE_TRIGGER, EffectId.DEACTIVATE_TRIGGER)
    for trigger in graph:
        retired = trigger.trigger_id in remove
        if trigger.trigger_id in sources:
            marker, = trigger.conditions
            if marker.condition_type != ConditionId.RESEARCH_TECHNOLOGY:
                raise ValueError(f"Unexpected age condition in {trigger.name}")
        for condition in trigger.conditions:
            if condition.condition_type == ConditionId.TRIGGER_ACTIVE and condition.trigger_id in remove:
                raise ValueError(f"External age check in {trigger.name}")
        for effect in trigger.effects:
            if effect.effect_type in links:
                if retired != (effect.trigger_id in remove):
                    raise ValueError(f"External link to age logic in {trigger.name}")
            elif retired and effect.effect_type not in (EffectId.RESEARCH_TECHNOLOGY, EffectId.SEND_CHAT):
                raise ValueError(f"Unexpected age effect in {trigger.name}")
    ctx.tm.remove_triggers(sorted(remove))


def _thresholds(rules, column):
    groups = {}
    for civ, pair in rules.ages.items():
        groups.setdefault(pair[column], []).append(civ)
    for kills, civs in sorted(groups.items()):
        for start in range(0, len(civs), 5):
            choices = " || ".join(f"civ == {civ}" for civ in civs[start:start + 5])
            yield f"    if ({choices}) return({kills});"


def _center_credit(ctx):
    # A tribute transfer also produces DE's misleading stone notification.
    graph = {t.name: t for t in ctx.tm.triggers}
    for color in range(1, 9):
        for owner in range(1, 9):
            trigger = graph[f"Center Kills S{color} W{owner}"]
            chat, old = trigger.effects
            if (chat.effect_type != EffectId.SEND_CHAT or old.effect_type != EffectId.TRIBUTE
                    or old.tribute_list != Attribute.UNITS_KILLED or old.target_player != owner):
                raise ValueError(f"Review the center reward for {trigger.name}")
            chat.message = f"Center +{old.quantity} kills | 3 min cooldown"
            trigger.effects = [chat]
            trigger.new_effect.modify_resource(
                quantity=old.quantity, tribute_list=Attribute.UNITS_KILLED, source_player=owner,
                operation=Operation.ADD,
            )


def configure_progression(ctx, *, roster, active_base, world_base, ready):
    with (ctx.mode_dir / "mode.toml").open("rb") as stream:
        if not tomllib.load(stream)["specialist_balance"]["enabled"]:
            return
    rules = progression(ctx.repo.modes, roster)
    # Opening grants and ages use the native civ tree. DE reads this bit
    # when the host selects the scenario and resets the lobby checkbox.
    ctx.scenario.sections["Options"].all_techs = 0
    ctx.message_manager.instructions = ctx.message_manager.instructions.replace(
        "Choose the shared population limit in the lobby before starting.",
        "Check the population shown in game. The scenario may override the lobby limit.",
    )
    # A fixed map needs the same gate tier on all eight fronts. The imported
    # grant was silently skipped on trees without Fortified Wall (e.g. Huns).
    walls, = [trigger for trigger in ctx.tm.triggers if trigger.name == "Research Walls"]
    if (len(walls.effects) != 8 or any(
        e.effect_type != EffectId.RESEARCH_TECHNOLOGY or e.technology != TechInfo.FORTIFIED_WALL.ID
        or e.source_player != owner
        for owner, e in enumerate(walls.effects, 1)
    )):
        raise ValueError("Review the eight opening Fortified Wall grants")
    for effect in walls.effects:
        effect.force_research_technology = 1
    _retire_progression(ctx)
    wrappers = []

    def grant(selector, stage, condition, techs, *, delay=0, enabled=True, notice=""):
        function = f"cba{stage}W{selector}"
        wrappers.append(f"bool {function}() {{ return({condition}); }}")
        gate = ctx.tm.add_trigger(f"CBA {stage} W{selector}", enabled=int(enabled))
        if delay:
            gate.new_condition.timer(timer=delay)
        gate.new_condition.script_call(xs_function=function)
        for tech in techs:
            gate.new_effect.research_technology(source_player=selector, technology=tech)
        if notice:
            gate.new_effect.send_chat(source_player=selector, message=notice)
        return gate

    # Each occupied owner already has a starting Blacksmith. Use the latched
    # Castle-row owner for all grants, including sparse high-numbered slots.
    for slot in range(1, 9):
        grant(slot, "Opening", f"cbaProgressOwner({slot}) > 0", rules.opening)
        for civ, techs in rules.extra.items():
            grant(slot, f"Extra{civ}", f"cbaProgressCiv({slot}) == {civ}", techs)
        grant(slot, "Second", f"cbaSecondSmith({slot})", rules.second, delay=rules.second_seconds,
              notice="Extra Blacksmith upgrades ready")
        castle = grant(slot, "Castle", f"cbaAgeReady({slot}, false)", [102], notice="Castle Age reached")
        imperial = grant(slot, "Imperial", f"cbaAgeReady({slot}, true)", [103], enabled=False, delay=1,
                         notice="Imperial Age reached")
        # A single centre award can cross a threshold. Even a jump straight to
        # Imperial must finish Castle Age before the second effect fires.
        castle.new_effect.activate_trigger(trigger_id=imperial.trigger_id)
    ctx.add_xs(read_xs(ctx.repo.modes / "cba-progression.xs", {
        "READY": ready, "NATIVE": world_base, "ACTIVE": active_base,
        "CASTLE": "\n".join(_thresholds(rules, 0)), "IMPERIAL": "\n".join(_thresholds(rules, 1)),
        "SECOND": " || ".join(f"civ == {civ}" for civ in rules.second_civs),
        "WRAPPERS": "\n".join(wrappers),
    }), label="civilization opening grants and age advancement")
    if ctx.spec.id == "ra_speed":
        _center_credit(ctx)
    ctx.message_manager.loss = "\rDEFEAT\rYour part in this battle has ended."
