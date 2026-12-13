"""Validate and render per-mode Castle armies using each owner’s actual civilization."""

import re
import tomllib
from dataclasses import dataclass

from AoE2ScenarioParser.datasets.trigger_lists import DamageClass, ObjectAttribute
from AoE2ScenarioParser.datasets.units import UnitInfo

from aoe2modes.config import ModeSpec

_ALTERNATE_FORMS = {
    UnitInfo.IMMORTAL_RANGED.ID: UnitInfo.IMMORTAL_MELEE.ID,
    UnitInfo.ELITE_IMMORTAL_RANGED.ID: UnitInfo.ELITE_IMMORTAL_MELEE.ID,
    UnitInfo.ELITE_RATHA_RANGED.ID: UnitInfo.ELITE_RATHA_MELEE.ID,
    UnitInfo.JANISSARY.ID: UnitInfo.ELITE_JANISSARY.ID,
}


@dataclass(frozen=True)
class FrontlineControl(ModeSpec):
    """Opt in to the pre-change infantry stats for an otherwise identical comparison."""


def control_spec(candidate):
    if candidate.id not in {"ram", "ra_speed"}:
        raise ValueError("The frontline trial supports only RAM and Speed")
    with (candidate.directory.parent / "cba-frontline-trial.toml").open("rb") as stream:
        config = tomllib.load(stream)[candidate.id]
    if candidate.version != config["version"] or config["control"] == candidate.version:
        raise ValueError("Review the frontline trial against the current control version")
    return FrontlineControl(**{**vars(candidate), "version": config["control"]})


def control_rows(rows, baseline, changes):
    """Undo only the two promoted changes, with the original wave settings."""
    result = {r["civilization"]: r.copy() for r in rows}
    seen = set()
    for change in changes:
        civ = change["civilization"]
        if (civ in seen or civ not in result or baseline[civ][0] != change["unit"]
                or result[civ].get("hit_points_bonus", 0) != change["hit_points_bonus"]
                or result[civ].get("melee_armour_bonus", 0) != change["melee_armour_bonus"]
                or type(change["control_hp"]) is not int or change["control_hp"] != 8):
            raise ValueError("Review the two infantry changes before building a control")
        result[civ].update(hit_points_bonus=change["control_hp"], reason=change["control_reason"])
        result[civ].pop("melee_armour_bonus", None)
        seen.add(civ)
    if seen != {4, 29}:
        raise ValueError("Only the Teuton and Malay changes belong in this trial")
    return list(result.values())


def frontline_controls(mode_dir, rows, baseline):
    """Use identical control settings for the generated script and its package manifest."""
    with (mode_dir.parent / "cba-frontline-trial.toml").open("rb") as stream:
        return control_rows(rows, baseline, tomllib.load(stream)["adjustments"])


def _adjustments(ctx, baseline):
    settings = tomllib.loads((ctx.mode_dir / "mode.toml").read_text()).get("civilization_balance", {})
    enabled = settings.get("enabled", False)
    if type(enabled) is not bool:
        raise ValueError("civilization_balance.enabled must be boolean")
    if not enabled:
        return []
    rows = settings.get("adjustments", [])
    if not isinstance(rows, list):
        raise ValueError("Balance adjustments must be a list")
    seen = set()
    allowed = {
        "civilization", "army_cap", "spawn_seconds", "hit_points_bonus", "melee_armour_bonus", "reason",
    }
    for row in rows:
        if not isinstance(row, dict) or set(row) - allowed:
            raise ValueError("Balance rows contain invalid fields")
        civilization = row.get("civilization")
        if type(civilization) is not int or civilization not in baseline or civilization in seen:
            raise ValueError("Balance civilization IDs must be known and unique")
        seen.add(civilization)
        _, old_cap, old_interval = baseline[civilization]
        for field, old in (("army_cap", old_cap), ("spawn_seconds", old_interval)):
            value = row.get(field, old)
            if type(value) is not int or value < 1 or not 0.75 <= value / old <= 1.25:
                raise ValueError(f"Balance {field} must be a positive integer within 25% of baseline")
        bonus = row.get("hit_points_bonus", 0)
        if type(bonus) is not int or not 0 <= bonus <= 20:
            raise ValueError("Balance HP bonus must be an integer from 0 to 20")
        armour = row.get("melee_armour_bonus", 0)
        if type(armour) is not int or armour not in (0, 1) or (armour and baseline[civilization][0] != 1125):
            raise ValueError("Only the reviewed Karambit can receive one point of melee armour")
        reason = row.get("reason")
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("Every balance adjustment needs a reason")
    if seen != set(baseline):
        missing = sorted(set(baseline) - seen)
        raise ValueError(f"Enabled balance table must review every civilization; missing={missing}")
    if isinstance(getattr(ctx, "spec", None), FrontlineControl):
        return frontline_controls(ctx.mode_dir, rows, baseline)
    return rows


def balanced_spawn_rules(ctx, baseline):
    rules = baseline.copy()
    for row in _adjustments(ctx, baseline):
        civilization = row["civilization"]
        unit, cap, interval = baseline[civilization]
        rules[civilization] = (unit, row.get("army_cap", cap), row.get("spawn_seconds", interval))
    return rules


def opening_armour(runtime):
    """Read the per-owner armour grant from the saved scenario, before the first wave."""
    effects = re.findall(
        rf"xsEffectAmount\(cAddAttribute, (\d+), {int(ObjectAttribute.ARMOR)}, (\d+), worldPlayer\);",
        runtime,
    )
    if not effects:
        return {}
    packed = int(DamageClass.BASE_MELEE) * 256 + 1
    if effects != [("1125", str(packed))]:
        raise ValueError("Review the changed Castle army armour grants")
    return {1125: 1}


def opening_defenders(profiles, runtime, *others):
    """Apply grants to a fresh copy of base armour, retaining the caller's civ or unit keys."""
    changes = opening_armour(runtime)
    if any(opening_armour(other) != changes for other in others):
        raise ValueError("Separate the defender tables for RAM and Speed")
    result = {}
    for key, profile in profiles.items():
        uid = profile.get("unit_id", key)
        armour = profile["armour"].copy()
        if uid in changes:
            armour[int(DamageClass.BASE_MELEE)] += changes.pop(uid)
        result[key] = dict(profile, armour=armour)
    if changes:
        raise ValueError("An armour grant has no corresponding Castle defender")
    return result


def render_civilization_balance(ctx, baseline):
    lines = []
    for row in _adjustments(ctx, baseline):
        bonus = row.get("hit_points_bonus", 0)
        armour = row.get("melee_armour_bonus", 0)
        if bonus or armour:
            unit = baseline[row["civilization"]][0]
            # main() executes once, before births, using the actual XS owner/civ.
            # A weapon switch or Elite Janissary research changes the engine object ID.
            # Retain the same flat bonus on those forms, including future births.
            lines.append(f"        if (xsGetPlayerCivilization(worldPlayer) == {row['civilization']}) {{")
            forms = (unit, _ALTERNATE_FORMS[unit]) if unit in _ALTERNATE_FORMS else (unit,)
            for form in forms:
                if bonus:
                    lines.append(f"            xsEffectAmount(cAddAttribute, {form}, "
                                 f"{int(ObjectAttribute.HIT_POINTS)}, {bonus}, worldPlayer);")
                if armour:
                    packed = int(DamageClass.BASE_MELEE) * 256 + armour
                    lines.append(f"            xsEffectAmount(cAddAttribute, {form}, "
                                 f"{int(ObjectAttribute.ARMOR)}, {packed}, worldPlayer);")
            lines.append("        }")
    return "\n".join(lines) + ("\n" if lines else "")
