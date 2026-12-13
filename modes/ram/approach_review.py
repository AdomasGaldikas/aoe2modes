"""Opening volleys in a straight lane, before the approaching unit can reach the shooter."""

import argparse
import csv
import json
import math
import tomllib
from pathlib import Path
from statistics import mean
from typing import NamedTuple

RAM = Path(__file__).resolve().parent
ROOT = RAM.parents[1]
# Comparisons within a microsecond count as simultaneous. DAT speeds are single precision.
EPS = 1e-6
PAUSE = 0.25
LANES = (0, 6, 12, 22)


class Opening(NamedTuple):
    seconds: float
    retreat: float
    launches: int
    arrivals: int


def rush_settings():
    with (RAM.parent / "ra_speed/mode.toml").open("rb") as stream:
        return tomllib.load(stream)["speed_rush"]


def opening(shooter, pursuer, room, *, pause=PAUSE, firing=None, chasing=None, round_frames=math.ceil):
    """One stationary wind-up per reload, with optional movement after release.

    Distances measure the open gap between unit edges. Start at maximum range.
    A projectile may arrive even after the shooter has moved. Only track the
    primary projectile of each attack and stop at first melee reach.
    """
    timing = shooter["timing"]
    speed = shooter["speed"] * (firing["movement_multiplier"] if firing else 1)
    chase = pursuer["speed"] * (chasing["movement_multiplier"] if chasing else 1)
    rate = firing["fire_rate_multiplier"] if firing else 1
    delay = round_frames(timing["frame_delay"] / rate) * timing["frame_seconds"]
    tail = timing.get("extra_delays", 0) * delay
    # Wu and Chinese attacks are staggered. Finish the burst before stepping.
    base_reload = timing.get("base_reload", shooter["reload"])
    period = base_reload / rate + tail
    flight = timing["projectile_speed"]
    reach, limit = pursuer["range"], shooter["range"]
    minimum = timing["min_range"]
    if not (limit > 1 and 0 <= reach <= 1 and 0 <= minimum < limit and flight and flight > 0):
        raise ValueError("Expected a ranged Castle unit and a close combat opponent")
    if not (speed > 0 and chase > 0 and 0 <= delay < period and min(room, pause) >= 0
            and all(map(math.isfinite, (speed, chase, period, room, pause)))):
        raise ValueError("Review movement and attack timing inputs")

    # Each cycle starts within range. Limit movement so the next command won't
    # require the shooter to turn around and walk back towards the pursuer.
    t = moved = 0.0
    arrivals = []
    standing = min(period, delay + tail + pause)
    for _ in range(1 + math.ceil((limit - reach + room) / (chase * period))):
        gap = limit + moved - chase * t
        stationary_contact = (gap - reach) / chase
        released_gap = gap - chase * delay
        if stationary_contact > delay + EPS and released_gap >= minimum - EPS:
            arrivals.append(t + delay + released_gap / (flight + chase))
        if stationary_contact <= standing + EPS:
            contact = t + stationary_contact
            break
        step = min(room - moved, speed * (period - standing), limit - gap + chase * period)
        # Catching a slower shooter partway through movement ends the cycle early.
        if chase > speed:
            catch = (gap - reach - chase * standing) / (chase - speed)
            if catch <= step / speed + EPS:
                contact = t + standing + catch
                moved += speed * catch
                break
        moved += step
        if gap + step - chase * period <= reach + EPS:
            contact = t + (gap + step - reach) / chase
            break
        t += period
    else:
        raise ArithmeticError("Exceeded finite lane length")
    return Opening(contact, moved, len(arrivals), sum(at < contact - EPS for at in arrivals))


def screen(units, rush):
    """Retain each pairing so an average cannot hide a difficult matchup."""
    sides = {"neither": (None, None), "ranged": (rush, None),
             "melee": (None, rush), "both": (rush, rush)}
    for shooter in units:
        if shooter["range"] <= 1:
            continue
        for pursuer in units:
            if pursuer["range"] > 1:
                continue
            for side, (firing, chasing) in sides.items():
                for room in LANES:
                    for pause in ((PAUSE, 0.5) if room else (PAUSE,)):
                        args = dict(firing=firing, chasing=chasing, pause=pause)
                        upper = opening(shooter, pursuer, room, **args)
                        lower = (opening(shooter, pursuer, room, **args, round_frames=math.floor)
                                 if firing else upper)
                        yield {
                            "Ranged ID": shooter["unit_id"], "Melee ID": pursuer["unit_id"],
                            "Rush side": side, "Room": room, "Pause": pause,
                            "Contact seconds": round(upper.seconds, 4),
                            "Tiles used": round(upper.retreat, 4),
                            "Launches": upper.launches, "Arrivals": upper.arrivals,
                            "Arrivals floor": lower.arrivals,
                        }


def summary(units, rows, names):
    """One row per Castle army. Compare the same set of opponents in every column."""
    for unit in units:
        uid = unit["unit_id"]
        ranged = unit["range"] > 1
        here = "Ranged ID" if ranged else "Melee ID"
        pairs = [r for r in rows if r[here] == uid and r["Room"] in (0, 12)]
        base = [r for r in pairs if r["Rush side"] == "neither"]
        holds = [r["Arrivals"] for r in base if not r["Room"]]
        retreats = [r["Arrivals"] for r in base if r["Room"] and r["Pause"] == PAUSE]
        result = {
            "Civilization": names[uid][0], "Unit": names[uid][1], "ID": uid,
            "Role": "Firing" if ranged else "Closing",
            "Tiles per second": round(unit["speed"], 4),
            "54 tile seconds": round(54 / unit["speed"], 2),
            "Wind-up seconds": round(unit["timing"]["frame_delay"] * unit["timing"]["frame_seconds"], 4),
            "Opponents": len(holds),
            "More volleys with room": sum(b > a for a, b in zip(holds, retreats, strict=True)),
            "Hold": round(mean(holds), 3), "12 tile retreat": round(mean(retreats), 3),
            "12 tiles slower orders": round(mean(r["Arrivals"] for r in base if r["Pause"] == 0.5), 3),
        }
        for side in ("ranged", "melee", "both"):
            selected = [r for r in pairs if r["Rush side"] == side and r["Room"] and r["Pause"] == PAUSE]
            result[f"12 tiles {side} Rush"] = round(mean(r["Arrivals"] for r in selected), 3)
            if side != "melee":
                result[f"12 tiles {side} Rush floor"] = round(mean(r["Arrivals floor"] for r in selected), 3)
        yield result


def write_rows(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", type=Path, default=ROOT / "docs/cba-approaches.csv")
    parser.add_argument("--pairs", type=Path)
    args = parser.parse_args()
    data = json.loads((RAM / "assets/balance/screen-inputs.json").read_text(encoding="utf-8"))
    units = list(data["units"].values())
    with (ROOT / "docs/cba-hero-hits.csv").open(encoding="utf-8", newline="") as stream:
        names = {int(r["Unit ID"]): (r["Civilization"], r["Castle target"]) for r in csv.DictReader(stream)}
    if len(units) != 62 or names.keys() != {u["unit_id"] for u in units}:
        raise ValueError("Review the Castle roster before comparing movement")
    rows = list(screen(units, rush_settings()))
    write_rows(args.summary, list(summary(units, rows, names)))
    if args.pairs:
        write_rows(args.pairs, rows)
    print(f"Checked {len(rows):,} lane conditions across {len(units)} Castle armies")


if __name__ == "__main__":
    main()
