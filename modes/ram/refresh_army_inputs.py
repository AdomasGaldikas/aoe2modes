"""Refresh measurable Feudal combat inputs for the 62 reviewed Castle armies."""

import argparse
import hashlib
import json
from dataclasses import asdict
from pathlib import Path

from AoE2ScenarioParser.datasets.techs import TechInfo
from army_balance import apply_passive_technologies
from genieutils.datfile import DatFile


def refresh(dataset, inventory):
    data = DatFile.parse(dataset)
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
    # Enabled civilization triggers chi, kor and tue in both scenarios' startup graph.
    grants = {
        4: [TechInfo.SQUIRES.ID],
        6: [TechInfo.CHEMISTRY.ID, TechInfo.THUMB_RING.ID],
        18: [TechInfo.CHEMISTRY.ID],
    }
    snapshot = {
        "units": units,
        "techs": [{"civ": t.civ, "effect_id": t.effect_id} for t in data.techs],
        "effects": [{"commands": [asdict(c) for c in e.effect_commands]} for e in data.effects],
    }
    refreshed = apply_passive_technologies(snapshot, grants)
    for row in refreshed.values():
        del row["automatic_tech_candidates"], row["ignore_base_armour"]
    return {
        **inventory,
        "units": refreshed,
        "native_dataset_sha256": hashlib.sha256(dataset.read_bytes()).hexdigest(),
        "native_dataset_version": data.version,
        "source": "Installed stock DE DAT; measured unit definitions, reachable civilization-specific "
        "Feudal bonuses and explicit Chinese, Korean and Teuton startup tech grants.",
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
