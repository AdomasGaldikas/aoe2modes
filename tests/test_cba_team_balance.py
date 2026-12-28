"""Keep the published examples tied to the current RAM and RA Speed rosters."""

import csv
import importlib
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def rows(file):
    with (ROOT / "docs" / file).open(newline="", encoding="utf8") as stream:
        return list(csv.DictReader(stream))


@pytest.mark.parametrize(("label", "mode", "delay"), [
    ("RAM", "ram", 6), ("Speed", "ra_speed", 6), ("Rush", "ra_speed", 3),
])
def test_field_review_follows_all_current_armies(label, mode, delay):
    with (ROOT / "modes" / mode / "mode.toml").open("rb") as stream:
        rules = tomllib.load(stream)["civilization_balance"]["adjustments"]
    names = [r["Enemy"] for r in rows("cba-counter-teams.csv")]
    assert len(set(names)) == len(rules) == 62
    armies = dict(zip(names, rules, strict=True))
    reviewed = [r for r in rows("cba-team-balance.csv") if r["Mode"] == label]
    times = [100, 180] if label == "Rush" else [60, 100, 180]
    assert len(reviewed) == len(times) * len(names)
    for t in times:
        sample = [r for r in reviewed if int(r["Gather seconds"]) == t]
        assert {r["Civilization"] for r in sample} == set(names)
        for row in sample:
            rule = armies[row["Civilization"]]
            seconds = rule["spawn_seconds"]
            cap = rule["army_cap"] - (rule["civilization"] != 14)
            assert int(row["New base interval"]) == seconds
            assert int(row["New count"]) == min(4 * (t // seconds), cap)
            assert int(row["New repeated count"]) == min(4 * (t // (seconds + delay)), cap)
            assert 0 <= int(row["New repeated ahead of 62"]) <= 62
        old = sum(int(row["Old repeated ahead of 62"]) > 31 for row in sample)
        new = sum(int(row["New repeated ahead of 62"]) > 31 for row in sample)
        assert new < old, (label, t, old, new)


def test_all_counter_examples_use_four_distinct_civilizations(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "modes/ram"))
    monkeypatch.chdir(ROOT)
    counter = importlib.import_module("counter_teams")
    published = rows("cba-counter-teams.csv")
    assert len(published) == 62
    assert published == [{k: str(v) for k, v in r.items()} for r in counter.responses()]
    choices = {row["Enemy"] for row in published}
    for row in published:
        team = row["Four allies"].split(", ")
        assert len(set(team)) == len(team) == 4
        assert set(team) <= choices - {row["Enemy"]}
        margins = [float(v) for k, v in row.items() if k.endswith("s") and k != "Four allies"]
        assert len(margins) == 8
        assert min(margins) == float(row["Smallest margin"]) > 0


def test_full_army_examples_survive_both_frontages(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "modes/ram"))
    monkeypatch.chdir(ROOT)
    review = importlib.import_module("full_army_review")
    table = rows("cba-full-armies.csv")
    assert table == [{k: str(v) for k, v in r.items()} for r in review.full_responses()]
    original = {r["Enemy"]: r["Four allies"] for r in rows("cba-counter-teams.csv")}
    assert len(table) == len(original) == 62
    assert {r["Opponent"] for r in table} == set(original)
    for r in table:
        members = r["Four allies"].split(", ")
        assert len(set(members)) == len(members) == 4
        assert set(members) <= set(original) - {r["Opponent"]}
        values = [float(v) for k, v in r.items() if k.endswith((" front", " wide"))]
        assert len(values) == 18
        assert min(values) == float(r["Lowest full margin"]) > 0
        assert float(r["Lowest timed margin"]) > 0
        same = r["Four allies"] == original[r["Opponent"]]
        assert same == (int(r["Original positive cases of 18"]) == 18)
