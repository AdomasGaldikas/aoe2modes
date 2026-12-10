"""Balance the two competitive CBA variants after their owner-specific graphs exist."""

import re
import tomllib

from AoE2ScenarioParser.datasets.conditions import ConditionId
from AoE2ScenarioParser.datasets.effects import EffectId
from AoE2ScenarioParser.datasets.trigger_lists import DamageClass, Operation

from aoe2modes.lib.cba_backup import configure_scorpion_group

# The arena disables Docks and Monasteries for all eight colors. The installed
# tech tree also exposes these production buildings through regional villagers.
REGIONAL_BANNED_PRODUCERS = (1806, 2119, 2172)  # Fortified Church, Shipyard, Port


def configure_specialists(ctx):
    with (ctx.mode_dir / "mode.toml").open("rb") as handle:
        if not tomllib.load(handle)["specialist_balance"]["enabled"]:
            return
    with (ctx.repo.modes / "cba-specialists.toml").open("rb") as handle:
        settings = tomllib.load(handle)
    stages = settings["hero_boosts"]
    for stage, interval in settings["elite_intervals"].items():
        stages[stage] = {**stages["K3001"], "interval": interval}

    for player in ctx.pm.players[1:9]:
        player.disabled_buildings = sorted(set(player.disabled_buildings) | set(REGIONAL_BANNED_PRODUCERS))

    by_name = {trigger.name: trigger for trigger in ctx.tm.triggers}
    growth = by_name["ge kan"]
    end = settings["leader_growth_end"]
    growth.new_condition.script_call(xs_function="cbaLeaderCanGrow")
    ctx.add_xs(f"bool cbaLeaderCanGrow() {{ return(xsGetGameTime() <= {end}); }}",
               label="opening commander growth window")
    for effect in growth.effects:
        if effect.effect_type == EffectId.CHANGE_OBJECT_ATTACK:
            effect.armour_attack_class = DamageClass.BASE_PIERCE
        if effect.effect_type == EffectId.CHANGE_OBJECT_HP:
            effect.operation = Operation.ADD

    # An explicit selector for each color/owner ensures sparse lobbies receive
    # exactly the same upgrades. Every native stat edit keeps its spawn-pad filter.
    for stage, row in stages.items():
        for color in range(1, 9):
            for owner in range(1, 9):
                name = (f"Hero Milestone S{color} W{owner} K2000" if stage == "K2000"
                        else f"Hero Boost {stage} S{color} W{owner}")
                tier = by_name[name]
                attack, = [e for e in tier.effects if e.effect_type == EffectId.CHANGE_OBJECT_ATTACK]
                hp, = [e for e in tier.effects if e.effect_type == EffectId.CHANGE_OBJECT_HP]
                attack.armour_attack_class = DamageClass.BASE_PIERCE
                attack.armour_attack_quantity = row["attack_bonus"]
                hp.quantity = row["hp_bonus"]
                if "range" in row:
                    reach, = [e for e in tier.effects if e.effect_type == EffectId.CHANGE_OBJECT_RANGE]
                    reach.quantity = row["range"]
                if "interval" in row:
                    timer, = [c for c in tier.conditions if c.condition_type == ConditionId.TIMER]
                    timer.timer = row["interval"]

    messages = ctx.message_manager
    messages.instructions, count = re.subn(
        r"2000 Super Genghis \| 2501 rapid Super Genghis \| 3001 SGK250\s+"
        r"3500 faster SGK250 \| 5000 dual SGK250\.",
        "2000 Super Khan | 2501 Veteran Khan | 3001 Elite Khan\r"
        "3500 faster Elite Khan | 5000 dual Elite Khans. "
        f"Your starting commander gains +5 HP and +3 pierce attack every 8 seconds through {end // 60}:00.",
        messages.instructions,
    )
    if count != 1:
        raise ValueError("CBA hero progression instructions no longer match the inherited ladder")
    configure_scorpion_group(ctx)
