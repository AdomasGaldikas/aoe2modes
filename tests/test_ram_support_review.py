"""Check the support inventory without requiring a game install or a proprietary DAT."""

import csv
from pathlib import Path
from statistics import median
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def review(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "modes/ram"))
    import support_review

    return support_review


def unit(producer=82, *, attack=True, replacement=-1, kind=6, unit_type=70):
    spot = SimpleNamespace(unit_id=producer, train_time=20)
    return SimpleNamespace(
        type=unit_type, class_=kind, blood_unit_id=replacement, name="DAT label",
        type_50=SimpleNamespace(attacks=[1] if attack else []),
        creatable=SimpleNamespace(train_locations=[spot]),
    )


def test_uses_placed_castles_and_real_command_post_units_only(review):
    roster = [
        None, unit(), unit(87), unit(), unit(49, unit_type=60), unit(2414, attack=False),
        unit(2414), unit(12), unit(12),
    ]
    entries = {
        (82, 1): {"Hero"}, (87, 2): {"Blocked producer"}, (82, 3): {"Castle wave"},
        (49, 4): {"Stale label"}, (2414, 5): {"Menu"}, (12, 7): {"Militia", "Levy"},
    }
    bans = ({3}, {82, 87}, set())
    assert list(review.support_units(roster, entries, bans)) == [
        (1, 82, "Hero", 20), (6, 2414, "DAT label", 20), (7, 12, "Levy / Militia", 20),
    ]


def test_checks_dismount_against_both_rush_and_hill_rules(review):
    civs = [None, SimpleNamespace(units=[None, unit(kind=12, replacement=2), unit()])]
    args = civs, {1: 1}, ({1}, set(), set())
    review.validate_roster(*args, {1, 2}, {6, 12})
    with pytest.raises(ValueError, match="Castle form 2"):
        review.validate_roster(*args, {1}, {6, 12})
    with pytest.raises(ValueError, match="Castle form 2"):
        review.validate_roster(*args, {1, 2}, {12})


def test_reviewed_support_catalog_covers_counters_and_conditional_forms():
    with (ROOT / "docs/cba-support-roster.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    by_id = {int(row["Unit ID"]): row for row in rows}
    assert len(by_id) == len(rows) == 97
    assert not ({320, 588, 1225, 1227, 1252, 1253, *range(2477, 2484)} & by_id.keys())
    assert {uid for uid, row in by_id.items() if row["Evidence"] == "DAT only"} == set(range(2459, 2476))
    for row in rows:
        assert int(row["Base training seconds"]) > 0
        minimum, mid, maximum = (
            float(row[f"{label} hit vs Castle armies"]) for label in ("Min", "Median", "Max")
        )
        hits = [float(v) for k, v in row.items() if k.startswith("Hit vs ") and k != "Hit vs Castle"]
        assert len(hits) == 62
        assert minimum >= 1 and (min(hits), median(hits), max(hits)) == (minimum, mid, maximum)
    assert float(by_id[359]["Hit vs War Elephant"]) > float(by_id[359]["Hit vs Elite Teutonic Knight"])
    assert float(by_id[1258]["Hit vs Castle"]) > float(by_id[1258]["Max hit vs Castle armies"])
    # Alexander's Axeman bypasses normal armour on troops. Siege and Castles keep theirs.
    axeman = by_id[2466]
    assert float(axeman["Hit vs Castle"]) == 3
    assert float(axeman["Min hit vs Castle armies"]) == 5
    assert float(axeman["Hit vs Organ Gun"]) == 5
    assert float(axeman["Hit vs Elite Hussite Wagon"]) == 6
    # Opening armour grants apply before the Serjeant's 40% bonus resistance.
    assert float(by_id[5]["Hit vs Elite Serjeant"]) == 19
    assert float(by_id[185]["Hit vs Elite Serjeant"]) == 2.4
    assert float(by_id[359]["Hit vs War Elephant"]) == 64
    assert float(by_id[359]["Hit vs Elite Karambit Warrior"]) == 2
