"""Opening volleys are an opportunity count, with no native combat outcome implied."""

import csv
import importlib.util
import json
import math
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("approach_review", ROOT / "modes/ram/approach_review.py")
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
DATA = json.loads((a.RAM / "assets/balance/screen-inputs.json").read_text(encoding="utf-8"))
ARMIES = {int(civ): army for civ, army in DATA["units"].items()}
RANGED = [u for u in ARMIES.values() if u["range"] > 1]
CLOSING = [u for u in ARMIES.values() if u["range"] <= 1]


def test_measured_graphics_and_projectile_speeds():
    assert len(RANGED) == 26 and len(CLOSING) == 36
    for unit in ARMIES.values():
        t = unit["timing"]
        assert t["frame_seconds"] > 0
        assert 0 <= t["frame_seconds"] * t["frame_delay"] < unit["reload"]
        assert (t["projectile_speed"] is not None) == (unit["projectile"] >= 0)
    assert {u["timing"]["projectile_speed"] for u in RANGED} == {6, 7, 7.5}
    assert [u["unit_id"] for u in RANGED if u["timing"]["min_range"]] == [1001]


def test_standing_counts_match_direct_trajectory_for_all_matchups():
    rush = a.rush_settings()
    for shooter in RANGED:
        t = shooter["timing"]
        for pursuer in CLOSING:
            for boosted in (False, True):
                for chasing in (False, True):
                    travel = pursuer["speed"] * (2 if chasing else 1)
                    limit = (shooter["range"] - pursuer["range"]) / travel
                    for rounding in (math.ceil, math.floor):
                        rate = 1.8 if boosted else 1
                        launch = t["frame_seconds"] * rounding(t["frame_delay"] / rate)
                        period = shooter["reload"] / rate
                        if shooter["unit_id"] == 1970:
                            period = 3.5 / rate + 2 * launch
                        if shooter["unit_id"] == 559:
                            period = t["base_reload"] / rate + 4 * launch
                        releases = hits = 0
                        while launch < limit - a.EPS:
                            remaining = shooter["range"] - launch * travel
                            if remaining < t["min_range"] - a.EPS:
                                break
                            releases += 1
                            # Intersection from absolute coordinates on the lane.
                            impact = (shooter["range"] + launch * t["projectile_speed"]) / (
                                travel + t["projectile_speed"])
                            hits += impact < limit - a.EPS
                            launch += period
                        out = a.opening(shooter, pursuer, 0, firing=rush if boosted else None,
                                        chasing=rush if chasing else None, round_frames=rounding)
                        assert out == pytest.approx((limit, 0, releases, hits))


def test_closed_lanes_and_chase_speed_limit_reach():
    briton, teuton, malay = ARMIES[1], ARMIES[4], ARMIES[29]
    assert a.opening(briton, teuton, 0) == pytest.approx((7 / 0.88, 0, 4, 4))
    assert a.opening(briton, teuton, 12) == pytest.approx((19 / 0.88, 12, 11, 11))
    assert a.opening(briton, malay, 12) == pytest.approx((13.4 / 1.2, 6.4, 6, 6))
    assert a.opening(briton, teuton, 12, pause=5) == a.opening(briton, teuton, 0)
    assert a.opening(briton, ARMIES[21], 0).seconds == 6  # Kamayuk reaches one tile away.
    with pytest.raises(ValueError):
        a.opening(malay, briton, 12)
    with pytest.raises(ValueError):
        a.opening(briton, teuton, -1)
    with pytest.raises(ValueError):
        a.opening(briton, teuton, math.inf)


def test_short_minimum_range_exact_ties_and_a_launch_that_arrives_late():
    archer = {"speed": 1, "range": 3, "reload": 2,
              "timing": dict(frame_delay=1, frame_seconds=1, min_range=0, projectile_speed=1)}
    melee = {"speed": 1, "range": 0}
    assert a.opening(archer, melee, 0) == (3, 0, 1, 1)
    assert a.opening(archer, dict(melee, range=1), 0) == (2, 0, 1, 0)
    archer["timing"]["min_range"] = 2.1
    assert a.opening(archer, melee, 0) == (3, 0, 0, 0)
    # Catch-up during movement, well before the next command.
    archer["timing"]["min_range"] = 0
    assert a.opening(archer, dict(melee, speed=2), 12) == (1.75, 0.5, 1, 1)


def test_all_pairs_close_within_the_available_lane_and_summary_is_current(tmp_path):
    rush = a.rush_settings()
    armies = list(ARMIES.values())
    rows = list(a.screen(armies, rush))
    assert len(rows) == 26 * 36 * 4 * 7
    lookup = {u["unit_id"]: u for u in armies}
    for r in rows:
        firing, closing = lookup[r["Ranged ID"]], lookup[r["Melee ID"]]
        pace = closing["speed"] * (2 if r["Rush side"] in ("both", "melee") else 1)
        covered = firing["range"] - closing["range"] + r["Tiles used"]
        assert r["Contact seconds"] * pace == pytest.approx(covered, abs=0.00021)
        assert 0 <= r["Tiles used"] <= r["Room"]
        assert 0 <= r["Arrivals"] <= r["Launches"]
        assert r["Arrivals floor"] >= r["Arrivals"]
    with (ROOT / "docs/cba-hero-hits.csv").open(encoding="utf-8", newline="") as file:
        names = {int(r["Unit ID"]): (r["Civilization"], r["Castle target"]) for r in csv.DictReader(file)}
    path = tmp_path / "summary.csv"
    a.write_rows(path, list(a.summary(armies, rows, names)))
    assert (ROOT / "docs/cba-approaches.csv").read_text(encoding="utf-8") == path.read_text(encoding="utf-8")
