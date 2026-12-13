"""First direct hits on a stock Castle, including measured team building bonuses."""

import argparse
import csv
import json
from pathlib import Path

from army_balance import _numeric_keys, hit_damage, team_with_attacks

ROOT = Path(__file__).resolve().parents[2]

# Reference Castle in every pre-technology civilization table, including Gaia.
# Refreshing the army measurements checks these fields against the installed DAT.
CASTLE = dict(hp=4800, range=8, armour={26: 0, 21: 0, 11: 8, 4: 8, 3: 11, 31: 8},
              bonus_damage_resistance=0)


def verify_castles(civs):
    for civ in civs:
        unit = civ.units[82]
        stats = unit.type_50
        current = dict(hp=unit.hit_points, range=stats.max_range,
                       armour={a.class_: a.amount for a in stats.armours},
                       bonus_damage_resistance=stats.bonus_damage_resistance)
        if unit.id != 82 or current != CASTLE:
            raise ValueError(f"Review the Castle target for {civ.name}")


def castle_hits(units):
    """Class damage is computed before and after the grant to keep the minimum hit."""
    providers = [u for u in units.values() if u.get("team_attacks")]
    for uid, unit in units.items():
        own = team_with_attacks([unit])[0]
        normal = hit_damage(own, CASTLE)
        extra = {}
        for ally in providers:
            boosted = team_with_attacks([unit, ally])[0]
            change = hit_damage(boosted, CASTLE) - normal
            if change:
                extra[ally["unit_id"]] = change
        if len(extra) > 1:
            raise ValueError(f"Review overlapping building bonuses for unit {uid}")
        yield uid, {"range": unit.get("building_attack", unit)["range"], "hit": normal, "bonus": extra}


def comparison(units, gathered):
    """Each soldier contributes a single main hit. This is independent of firing speed."""
    base = {mode: {} for mode in ("RAM", "Speed")}
    for row in gathered:
        if row["Support"] != "0":
            continue
        mode = base[row["Mode"]]
        uid = int(row["ID"])
        if uid in mode:
            raise ValueError("Repeated gathering row")
        mode[uid] = row
    if any(mode.keys() != units.keys() for mode in base.values()):
        raise ValueError("Check the building comparison against both rosters")
    for uid, profile in castle_hits(units):
        ref = base["RAM"][uid]
        hit = int(profile["hit"])
        ally, bonus = next(iter(profile["bonus"].items()), (None, 0))
        boosted = hit + int(bonus)
        row = {
            "Civilization": ref["Civilization"], "Unit": ref["Castle unit"], "ID": uid,
            "Standard range": profile["range"], "Main hit": hit,
            "Ally": base["RAM"][ally]["Civilization"] if ally else "", "Hit with ally": boosted,
        }
        for mode, army in base.items():
            if army[uid]["Castle unit"] != ref["Castle unit"]:
                raise ValueError(f"Unexpected Castle attacker for {uid}")
            count = int(army[uid]["Paused"])
            row[f"{mode} soldiers"] = count
            row[f"{mode} primary hits"] = count * hit
            row[f"{mode} supported hits"] = count * boosted
        yield row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "docs/cba-castle-attacks.csv")
    args = parser.parse_args()
    path = ROOT / "modes/ram/assets/balance/screen-inputs.json"
    units = {u["unit_id"]: _numeric_keys(u)
             for u in json.loads(path.read_text(encoding="utf-8"))["units"].values()}
    with (ROOT / "docs/cba-gathering.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(comparison(units, csv.DictReader(stream)))
    with args.output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Compared {len(rows)} Castle armies against the stock Castle")


if __name__ == "__main__":
    main()
