"""Compare the written CBA bans and Rush roster against a local DE installation."""

import argparse
import csv
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path
from statistics import median

from AoE2ScenarioParser.datasets.effects import EffectId
from AoE2ScenarioParser.scenarios.aoe2_de_scenario import AoE2DEScenario
from army_balance import hit_damage

from aoe2modes import toolchain
from aoe2modes.lib.civilization_balance import opening_defenders

CASTLE = 82
COMMAND_POST = 2414
PRODUCERS = {
    12: "Barracks", 87: "Archery Range", 101: "Stable", 49: "Siege Workshop",
    CASTLE: "Existing Castle", COMMAND_POST: "Macedonian Command Post", 2556: "Settlement",
}


def read_rules(path):
    scenario = AoE2DEScenario.from_file(str(path))
    players = scenario.player_manager.players[1:9]
    bans = [
        tuple(frozenset(getattr(player, key)) for key in
              ("disabled_units", "disabled_buildings", "disabled_techs"))
        for player in players
    ]
    if len(players) != 8 or len(set(bans)) != 1:
        raise ValueError(f"Inconsistent starting bans in {path.name}")
    triggers = scenario.trigger_manager.triggers
    # The occupied-slot triggers allow Bombard Towers. Fail closed if a new
    # dynamic production rule would invalidate this static inventory.
    toggles = {(e.object_list_unit_id, e.enabled) for t in triggers for e in t.effects
               if e.effect_type == EffectId.ENABLE_DISABLE_OBJECT}
    if toggles - {(236, 1)}:
        raise ValueError(f"Review conditional production changes: {toggles}")
    runtime, = (t.effects[0].message for t in triggers if t.name == "XS SCRIPT")
    roster = {int(civ): int(unit) for civ, unit in re.findall(
        r"xsArraySetInt\(gCbaUnitByCiv, (\d+), (\d+)\);", runtime,
    )}
    return bans[0], roster, runtime


def catalog(dat_directory):
    """Use playable civilizations only. Some tech-tree unit nodes lack a Node Type."""
    entries = defaultdict(set)
    civs = set()
    for path in sorted((dat_directory / "CivTechTrees").glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        civs.add(data["civ_id"].casefold())
        for item in data["civ_techs_units"]:
            if item.get("Use Type") == "Unit" and item["Node Status"] != "NotAvailable":
                entries[item["Building ID"], item["Node ID"]].add(item["Name"])
    if "magyar" in civs:
        civs.add("magyars")
    for name in ("futuravailableunits", "paphosfutureavailableunits"):
        data = json.loads((dat_directory / f"{name}.json").read_text(encoding="utf-8-sig"))
        for civ, tree in data.items():
            if civ.casefold() not in civs:
                continue
            for building in tree["Buildings"]:
                for item in building.get("Units", []):
                    entries[building["ID"], item["ID"]].add(item["Name"])
    return entries


def combat_unit(unit):
    return bool(unit and unit.type == 70 and unit.type_50 and unit.type_50.attacks)


def support_units(units, entries, bans):
    """Catalog entries need a combat definition and a valid production location."""
    disabled, buildings, _ = bans
    # A disabled Castle cannot be newly built. Four starting Castles still exist.
    available = set(PRODUCERS) - (buildings - {CASTLE})
    for unit_id, unit in enumerate(units):
        if unit_id in disabled or not combat_unit(unit):
            continue
        # The seven Command Post catalog entries are 1 HP menu choices. The
        # corresponding combat definitions refer directly to the same producer.
        for spot in unit.creatable.train_locations:
            building = spot.unit_id
            if building not in available or spot.train_time <= 0:
                continue
            names = entries.get((building, unit_id))
            if not names and building != COMMAND_POST:
                continue
            label = " / ".join(sorted(names)) if names else unit.name
            yield unit_id, building, label, spot.train_time


def validate_roster(civs, roster, bans, rush, hill):
    """Cross-check all Castle definitions, including infantry left by Konniks."""
    if set(roster) != set(range(1, len(civs))) or not set(roster.values()) <= bans[0]:
        raise ValueError("Review missing civilizations or unblocked Castle production")
    for civ_id, unit_id in roster.items():
        units = civs[civ_id].units
        source = units[unit_id]
        if not combat_unit(source):
            raise ValueError(f"Missing Castle unit {unit_id} for civilization {civ_id}")
        forms = [unit_id]
        if source.blood_unit_id >= 0 and combat_unit(units[source.blood_unit_id]):
            forms.append(source.blood_unit_id)
        for form in forms:
            if form not in rush or units[form].class_ not in hill:
                raise ValueError(f"Castle form {form} missing from Rush or RAM center rules")


def compare(units, candidates, opponents, rush, hill, labels):
    """Use one landed primary hit, without upgrades, extra projectiles or player micro."""
    castle = {a.class_: a.amount for a in units[CASTLE].type_50.armours}
    for unit_id, building, name, seconds in candidates:
        unit = units[unit_id]
        if unit_id in rush or unit.class_ not in hill:
            raise ValueError(f"Review support unit {unit_id} for Rush and RAM center eligibility")
        weapon = unit.type_50
        attacker = {"unit_id": unit_id, "attack": {a.class_: a.amount for a in weapon.attacks},
                    "break_off_combat": weapon.break_off_combat}
        hits = {uid: hit_damage(attacker, defender) for uid, defender in opponents.items()}
        yield {
            "Producer": PRODUCERS[building], "Unit ID": unit_id, "Unit": name,
            "Evidence": "Tree and DAT" if building != COMMAND_POST else "DAT only",
            "Base training seconds": seconds, "Base HP": unit.hit_points,
            "Movement": round(unit.speed, 3), "Range": round(weapon.max_range, 3),
            "Reload seconds": round(weapon.reload_time, 3),
            "Hit vs Elite Longbowman": hits[530], "Hit vs Elite Teutonic Knight": hits[554],
            "Hit vs War Elephant": hits[239], "Hit vs Castle": hit_damage(attacker, {"armour": castle}),
            "Min hit vs Castle armies": min(hits.values()),
            "Median hit vs Castle armies": median(hits.values()),
            "Max hit vs Castle armies": max(hits.values()),
            **{f"Hit vs {labels[uid]}": damage for uid, damage in hits.items() if uid not in (530, 554, 239)},
        }


def review(dataset, ram, speed):
    from genieutils.datfile import DatFile

    toolchain.configure()
    reference = Path(__file__).parent / "assets/balance/screen-inputs.json"
    snapshot = json.loads(reference.read_text(encoding="utf-8"))
    if hashlib.sha256(dataset.read_bytes()).hexdigest() != snapshot["native_dataset_sha256"]:
        raise ValueError("Refresh the Castle snapshot before comparing a different DE dataset")
    bans, roster, ram_xs = read_rules(ram)
    speed_bans, speed_roster, speed_xs = read_rules(speed)
    if bans != speed_bans or roster != speed_roster:
        raise ValueError("Compare RAM and Speed separately after differing roster or ban changes")
    if roster != {int(k): v["unit_id"] for k, v in snapshot["units"].items()}:
        raise ValueError("The Castle snapshot no longer matches the scenarios")
    area = ram_xs.split("int ramPresenceFor(", 1)[1].split("void ramEqualize(", 1)[0]
    hill = {int(kind) - 900 for kind in re.findall(r"kind == (\d+)", area)}
    effects = speed_xs.split("void cbaSpeedSetOwner(", 1)[1].split("void cbaSpeedTick()", 1)[0]
    rush = {int(uid) for uid in re.findall(r"cMulAttribute, (\d+), cAttackReloadTime,", effects)}
    data = DatFile.parse(dataset)
    validate_roster(data.civs, roster, bans, rush, hill)
    defenders = {
        v["unit_id"]: {
            "armour": {int(k): a for k, a in v["armour"].items()},
            "bonus_damage_resistance": v["bonus_damage_resistance"],
        }
        for v in snapshot["units"].values()
    }
    defenders = opening_defenders(defenders, ram_xs, speed_xs)
    units = data.civs[1].units
    candidates = support_units(units, catalog(dataset.parent), bans)
    armies = (Path(__file__).resolve().parents[2] / "docs/cba-armies.md").read_text(encoding="utf-8")
    labels = {int(uid): name for name, uid in re.findall(
        r"^\| [^|]+ \| ([^|]+?) \((\d+)\) \|", armies, re.MULTILINE,
    )}
    if labels.keys() != defenders.keys() or len(set(labels.values())) != len(labels):
        raise ValueError("Review Castle unit names before building the support table")
    rows = list(compare(units, candidates, defenders, rush, hill, labels))
    if not rows:
        raise ValueError("No support definitions found. Verify the installed CivTechTrees directory.")
    return sorted(rows, key=lambda row: (row["Producer"], row["Unit ID"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("dataset", "ram", "speed", "output"):
        parser.add_argument(argument, type=Path)
    args = parser.parse_args()
    rows = review(args.dataset, args.ram, args.speed)
    with args.output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} support comparisons to {args.output}")


if __name__ == "__main__":
    main()
