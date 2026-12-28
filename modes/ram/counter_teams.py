"""Test different four-player responses to each repeated army. Run from the repository root."""

import csv
import re
from pathlib import Path

from team_review import fight, roster

# Frontline, supporting forces and a flanking or ranged element. These are
# examples, not an exhaustive search or a rule that adds combat bonuses.
LINEUPS = (
    (4, 23, 26, 42),     # Goths
    (4, 19, 9, 61),      # Persian War Elephants
    (7, 8, 6, 44),       # Teutonic Knights
    (4, 8, 26, 61),      # Samurai
    (3, 23, 14, 17),     # archers, Castle push
    (7, 35, 6, 26),      # infantry and armour
    (21, 62, 19, 9),     # cavalry
    (15, 4, 2, 27),      # infantry, ranged support
    (35, 43, 12, 22),    # mobile siege raid
    (5, 57, 26, 44),     # unique units
    (3, 18, 14, 53),     # ranged armies
    (37, 11, 9, 50),     # building attacks
    (43, 23, 10, 61),    # cavalry screen
    (7, 5, 16, 30),      # mobile back line
    (8, 21, 6, 1),       # elephants and bows
    (4, 35, 19, 54),     # cavalry, mobile flank
    (57, 15, 2, 28),     # dense infantry
    (13, 5, 18, 44),     # mobile infantry
)
FOCUS = {3: 0, 8: 1, 4: 2, 5: 3}


def counter_margin(units, rush, enemy, lineup, seconds, formation="mixed", wide=False):
    attacker = units[enemy]
    copies = 3 if rush else 4
    repeated = dict(attacker, seconds=attacker["seconds"] + (3 if rush else 6))
    if rush:
        repeated.update(speed=attacker["speed"] * rush["movement_multiplier"],
                        reload=attacker["reload"] / rush["fire_rate_multiplier"])
    return fight([units[k] for k in lineup], [repeated] * copies, seconds, formation, wide)


def responses():
    ram, _ = roster("ram")
    speed, rush = roster("ra_speed")
    names = {int(uid): name for name, uid in re.findall(
        r"^\| ([^|]+) \| [^|]+? \((\d+)\) \|", Path("docs/cba-armies.md").read_text(encoding="utf8"), re.M,
    )}
    if len(names) != len(ram):
        raise ValueError("Missing civilization names")
    tests = [(label, units, boost, seconds)
             for label, units, boost in [("RAM", ram, None), ("Speed", speed, None), ("Rush", speed, rush)]
             for seconds in ([100, 180] if boost else [60, 100, 180])]
    for c in sorted(ram):
        # Rotate examples so the guide offers more than one style of play.
        start = FOCUS.get(c, c % len(LINEUPS))
        candidates = LINEUPS[start:] + LINEUPS[:start]
        choices = []
        for lineup in candidates:
            if c in lineup:
                continue
            margins = {f"{label} {seconds}s": counter_margin(units, boost, c, lineup, seconds)
                       for label, units, boost, seconds in tests}
            worst = min(hp for hp, _ in margins.values())
            choices.append((worst, lineup, margins))
            if worst > 5:
                break
        worst, lineup, margins = max(choices, key=lambda x: x[0])
        yield {
            "Enemy": names[ram[c]["unit_id"]], "Unit ID": ram[c]["unit_id"],
            "Four allies": ", ".join(names[ram[k]["unit_id"]] for k in lineup),
            **{key: round(hp, 1) for key, (hp, _) in margins.items()},
            "Smallest margin": round(worst, 1),
        }


def main():
    rows = list(responses())
    path = Path("dist/cba-counter-teams.csv")
    with path.open("w", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows), "different opponents.", len({r["Four allies"] for r in rows}), "counter teams.")
    failures = [(r["Enemy"], r["Smallest margin"]) for r in rows if r["Smallest margin"] <= 0]
    if failures:
        raise ValueError(f"Review these counter examples: {failures}")


if __name__ == "__main__":
    main()
