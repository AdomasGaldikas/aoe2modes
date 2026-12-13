"""Refresh measurable Feudal combat inputs for the 62 reviewed Castle armies."""

import argparse
import hashlib
import json
from dataclasses import asdict
from pathlib import Path

from army_balance import apply_passive_technologies
from castle_review import verify_castles
from genieutils.datfile import DatFile

from aoe2modes.lib.cba_progression import progression


def attack_timing(data, civ, row):
    """Read the wind-up animation and the primary projectile after startup grants."""
    unit = civ.units[row["unit_id"]]
    attack = unit.type_50
    if not 0 <= attack.attack_graphic < len(data.graphics):
        raise ValueError(f"Missing attack graphic for Castle unit {unit.id}")
    graphic = data.graphics[attack.attack_graphic]
    if (not graphic or graphic.frame_duration <= 0
            or not 0 <= attack.frame_delay < graphic.frame_count):
        raise ValueError(f"Review the attack animation for Castle unit {unit.id}")
    projectile = row["projectile"]
    speed = civ.units[projectile].speed if projectile >= 0 else None
    if (row["range"] > 1) != (speed is not None and speed > 0):
        raise ValueError(f"Review the approach model for Castle unit {unit.id}")
    return dict(frame_delay=attack.frame_delay, frame_seconds=graphic.frame_duration,
                min_range=attack.min_range, projectile_speed=speed)


def use_troop_attack(data, civ, row):
    """Separate the long building shot from Wu's burst. Allow time to finish staggered volleys."""
    unit = civ.units[row["unit_id"]]
    attack, special = unit.type_50, unit.creatable
    if unit.id == 559:
        if row["projectiles"] != 5 or row["secondary_projectile"] < 0:
            raise ValueError("Review the Elite Chu Ko Nu burst after startup technologies")
        staggered_volley(row)
        return
    if unit.id != 1970:
        if special.charge_type == 6 and special.charge_event < 0:
            raise ValueError(f"Check for a second ranged attack on Castle unit {unit.id}")
        return
    if (special.charge_type != 6 or special.charge_event != -4 or special.charge_target != 191
            or special.recharge_rate < 1e12 or special.charge_projectile_unit != row["projectile"]
            or attack.max_range + special.charge_event != attack.displayed_range
            or special.max_total_projectiles != 3 or row["projectiles"] != 1
            or row["secondary_projectile"] != -1 or special.special_graphic < 0):
        raise ValueError("Review the changed Wu Fire Archer troop and building attacks")
    graphic = data.graphics[special.special_graphic]
    if not graphic or graphic.frame_duration <= 0 or not 0 < attack.frame_delay < graphic.frame_count:
        raise ValueError("Review the Fire Archer burst timing")
    row["building_attack"] = dict(range=row["range"], projectiles=row["projectiles"],
                                  reload=row["reload"], timing=row["timing"])
    row["range"] += special.charge_event
    row["projectiles"] = special.max_total_projectiles
    row["timing"] = dict(row["timing"], frame_seconds=graphic.frame_duration)
    staggered_volley(row)
    # The DAT gives this charged burst no separate secondary projectile definition.
    # Keep the estimate visible and test alternatives before tuning. See docs/cba-approaches.md.
    row["secondary_profile"] = dict(row["projectile_profile"], attack={3: 3}, estimated=True)
    row["native_mechanics_note"] = (
        "Three staggered shots against troops. Extra shots modelled at 3 pierce each. "
        "The long single shot is for buildings and ships."
    )


def staggered_volley(row):
    """Estimate command-to-command time when waiting for every arrow."""
    timing = row["timing"]
    timing["extra_delays"] = int(row["projectiles"]) - 1
    timing["base_reload"] = row["reload"]
    row["reload"] += timing["extra_delays"] * timing["frame_delay"] * timing["frame_seconds"]


def projectile_profile(civ, projectile_id, *, secondary=False):
    """Read the projectile reached after startup technologies, including Chemistry."""
    if projectile_id < 0:
        return None
    unit = civ.units[projectile_id]
    if unit is None or unit.id != projectile_id or unit.projectile is None:
        raise ValueError(f"Missing projectile definition {projectile_id}")
    flags = unit.projectile
    profile = {"smart_mode": flags.smart_mode, "hit_mode": flags.hit_mode, "vanish_mode": flags.vanish_mode}
    if secondary:
        profile["attack"] = {a.class_: a.amount for a in unit.type_50.attacks}
        if not profile["attack"]:
            raise ValueError(f"Review empty secondary attack on projectile {projectile_id}")
    return profile


def team_attacks(commands, roster):
    """Restrict direct team attack grants to measured Castle units with the matching attack."""
    result = []
    for cmd in commands:
        if cmd.type != 4 or cmd.c != 9:
            continue
        targets = [
            row for row in roster if row["unit_id"] == cmd.a or (cmd.a == -1 and row["class"] == cmd.b)
        ]
        if targets:
            kind, bonus = divmod(int(cmd.d), 256)
            if cmd.d != int(cmd.d) or not 0 < bonus < 128:
                raise ValueError(f"Review packed team attack modifier {cmd.d}")
            result.append({
                "attack_class": kind, "amount": bonus,
                "unit_ids": sorted(row["unit_id"] for row in targets if kind in row["attack"]),
                "missing_class_ids": sorted(row["unit_id"] for row in targets if kind not in row["attack"]),
            })
    return result


def refresh(dataset, inventory):
    data = DatFile.parse(dataset)
    verify_castles(data.civs)
    units = {}
    if len(data.civs) - 1 != len(inventory["units"]):
        raise ValueError("Review the new civilization roster before refreshing the army screen")
    for key, row in inventory["units"].items():
        civ_id = int(key)
        civ = data.civs[civ_id]
        unit = civ.units[row["unit_id"]]
        if unit is None or unit.id != row["unit_id"]:
            raise ValueError(f"Missing Castle unit for civilization {civ_id}")
        weapon, create = unit.type_50, unit.creatable
        measurements = dict(
            hp=unit.hit_points,
            speed=unit.speed,
            range=weapon.max_range,
            reload=weapon.reload_time,
            attack={a.class_: a.amount for a in weapon.attacks},
            armour={a.class_: a.amount for a in weapon.armours},
            accuracy=weapon.accuracy_percent / 100,
            projectile=weapon.projectile_unit_id,
            projectiles=create.total_projectiles,
            secondary_projectile=create.secondary_projectile_unit,
            splash=weapon.blast_width,
            splash_damage=weapon.blast_damage,
            splash_level=weapon.blast_attack_level,
            bonus_damage_resistance=weapon.bonus_damage_resistance,
            charge=create.max_charge,
            recharge=create.recharge_rate,
            charge_type=create.charge_type,
            collision=max(unit.collision_size_x, unit.collision_size_y),
            collision_size=[unit.collision_size_x, unit.collision_size_y],
            combat_ability=weapon.break_off_combat,
            ignore_armour=bool(weapon.break_off_combat & 1),
            population_per_body=-next(r.amount for r in unit.resource_storages if r.type == 4),
            tech_tree=civ.tech_tree_id,
            team_bonus=civ.team_bonus_id,
        )
        units[civ_id] = {**row, **measurements, "class": unit.class_}
        units[civ_id]["automatic_tech_candidates"] = [
            {"id": i, "required_count": t.required_tech_count, "requirements": t.required_techs}
            for i, t in enumerate(data.techs)
            if t.civ == civ_id and all(location.location_id == -1 for location in t.research_locations)
        ]
    rules = progression(Path(__file__).resolve().parents[1], units)
    grants = {cid: rules.grants(cid) for cid in units}
    snapshot = {
        "units": units,
        "techs": [{"civ": t.civ, "effect_id": t.effect_id} for t in data.techs],
        "effects": [{"commands": [asdict(c) for c in e.effect_commands]} for e in data.effects],
    }
    refreshed = apply_passive_technologies(snapshot, grants)
    for civ_id, row in refreshed.items():
        row["opening_techs"] = list(grants[civ_id])
        row["military_cap_basis"] = "body"
        del row["automatic_tech_candidates"], row["ignore_base_armour"]
        civ = data.civs[civ_id]
        row["projectile_profile"] = projectile_profile(civ, row["projectile"])
        row["secondary_profile"] = projectile_profile(civ, row["secondary_projectile"], secondary=True)
        row["timing"] = attack_timing(data, civ, row)
        use_troop_attack(data, civ, row)
        if row["projectiles"] > 1 and (not row["projectile_profile"] or
                                       (not row["secondary_profile"] and row["unit_id"] != 1001)):
            raise ValueError(f"Review projectile inheritance for Castle unit {row['unit_id']}")
        commands = data.effects[civ.team_bonus_id].effect_commands if civ.team_bonus_id >= 0 else []
        row["team_attacks"] = team_attacks(commands, refreshed.values())
    return {
        **inventory,
        "units": refreshed,
        "native_dataset_sha256": hashlib.sha256(dataset.read_bytes()).hexdigest(),
        "native_dataset_version": data.version,
        "source": "Stock DE DAT with Feudal bonuses, opening Blacksmith and civilization grants, "
        "projectile definitions "
        "and team attack effects that target Castle armies. "
        "Wu uses the troop burst with estimated extra hits.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    reference = Path(__file__).parent / "assets/balance/screen-inputs.json"
    result = refresh(args.dataset, json.loads(reference.read_text(encoding="utf-8")))
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
