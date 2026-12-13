"""Compare one landed hit per hero and the mixed groups around 2,000 kills.

Read the two written scenarios and the exact installed stock data used for
the Castle army review. Keep attack bonuses, estimates and timings separate
from match results. No game process or player profile is used.
"""

import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

from AoE2ScenarioParser.datasets.effects import EffectId
from AoE2ScenarioParser.datasets.trigger_lists import DamageClass, Operation
from AoE2ScenarioParser.scenarios.aoe2_de_scenario import AoE2DEScenario
from verify_muster import ROOT, Muster, run, streams

from aoe2modes import toolchain
from aoe2modes.lib.cba_hero_tiers import hero_tiers
from aoe2modes.lib.civilization_balance import opening_defenders

sys.path.insert(0, str(ROOT / "modes/ram"))
from army_balance import _numeric_keys, hit_damage  # noqa: E402

SHOT = int(DamageClass.BASE_PIERCE)
STOCK = ROOT / "modes/ram/assets/balance/screen-inputs.json"


def load_units(dataset):
    from genieutils.datfile import DatFile

    source = json.loads(STOCK.read_text(encoding="utf-8"))
    if hashlib.sha256(dataset.read_bytes()).hexdigest() != source["native_dataset_sha256"]:
        raise ValueError("Refresh the Castle inputs before reviewing a new dataset")
    units = {int(civ): _numeric_keys(u) for civ, u in source["units"].items()}
    stock = DatFile.parse(dataset)
    assert len(stock.civs) == 63 and len(units) == 62
    heroes = {}
    for uid in (200, 168, 424, 426, 731):
        for civ in stock.civs[1:]:
            actor = civ.units[uid]
            weapon = actor.type_50
            hero = {
                "unit_id": actor.id, "hp": actor.hit_points,
                "attack": {a.class_: a.amount for a in weapon.attacks},
                "break_off_combat": weapon.break_off_combat,
                "reload": weapon.reload_time, "reach": weapon.max_range,
            }
            assert hero == heroes.setdefault(uid, hero)
    return units, heroes


def profiles(scenario, troops):
    rules = streams(scenario)
    ladder = {row.kills: row for row in hero_tiers(scenario.trigger_manager.triggers)}
    extras = {}
    for trigger in scenario.trigger_manager.triggers:
        match = re.fullmatch(r"Hero (?:Milestone S\d W\d K(\d+)|Boost K(\d+)[AB]? S\d W\d)", trigger.name)
        if not match:
            continue
        k = int(match[1] or match[2])
        attack = hp = 0
        reach = None
        for e in trigger.effects:
            if e.effect_type == EffectId.CHANGE_OBJECT_ATTACK:
                assert e.operation == Operation.ADD and e.armour_attack_class == SHOT
                attack = e.armour_attack_quantity
            if e.effect_type == EffectId.CHANGE_OBJECT_HP:
                assert e.operation == Operation.ADD
                hp = e.quantity
            if e.effect_type == EffectId.CHANGE_OBJECT_RANGE:
                assert e.operation == Operation.SET
                reach = e.quantity
        assert extras.setdefault(k, (attack, hp, reach)) == (attack, hp, reach)
    result = {}
    for k, tier in ladder.items():
        uid, = {unit for _, unit in rules[k]}
        hero = troops[uid]
        damage, hp, reach = extras[k]
        attack = hero["attack"].copy()
        if damage:
            attack[SHOT] += damage
        result[k] = dict(hero, hp=hero["hp"] + hp, attack=attack, reach=reach or hero["reach"],
                         name=tier.name, timers=tier.seconds)
    return result


def group(hero, duration, free=500):
    return min(free, sum(duration // timer for timer in hero["timers"]))


def comparison_rows(units, heroes):
    roster = (ROOT / "docs/cba-armies.md").read_text(encoding="utf-8")
    labels = {int(uid): (civ, unit) for civ, unit, uid in
              re.findall(r"^\| ([^|]+) \| ([^|]+?) \((\d+)\) \|", roster, re.MULTILINE)}
    for unit in units.values():
        uid = unit["unit_id"]
        civ, name = labels[uid]
        row = {"Civilization": civ, "Castle target": name, "Unit ID": uid}
        for k, hero in heroes.items():
            hit = hit_damage(hero, unit)
            row[f"{k} {hero['name']} per hit"] = hit
            row[f"{k} group after 60s"] = group(hero, 60) * hit
        yield row


def mixed(scenario, units, heroes, duration, hero_first, weighted):
    match = Muster(scenario)
    assert match.tables["gCbaUnitByCiv"] == {k: u["unit_id"] for k, u in units.items()}
    old, new = heroes[1500], heroes[2000]
    tally, extra_armies = Counter(), 0
    for civ, army in units.items():
        goal = 4 * (duration // match.tables["gCbaIntervalByCiv"][civ])
        counts = []
        for hero in (old, new):
            pads = [(timer, hero["unit_id"]) for timer in hero["timers"]]
            counts.append(run(match, civ, 4, goal, 0, 1, 500, pads, hero_first, weighted)[1])
        change = counts[1] - counts[0]
        extra_armies += change > 0
        for target in units.values():
            delta = (group(new, duration) * hit_damage(new, target)
                     - group(old, duration) * hit_damage(old, target) + change * hit_damage(army, target))
            tally["higher" if delta > 0 else "lower" if delta < 0 else "equal"] += 1
    assert tally.total() == 62 * 62
    return extra_armies, tally


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    args = parser.parse_args()
    toolchain.configure()
    snapshot, base = load_units(args.dataset)
    scripts = []
    installer = (ROOT / "releases/windows-setup/Installer.cs").read_text(encoding="utf-8")
    reference = None
    for mode in ("Speed", "Ram"):
        name, = re.findall(rf'const string {mode}Scenario = "([^"]+)";', installer)
        scenario = AoE2DEScenario.from_file(str(ROOT / "dist" / name))
        runtime, = (t.effects[0].message for t in scenario.trigger_manager.triggers if t.name == "XS SCRIPT")
        scripts.append(runtime)
        units = opening_defenders(snapshot, *scripts)
        heroes = profiles(scenario, base)
        if reference is None:
            reference = heroes
        assert reference == heroes
        for duration in (60, 100):
            for hero_first in (False, True):
                for weighted in (False, True):
                    extra, comparison = mixed(scenario, units, heroes, duration, hero_first, weighted)
                    print(mode, duration, "heroes first", hero_first, "half point", weighted,
                          "more Castle troops", extra, dict(comparison))
    rows = list(comparison_rows(units, reference))
    path = ROOT / "dist/cba-hero-hits.csv"
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    a, b = reference[1500], reference[2000]
    for slots in (12, 19, 20):
        higher = sum(group(b, 60, slots) * hit_damage(b, u) > group(a, 60, slots) * hit_damage(a, u)
                     for u in units.values())
        print(slots, "slots. Higher group damage at 2000 for", higher, "of", len(units), "targets")
    print("Wrote", path)


if __name__ == "__main__":
    main()
