"""Compare staged Castle armies in ordinary team fights and a 3v4 Speed Rush."""

import argparse
import json
import random
import statistics
import tomllib
from pathlib import Path

from army_balance import FORMATIONS, _numeric_keys, compare_team_slot, simulate_teams, with_rules


def review(
    mode_dir, inputs, muster, castles, rounds, seed, fire_rates=(), *,
    fixed_slot=None, formation="mixed", cap_basis="bodies", frontage_basis="bodies",
):
    with (mode_dir / "mode.toml").open("rb") as stream:
        config = tomllib.load(stream)
    rules = {row["civilization"]: row for row in config["civilization_balance"]["adjustments"]}
    units = with_rules({int(k): _numeric_keys(v) for k, v in inputs["units"].items()}, rules)
    rush = config.get("speed_rush")
    result = {}
    lineups = [(4, 4, units, "4v4")]
    if rush:
        lineups.append((3, 4, units, "3v4 before Rush"))
        rates = dict.fromkeys((rush["fire_rate_multiplier"], *fire_rates))
        for rate in rates:
            boosted = {civ: dict(unit, speed=unit["speed"] * rush["movement_multiplier"],
                                 reload=unit["reload"] / rate)
                       for civ, unit in units.items()}
            lineups.append((3, 4, boosted, f"3v4 in Rush at {rate:g}x fire rate"))
    for size, opponents, left_units, label in lineups:
        if fixed_slot is not None:
            result[label] = compare_team_slot(
                units, attackers=left_units if size == 3 else None, muster=muster, castles=castles,
                rounds=rounds, seed=seed, contact=fixed_slot, formation=formation,
                cap_basis=cap_basis, frontage_basis=frontage_basis,
            )
            continue
        rng = random.Random(seed)
        feed, survivors = [], []
        contributions = {civ: [] for civ in units}
        for _ in range(rounds):
            ordered = rng.sample(sorted(units), len(units))
            ring = ordered + ordered
            for i in range(len(ordered)):
                attackers = ring[i:i + size]
                defenders = ring[i + size:i + size + opponents]
                for left_first in (True, False):
                    a = [left_units[civ] for civ in attackers]
                    b = [units[civ] for civ in defenders]
                    fight = simulate_teams(
                        a if left_first else b, b if left_first else a, seconds=35,
                        muster_seconds=muster, castles=castles, formation=formation,
                        cap_basis=cap_basis, frontage_basis=frontage_basis,
                    )
                    sign = 1 if left_first else -1
                    trade = sign * fight["killfeed_advantage"]
                    feed.append(trade)
                    survivors.append(sign * (sum(fight["remaining_units"][0])
                                             - sum(fight["remaining_units"][1])))
                    for civ in attackers:
                        contributions[civ].append(trade)
        result[label] = {
            "engagements": len(feed),
            "mean_kill_trade": statistics.mean(feed),
            "median_extra_surviving_bodies": statistics.median(survivors),
            "mean_kill_trade_in_attacking_lineups_by_civilization": {
                civ: round(statistics.mean(values), 4) for civ, values in contributions.items()
            },
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--muster", type=int, default=60, help="Game seconds spent gathering")
    parser.add_argument("--castles", type=int, choices=range(1, 5), default=4)
    parser.add_argument("--rounds", type=int, default=4)
    parser.add_argument("--seed", type=int, default=816)
    parser.add_argument("--formation", choices=FORMATIONS, default="mixed",
                        help="Vary stray shots and extra contacts through enemy ranks")
    parser.add_argument("--cap-basis", choices=("bodies", "population"), default="bodies",
                        help="Test whether a half-population unit consumes half a military slot")
    parser.add_argument("--frontage-basis", choices=("bodies", "width"), default="bodies",
                        help="Test melee frontage proportional to the units' collision widths")
    parser.add_argument("--fixed-slot", choices=("frontal", "wide"),
                        help="Swap just one army with the same allies and opponents in each engagement")
    parser.add_argument("--fire-rates", type=float, nargs="*", default=(),
                        help="Additional Speed Rush attack multipliers for the same lineups")
    args = parser.parse_args()
    if any(not 1 <= rate <= 4 for rate in args.fire_rates):
        parser.error("Fire rates must be between one and four")
    if args.rounds < 1 or args.muster < 1:
        parser.error("Muster time and rounds must be positive")
    ram = Path(__file__).resolve().parent
    inputs = json.loads((ram / "assets/balance/screen-inputs.json").read_text(encoding="utf-8"))
    recovery, contacts = FORMATIONS[args.formation]
    output = {
        "muster_seconds": args.muster, "castles": args.castles, "paired_rounds": args.rounds,
        "seed": args.seed, "combat_seconds": 35, "screen_input_sha256": inputs["native_dataset_sha256"],
        "target_formation": args.formation, "miss_recovery": recovery, "extra_line_contacts": contacts,
        "cap_basis": args.cap_basis, "frontage_basis": args.frontage_basis,
        "modes": {mode: review(ram.parent / mode, inputs, args.muster, args.castles, args.rounds, args.seed,
                               args.fire_rates, fixed_slot=args.fixed_slot, formation=args.formation,
                               cap_basis=args.cap_basis, frontage_basis=args.frontage_basis)
                  for mode in ("ram", "ra_speed")},
    }
    if args.fixed_slot:
        output["fixed_slot"] = args.fixed_slot
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
