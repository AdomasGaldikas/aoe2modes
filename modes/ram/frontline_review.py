"""Compare the private infantry trial with the same civilizations, allies and opponents."""

import argparse
import json
import random
import tomllib
from copy import deepcopy
from pathlib import Path
from statistics import mean

from army_balance import FORMATIONS, _numeric_keys, simulate_teams, with_rules

from aoe2modes.lib.civilization_balance import frontline_controls

RAM = Path(__file__).resolve().parent
# Seconds gathering, space at the front, military cap, melee contacts, enemy formation.
CASES = (
    (60, "width", "bodies", "frontal", "mixed"),
    (100, "width", "bodies", "frontal", "mixed"),
    (100, "bodies", "bodies", "wide", "loose"),
    (100, "width", "bodies", "frontal", "packed"),
    (180, "width", "bodies", "frontal", "mixed"),
    (180, "width", "population", "wide", "loose"),
)
# Starting armies only from an anonymous completed Speed 0.2.3 recording.
RANGED = ((14, 16, 28, 42), (10, 12, 30, 42))


def rosters(mode):
    data = json.loads((RAM / "assets/balance/screen-inputs.json").read_text(encoding="utf-8"))
    native = {int(cid): _numeric_keys(u) for cid, u in data["units"].items()}
    directory = RAM.parent / mode
    with (directory / "mode.toml").open("rb") as stream:
        rows = tomllib.load(stream)["civilization_balance"]["adjustments"]
    baseline = {c: (u["unit_id"], u["cap"], u["seconds"]) for c, u in native.items()}
    control = frontline_controls(directory, rows, baseline)
    return tuple(with_rules(native, {r["civilization"]: r for r in rules}) for rules in (control, rows))


def fixed_teams(units, seed=1212):
    order = random.Random(seed).sample(sorted(units), len(units))
    ring = order + order
    for i in range(len(units)):
        yield ring[i:i + 3], ring[i + 3:i + 7]


def ranged_teams():
    for side, group in enumerate(RANGED):
        for seat in range(4):
            yield group[:seat] + group[seat + 1:], RANGED[1 - side]


def paired_teams(units, matchup, short):
    """Place both edited armies once. Rotate the other 60 through every supporting seat."""
    pool = sorted(set(units) - {4, 29})
    order = random.Random(1212).sample(pool, len(pool))
    ring = order + order
    seats = {
        "allies": ([29, 4], []),
        "malay_vs_teutons": ([29], [4]),
        "teutons_vs_malay": ([4], [29]),
    }
    left, right = seats[matchup]
    cut = 4 - len(left)
    for i in range(len(order)):
        helpers = ring[i:i + 6]
        # Drop the final ally in the 3v4, keeping all four opponents unchanged.
        yield left + helpers[:cut - int(short)], right + helpers[cut:]


def staged_roster(units, rush=None):
    """The commander uses a wave slot except in Spain. Only survivors receive Rush."""
    speed = rush["movement_multiplier"] if rush else 1
    rate = rush["fire_rate_multiplier"] if rush else 1
    return {
        c: dict(u, cap=u["cap"] - (0 if c == 14 else 1), speed=u["speed"] * speed, reload=u["reload"] / rate)
        for c, u in units.items()
    }


def metrics(left, right, case):
    seconds, front, cap, contacts, formation = case
    fight = simulate_teams(left, right, seconds=35, muster_seconds=seconds, castles=4,
                           frontage_basis=front, cap_basis=cap, contact_mode=contacts, formation=formation)
    hp = []
    for i, team in enumerate((left, right)):
        before = sum(u["hp"] * n for u, n in zip(team, fight["starting_units"][i], strict=True))
        hp.append(fight["remaining_hp"][i] / before)
    kills, lost = fight["kills"]
    return kills - lost, 100 * (hp[0] - hp[1]), lost


def paired_review(mode, control, trial):
    """Apply both changes in the same battle, including both sides of a Speed comeback."""
    with (RAM.parent / mode / "mode.toml").open("rb") as stream:
        rush = tomllib.load(stream).get("speed_rush")
    states = {"4v4": (False, None)}
    if rush:
        states.update({"3v4": (True, None), "3v4_rush": (True, rush)})
    cases = [(s, "width", cap, "frontal", "mixed") for s, cap in
             ((60, "bodies"), (100, "bodies"), (180, "bodies"), (180, "population"))]
    results = []
    for state, (short, boost) in states.items():
        rosters = [(staged_roster(u, boost), staged_roster(u)) for u in (control, trial)]
        matchups = ["allies", "malay_vs_teutons"]
        if short:
            matchups.append("teutons_vs_malay")
        for matchup in matchups:
            teams = list(paired_teams(control, matchup, short))
            for case in cases:
                runs = [
                    [metrics([left[c] for c in a], [right[c] for c in b], case) for a, b in teams]
                    for left, right in rosters
                ]
                changes = [(n - m, h - g, e - d) for (m, g, d), (n, h, e) in zip(*runs, strict=True)]
                net, hp, deaths = map(mean, zip(*changes, strict=True))
                results.append({
                    "state": state, "matchup": matchup, "settings": case, "engagements": 2 * len(teams),
                    "net_kill_change": net, "health_margin_change_pp": hp, "enemy_kill_change": deaths,
                    "positive_kill_margins": [sum(k > 0 for k, _, _ in run) for run in runs],
                })
    return results


def compare(units, teams, picks, case):
    """Change only the focal seat, including when that army also appears elsewhere."""
    values = {label: [] for label in picks}
    for allies, opponents in teams:
        teammates = [units[c] for c in allies]
        enemy = [units[c] for c in opponents]
        for label, unit in picks.items():
            values[label].append(metrics([unit, *teammates], enemy, case))
    results = {}
    for label, outcomes in values.items():
        net, health, lost = map(mean, zip(*outcomes, strict=True))
        results[label] = {"net_kills": net, "health_margin_pp": health, "kills_fed": lost}
    return {"settings": case, "engagements": sum(map(len, values.values())), "results": results}


def alternatives(civ, unit, candidate):
    picks = {"control": unit, "trial": candidate}
    if civ == 4:
        picks["no_bonus"] = dict(unit, hp=unit["hp"] - 8)
        picks["slower"] = dict(unit, seconds=unit["seconds"] + 1)
    elif civ == 29:
        picks["pierce"] = deepcopy(unit)
        picks["pierce"]["armour"][3] += 1
        picks["attack"] = deepcopy(unit)
        picks["attack"]["attack"][4] += 1
        picks["slower"] = dict(unit, seconds=unit["seconds"] + 1)
        picks["faster"] = dict(unit, seconds=unit["seconds"] - 1)
    return picks


def review(mode):
    control, trial = rosters(mode)
    result = {}
    for civ in (4, 29):
        picks = alternatives(civ, control[civ], trial[civ])
        fixed = [compare(control, fixed_teams(control), picks, case) for case in CASES]
        if civ == 4:
            del picks["slower"]
        else:
            picks = {k: picks[k] for k in ("control", "trial")}
        ranged = [
            compare(control, ranged_teams(), picks, (seconds, "width", "bodies", "frontal", formation))
            for formation in FORMATIONS for seconds in (60, 100, 180)
        ]
        result[civ] = {"mixed_teams": fixed, "ranged_teams": ranged}
    a, b = ([control[c] for c in team] for team in RANGED)
    result["recorded_lineup"] = {
        formation: metrics(a, b, (100, "bodies", "bodies", "frontal", formation)) for formation in FORMATIONS
    }
    result["paired_armies"] = paired_review(mode, control, trial)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    cases = {mode: review(mode) for mode in ("ram", "ra_speed")}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(cases, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
