"""Estimate how much uncertainty about successive arrows matters in a fixed 4v4 seat."""

import argparse
import json
from copy import deepcopy
from pathlib import Path

from frontline_review import compare, fixed_teams, rosters


def options(chinese, wu):
    """Use complete volleys and bracket only the unverified mechanics."""
    if (chinese["unit_id"], wu["unit_id"]) != (559, 1970):
        raise ValueError("Check the Chinese and Wu Castle units")
    if not wu["secondary_profile"].get("estimated"):
        raise ValueError("Review the Wu scenarios with the measured arrow profile")
    chinese_cases = {}
    for releases in (3, 4, 5):
        time = chinese["timing"]
        gap = time["frame_delay"] * time["frame_seconds"]
        chinese_cases[f"{releases} releases"] = dict(
            chinese, reload=time["base_reload"] + (releases - 1) * gap,
            timing=dict(time, extra_delays=releases - 1),
        )
    wu_cases = {}
    for damage in (1, 3, 5):
        case = deepcopy(wu)
        case["secondary_profile"]["attack"][3] = damage
        wu_cases[f"{damage} pierce"] = case
    return {6: chinese_cases, 50: wu_cases}


def review(mode):
    _, control = rosters(mode)
    variants = options(control[6], control[50])
    return {
        civ: [
            compare(control, fixed_teams(control), picks, (seconds, "bodies", "bodies", "frontal", "mixed"))
            for seconds in (60, 100, 180)
        ] for civ, picks in variants.items()
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = {m: review(m) for m in ("ram", "ra_speed")}
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
