"""Compare Castle waves, lane trades and repeated picks. Run from the project root."""

import argparse
import csv
import itertools
import json
import random
import statistics
import tomllib
from pathlib import Path

from army_balance import _numeric_keys, hit_damage, simulate_teams, with_rules
from castle_review import CASTLE


def roster(mode):
    path = Path("modes/ram/assets/balance/screen-inputs.json")
    stats = json.loads(path.read_text(encoding="utf8"))["units"]
    native = {int(k): _numeric_keys(u) for k, u in stats.items()}
    with Path("modes", mode, "mode.toml").open("rb") as f:
        config = tomllib.load(f)
    rules = config["civilization_balance"]["adjustments"]
    stats = with_rules(native, {r["civilization"]: r for r in rules})
    for c, unit in stats.items():
        if c != 14:
            unit["cap"] -= 1  # Living commander. Penguin excluded.
    return stats, config.get("speed_rush")


def seeds(units, seed):
    order = random.Random(seed).sample(sorted(units), len(units))
    ring = order + order
    return [ring[i:i + 7] for i in range(len(order))]


def fight(a, b, seconds, formation, wide):
    result = simulate_teams(a, b, seconds=35, step=1.0, muster_seconds=seconds, castles=4,
                            frontage_basis="width", formation=formation,
                            contact_mode="wide" if wide else "frontal")
    hp = [sum(n * u["hp"] for n, u in zip(result["starting_units"][s], team, strict=True))
          for s, team in enumerate([a, b])]
    left, right = result["remaining_hp"]
    k1, k2 = result["kills"]
    return 100 * (left / hp[0] - right / hp[1]), k1 - k2


def screen(mode, seconds, formation="mixed", seed=1212, rush=False, repeat="team"):
    units, speed = roster(mode)
    if rush and not speed:
        raise ValueError("Only RA Speed has Rush")
    contexts = seeds(units, seed)
    rows = {}
    left_n = 3 if rush else 4

    def lineup(ids, active=False):
        team = []
        for c in ids:
            u = units[c]
            extra = {"team": (0, 1, 3, 6), "linear": (0, 1, 2, 3), "off": (0,) * 4}[repeat][ids.count(c) - 1]
            u = dict(u, seconds=u["seconds"] + extra)
            if active:
                u.update(reload=u["reload"] / speed["fire_rate_multiplier"],
                         speed=u["speed"] * speed["movement_multiplier"])
            team.append(u)
        return team

    def compare(a, b, wide=False):
        return fight(lineup(a, rush), lineup(b), seconds, formation, wide)

    duels = {c: {} for c in units}
    if not rush:
        for a, b in itertools.combinations(units, 2):
            hp, _ = compare([a], [b], True)
            duels[a][b], duels[b][a] = hp, -hp
    for c, u in units.items():
        counts = min(u["cap"], 4 * (seconds // u["seconds"]))
        rows[c] = {
            "mode": mode, "seconds": seconds, "rush": int(rush), "formation": formation,
            "id": c, "name": u["name"], "count": counts, "cap": u["cap"], "wave": u["seconds"],
            "group_hp": round(counts * u["hp"]), "castle": int(counts * hit_damage(u, CASTLE)),
            "duels": sum(v > 0 for v in duels[c].values()),
            "archers": sum(v > 0 and 15 in units[k]["armour"] for k, v in duels[c].items()),
            "counters": " ".join(str(k) for k in sorted(duels[c], key=duels[c].get)[:3]),
        }
        mixed, repeated = [], []
        for group in contexts:
            foes = group[3:]
            mixed.append(compare([c] + group[:left_n-1], foes))
            repeated.append(compare([c] * left_n, foes))
        for field, sample in [("mixed", mixed), ("copies", repeated)]:
            rows[c][field + "_hp"] = round(statistics.mean(r[0] for r in sample), 2)
            rows[c][field + "_net"] = round(statistics.mean(r[1] for r in sample), 2)
            rows[c][field + "_ahead"] = sum(r[0] > 0 for r in sample)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["ram", "ra_speed"])
    parser.add_argument("out", type=Path)
    parser.add_argument("--gather", type=int, nargs="+", default=[60, 100, 180])
    parser.add_argument("--repeat", choices=["off", "linear", "team"], default="team")
    parser.add_argument("--seed", type=int, default=1212)
    parser.add_argument("--formation", choices=["loose", "mixed", "packed"], default="mixed")
    parser.add_argument("--rush", action="store_true")
    args = parser.parse_args()
    with args.out.open("w", newline="", encoding="utf8") as f:
        for i, seconds in enumerate(args.gather):
            result = screen(args.mode, seconds, args.formation, args.seed, args.rush, args.repeat)
            if not i:
                writer = csv.DictWriter(f, fieldnames=list(next(iter(result.values()))), lineterminator="\n")
                writer.writeheader()
            writer.writerows(result.values())
            f.flush()
            print(args.mode, seconds, "seconds", len(result), "civilizations", flush=True)


if __name__ == "__main__":
    main()
