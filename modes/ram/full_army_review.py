"""Check the same mixed picks at the original attack times and against full armies."""

import csv
from math import ceil
from pathlib import Path

from counter_teams import LINEUPS, counter_margin
from team_review import roster


def full_responses():
    ram, _ = roster("ram")
    speed, rush = roster("ra_speed")
    modes = [("RAM", ram, None), ("Speed", speed, None), ("Rush", speed, rush)]
    with Path("docs/cba-counter-teams.csv").open(encoding="utf8", newline="") as f:
        published = list(csv.DictReader(f))
    lookup = {u["unit_id"]: c for c, u in ram.items()}
    names = {lookup[int(r["Unit ID"])]: r["Enemy"] for r in published}
    ids = {name: c for c, name in names.items()}
    if len(published) != len(names) or len(ids) != len(ram) or ram.keys() != speed.keys():
        raise ValueError("The guide must cover both rosters exactly once")
    for r in published:
        enemy = ids[r["Enemy"]]
        original = tuple(ids[n] for n in r["Four allies"].split(", "))
        initial = None
        # A mixed mounted screen with supporting Chu Ko Nu against Teutonic Knights.
        options = [original, (7, 35, 6, 8)] if enemy == 4 else [original]
        start = enemy % len(LINEUPS)
        options.extend(LINEUPS[start:] + LINEUPS[:start])
        for team in dict.fromkeys(options):
            if enemy in team or len(set(team)) != 4 or len(team) != 4:
                continue
            full, timed = {}, []
            for label, units, boost in modes:
                foe = units[enemy]
                ready = max(
                    ceil(foe["cap"] / 4) * (foe["seconds"] + (3 if boost else 6)),
                    *(ceil(units[c]["cap"] / 4) * units[c]["seconds"] for c in team),
                )
                for formation in ("mixed", "loose", "packed"):
                    for wide in (False, True):
                        key = f"{label} {formation} {'wide' if wide else 'front'}"
                        hp, _ = counter_margin(units, boost, enemy, team, ready, formation, wide)
                        full[key] = round(hp, 2)
                for t in ([100, 180] if boost else [60, 100, 180]):
                    timed.append(round(counter_margin(units, boost, enemy, team, t)[0], 2))
            if team == original:
                initial = sum(v > 0 for v in full.values())
            if min(full.values()) > 0 and min(timed) > 0:
                yield {
                    "Opponent": names[enemy], "Four allies": ", ".join(names[c] for c in team),
                    "Original positive cases of 18": initial,
                    "Lowest timed margin": min(timed), "Lowest full margin": min(full.values()), **full,
                }
                break
        else:
            raise ValueError(f"Check the full army response for {names[enemy]}")


def main():
    rows = list(full_responses())
    path = Path("dist/cba-full-armies.csv")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Checked {len(rows)} opponents in 18 full and 8 timed tests per selected team")
    for r in rows:
        if r["Original positive cases of 18"] < 18:
            print(r["Opponent"], r["Four allies"], r["Lowest full margin"])


if __name__ == "__main__":
    main()
