"""Read the final hero tiers shared by CBA announcements and the white King."""

import re
from collections import defaultdict
from dataclasses import dataclass

from AoE2ScenarioParser.datasets.conditions import ConditionId
from AoE2ScenarioParser.datasets.effects import EffectId
from AoE2ScenarioParser.datasets.trigger_lists import Attribute, DamageClass, Operation

# Display names only. The final native trigger graph supplies kill bands, timers
# and stats, including both independent pads at the last milestone.
_LABELS = {
    200: "Robin Hood",
    400: "Theodoric the Goth",
    600: "Charles Martel",
    800: "Harald Hardrada",
    1000: "Genghis Khan",
    1500: "Genghis Khan",
    2000: "Super Khan",
    2501: "Veteran Khan",
    3001: "Elite Khan",
    3500: "Elite Khan",
    5000: "Dual Elite Khans",
}


def _bonuses(trigger):
    parts = []
    for effect in trigger.effects:
        if effect.effect_type == EffectId.CHANGE_OBJECT_ATTACK:
            if effect.operation != Operation.ADD or effect.armour_attack_class != DamageClass.BASE_PIERCE:
                raise ValueError(f"Unexpected hero attack bonus in {trigger.name}")
            parts.append(f"+{effect.armour_attack_quantity} pierce attack")
        elif effect.effect_type == EffectId.CHANGE_OBJECT_HP:
            if effect.operation != Operation.ADD:
                raise ValueError(f"Unexpected hero HP bonus in {trigger.name}")
            parts.insert(0, f"+{effect.quantity} HP")
        elif effect.effect_type == EffectId.CHANGE_OBJECT_RANGE:
            if effect.operation != Operation.SET:
                raise ValueError(f"Unexpected hero range in {trigger.name}")
            parts.append(f"{effect.quantity} range")
    return ", ".join(parts)


@dataclass(frozen=True)
class HeroTier:
    kills: int
    name: str
    seconds: tuple[int, ...]
    bonus: str


def hero_tiers(triggers):
    # The same streams are emitted for every color/owner pair. Read one copy.
    streams = defaultdict(list)
    for trigger in triggers:
        if not re.fullmatch(r"Hero (?:Milestone S1 W1 K\d+|Boost K\d+[AB]? S1 W1)", trigger.name):
            continue
        kills = [c for c in trigger.conditions if c.condition_type == ConditionId.ACCUMULATE_ATTRIBUTE
                 and c.attribute == Attribute.UNITS_KILLED]
        lower, = [c.quantity for c in kills if not c.inverted]
        upper = [c.quantity for c in kills if c.inverted]
        timer, = [c.timer for c in trigger.conditions if c.condition_type == ConditionId.TIMER]
        streams[lower].append((timer, upper, _bonuses(trigger)))
    if streams.keys() != _LABELS.keys():
        raise ValueError("Update the CBA hero names for the new kill bands")

    thresholds = sorted(streams)
    for index, lower in enumerate(thresholds):
        following = thresholds[index + 1:index + 2]
        pads = sorted(streams[lower])
        bonus = pads[0][2]
        if any(upper != following or stats != bonus for _, upper, stats in pads):
            raise ValueError(f"Inconsistent CBA hero streams at {lower} kills")
        yield HeroTier(lower, _LABELS[lower], tuple(timer for timer, _, _ in pads), bonus)


def next_reward(current, following):
    if current.name == following.name:
        return f"{following.seconds[0]}s spawns"
    return following.name
