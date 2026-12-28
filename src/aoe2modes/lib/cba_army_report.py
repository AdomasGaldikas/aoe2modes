"""Read-only CBA reports on the existing white King with multiplayer selection gates."""

import tomllib

from AoE2ScenarioParser.datasets.buildings import BuildingInfo
from AoE2ScenarioParser.datasets.effects import EffectId
from AoE2ScenarioParser.datasets.trigger_lists import Comparison
from AoE2ScenarioParser.datasets.units import UnitInfo

from aoe2modes.lib.cba_hero_tiers import HeroTier, hero_tiers, next_reward
from aoe2modes.lib.xs import read_xs


def army_briefing(repo, staged):
    if staged:
        return (repo.shared_xs / "lib/cba-army-briefing.xs").read_text(encoding="utf-8").rstrip()
    # Keep the original RA output identical when the staged opening is off.
    return """    string civilizationName = xsArrayGetString(gCbaNameByCiv, civilization);
    if (threshold > 0) {
        xsChatData(
            "[CBA] " + civilizationName + ": first builder pair after " + threshold +
            " building razings; each later razing earns another pair."
        );
    }"""


def _hero_lines(triggers):
    tiers = [HeroTier(0, "No hero waves", (), ""), *hero_tiers(triggers)]
    for i, tier in enumerate(tiers):
        rate = " + ".join(f"{seconds}s" for seconds in tier.seconds)
        label = tier.name + (f" / {rate}" if rate else "")
        if i == len(tiers) - 1:
            yield f'    return(prefix + "{label}" + state);'
        else:
            following = tiers[i + 1]
            upcoming = next_reward(tier, following)
            yield f"    if (kills < {following.kills}) {{"
            yield f'        return(prefix + "{label}" + state + " | " + ({following.kills} - kills)'
            yield f'            + " to {upcoming}");'
            yield "    }"


def _castle_lines(ctx):
    for color in range(1, 9):
        castles = [u.reference_id for u in ctx.um.units[color] if u.unit_const == BuildingInfo.CASTLE.ID]
        if len(set(castles)) != 4 or len(castles) != 4:
            raise ValueError(f"Expected four distinct Castle references for P{color}")
        yield f"    if (color == {color}) {{"
        for ref in castles:
            yield f"        if (cbaReportCastle({ref}, owner)) count = count + 1;"
        yield "    }"


def configure_army_report(ctx, *, active_base, world_base, ready, army_base, hero_base):
    with (ctx.mode_dir / "mode.toml").open("rb") as stream:
        settings = tomllib.load(stream)["army_report"]
    if not settings["enabled"]:
        return
    delay = settings["reminder_seconds"]
    if type(delay) is not int or delay < 1:
        raise ValueError("The army reminder needs a positive delay in seconds")
    by_name = {t.name: t for t in ctx.tm.triggers}
    heroes = "\n".join(_hero_lines(by_name.values()))
    wrappers = []
    for color in range(1, 9):
        units = {u.reference_id for u in ctx.um.units[color] if u.unit_const == UnitInfo.KING.ID}
        function = f"cbaReadReportP{color}"
        wrappers.append(f"void {function}() {{ cbaSelectedReport({color}); }}")
        references = set()
        for owner in range(1, 9):
            # The map gives the white counter to Gaia. Locate it by the existing
            # live counter effect, never by current ownership or the Backup King.
            counter = by_name[f"White King Kills S{color} W{owner}"]
            name, = (e for e in counter.effects if e.effect_type == EffectId.CHANGE_OBJECT_NAME)
            reference, = name.selected_object_ids
            references.add(reference)
            if reference not in units or name.source_player != owner or len(references) != 1:
                raise ValueError(f"Inconsistent white King for P{color}")
            press = ctx.tm.add_trigger(f"Army report select S{color} W{owner}", looping=1)
            press.new_condition.timer(timer=1)
            for base, value in ((world_base, owner), (active_base, 1)):
                press.new_condition.variable_value(variable=base + color - 1, quantity=value,
                                                   comparison=Comparison.EQUAL)
            press.new_condition.object_selected_multiplayer(unit_object=reference, source_player=owner)
            press.new_effect.script_call(message=function)

    source = read_xs(ctx.repo.modes / "cba-army-report.xs", {
        "CASTLES": "\n".join(_castle_lines(ctx)), "HEROES": heroes, "WRAPPERS": "\n".join(wrappers),
        "FIRST_TIER": next(hero_tiers(by_name.values())).kills,
        "ACTIVE": active_base, "READY": ready, "ARMY": army_base, "HERO": hero_base, "DELAY": delay,
    })
    ctx.add_xs(source, label="private Castle and hero report")
    ctx.message_manager.instructions += (
        "\r\rARMY REPORT\rSelect your white King for a private report on Castle waves, military space "
        "and kills to your next age and hero. Deselect for 3 seconds to refresh. Heroes and trained troops "
        "share the military limit except in Spain. Move the Penguin onto snow to pause new heroes."
        "\r\rTEAM PICKS\rChoose different civilizations for full Castle speed. Two, three or four active "
        "players of one civilization on your team add 1, 3 or 6 seconds to their own waves. "
        "Goths wait 10, 11, 13 or 16 seconds. The next timer adjusts when an ally falls. "
        "Enemy picks never count."
    )
