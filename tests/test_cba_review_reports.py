"""Test the offline balance reports without a player recording or a game install."""

import csv
import json
import struct
import sys
import zlib
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def replay_review(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "modes/ra_speed"))
    import replay_review

    return replay_review


def test_replay_counts_unique_definitions_in_duplicated_scripts(replay_review):
    runtime = (
        b"CBA Hero 4v4 RA Speed v0.2.3\n"
        b"xsEffectAmount(cSetAttribute, 83, 140, 1, worldPlayer);\n"
        b"xsEffectAmount(cSetAttribute, 293, 140, 1, worldPlayer);\n"
        b'xsChatData("<YELLOW>2,000-2,500 kills | Super Khan");\n'
        b'xsChatData("<YELLOW>5,000+ kills | Dual Elite Khans");\n'
        b"cbaSpeedFrameDelay(owner, 1227, 5, enabled, reload);\n"
    )
    assert replay_review.scenario(runtime * 2) == {
        "version": "0.2.3", "worker_group_ids": 2, "hero_notices": 2, "rush_delay_ids": 1,
    }
    with pytest.raises(ValueError, match="one RA Speed"):
        replay_review.scenario(runtime + runtime.replace(b"0.2.3", b"0.2.4"))


def test_replay_deduplicates_selection_order_and_keeps_players_separate(replay_review):
    people = {"object_ids": [89001, 89002, 89003, 89004, 89005], "player_id": 3}
    report = replay_review.summarize([
        (1, "PATROL", people),
        (901, "DE_ATTACK_MOVE", {**people, "object_ids": list(reversed(people["object_ids"]))}),
        (902, "PATROL", {**people, "player_id": 8}),
        (903, "PATROL", {"object_ids": [89111], "player_id": 8}),
        (904, "PATROL", {"object_ids": [], "player_id": 4}),
        (905, "BUILD", {"building_id": 236, "object_ids": [82123, 82124]}),
        (906, "DE_QUEUE", {"unit_id": 1258, "amount": 5, "object_ids": [81341]}),
        (907, "CHAT", {"text": "do not export"}),
    ])
    assert report["combat"] == {"orders": 4, "above_four": 3, "median": 5}
    assert report["by_15_minute_start"][15]["orders"] == 3
    assert report["distinct_selections"] == {"orders": 3, "above_four": 2, "median": 5}
    assert report["players_with_orders"] == 2 and report["players_above_four_median"] == 1
    assert report["multiple_builder_orders"] == 1 and report["build_orders"] == {236: 1}
    assert report["unit_queue_orders"] == {1258: 1}
    assert "do not export" not in json.dumps(report) and "89001" not in json.dumps(report)


def test_known_replay_format_uses_color_for_teams_and_never_exports_names(replay_review):
    header = bytearray(146)
    struct.pack_into("<7sxfI", header, 0, b"VER 9.4", -1.0, 0x44E666)
    struct.pack_into("<4xI52xI", header, 40, 144, 8)

    def field(value=b""):
        return struct.pack("<2sH", b"\x60\x0a", len(value)) + value

    for color in range(8):
        header.extend(struct.pack("<4xi12xII", color, color + 1, 1) + bytes(4))
        header.extend(field() + bytes(1) + field() + field(b"private") + field(b"name"))
        header.extend(struct.pack("<12xi14x", 8 - color) + field())
    truncated = header[:-2]
    marker = b"int cbaSpeedTeam(int color = 0) {\n    if (color <= 4) return(1);"
    slots = replay_review.starting_sides(header + marker)
    assert slots[8] == (1, 1) and slots[1] == (2, 8) and len(slots) == 8
    assert "private" not in str(slots)
    assert replay_review.starting_sides(header) == {}
    assert replay_review.starting_sides(truncated + marker) == {}
    assert replay_review.starting_sides(header[:15] + b"x" + header[16:] + marker) == {}
    struct.pack_into("<i", header, 150, 7)
    assert replay_review.starting_sides(header + marker) == {}


def test_shared_orders_count_allies_once_and_require_known_sides_and_large_groups(replay_review):
    slots = {8: (1, 5), 6: (1, 23), 2: (2, 5)}
    group = {"object_ids": list(range(5)), "x": 10, "y": 20, "player_id": 8}
    actions = [
        (1, "PATROL", group),
        (2, "PATROL", {**group, "player_id": 2}),
        (3, "PATROL", {**group, "player_id": 6, "x": 18.1}),
        (3, "PATROL", {**group, "player_id": 6, "object_ids": list(range(4))}),
        (5, "PATROL", group),
        (6, "FORMATION", {"formation_id": 7}),
        (9, "DE_ATTACK_MOVE", {**group, "player_id": 6, "x": 18}),
        (10, "FORMATION", {"formation_id": 2}),
        (21, "PATROL", group),
    ]
    assert replay_review.summarize(actions)["shared_targets"] is None
    result = replay_review.summarize(actions, slots)
    assert result["starting_civilizations_by_side"] == {1: [5, 23], 2: [5]}
    assert result["formation_orders"] == {"staggered": 1, "line": 1}
    assert result["shared_targets"] == {
        "orders_above_four": 6, "allied_order_within_8_tiles_by_seconds": {4: 2, 8: 3, 12: 4},
    }


def test_replay_needs_a_matching_postgame_clock(monkeypatch, tmp_path, replay_review):
    fast = SimpleNamespace(
        Operation=SimpleNamespace(SYNC=1, POSTGAME=2, ACTION=3),
        meta=lambda stream: None,
        operation=lambda stream: {
            b"s": (1, (12345,)), b"p": (2, {"world_time": 12345}), b"x": (2, {"world_time": 123}),
        }[stream.read(1)],
    )
    monkeypatch.setitem(sys.modules, "mgz", SimpleNamespace(fast=fast))
    path = tmp_path / "sample.aoe2record"
    compressed = zlib.compress(b"CBA Hero 4v4 RA Speed v0.2.3", wbits=-15)
    prefix = (len(compressed) + 8).to_bytes(4, "little") + bytes(4) + compressed
    path.write_bytes(prefix + b"sp")
    report = replay_review.review(path)
    assert report["seconds"] == 12.345 and report["combat"]["median"] is None
    path.write_bytes(prefix + b"s")
    with pytest.raises(ValueError, match="completed replay"):
        replay_review.review(path)
    path.write_bytes(prefix + b"sx")
    with pytest.raises(ValueError, match="clock"):
        replay_review.review(path)


def test_commander_report_checks_non_commander_records_and_flags(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "modes/ram"))
    import commander_review

    actor = SimpleNamespace(
        type_50=SimpleNamespace(frame_delay=10, break_off_combat=0, garrison_firepower=1, interrupt_frame=-1),
        bird=SimpleNamespace(search_radius=6), line_of_sight=7, collision_size_x=0.25, collision_size_y=0.25,
        terrain_restriction=28, voice=42,
    )
    old = deepcopy(actor)
    old.type_50.break_off_combat = 1
    old.type_50.frame_delay = 0
    snapshot = {"old": (1, [("Gaia", "Fallback", old, 0.05, 30, 7), ("Test", "Hero", old, 0.05, 30, 7)]),
                "new": (1, [("Gaia", "Fallback", actor, 0.05, 30, 7), ("Test", "Hero", actor, 0.05, 30, 7)])}
    monkeypatch.setattr(commander_review, "read_package", snapshot.__getitem__)
    monkeypatch.setattr(commander_review, "asdict", lambda unit: json.loads(
        json.dumps(unit, default=vars),
    ))
    row, = commander_review.comparison("old", "new")
    assert row["Old ability flags"] == 1 and row["New ability flags"] == 0
    assert row["Old release (s)"] == 0 and row["New release (s)"] == 0.5
    actor.type_50.break_off_combat = 1
    with pytest.raises(ValueError, match="starting profile"):
        list(commander_review.comparison("old", "new"))
    actor.voice = 71
    with pytest.raises(ValueError, match="commander change"):
        list(commander_review.comparison("old", "new"))
    snapshot["new"] = (2, snapshot["new"][1])
    with pytest.raises(ValueError, match="outside"):
        list(commander_review.comparison("old", "new"))


def test_commander_csv_covers_every_playable_civilization():
    with (ROOT / "docs/ram-commander-comparison.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    catalog = json.loads((ROOT / "modes/ram/assets/leaders/catalog.json").read_text(encoding="utf-8"))
    assert len(rows) == len(catalog["civilizations"]) == 62
    for row, expected in zip(rows, catalog["civilizations"], strict=True):
        assert (row["Civilization"], row["Commander"]) == (
            expected["display_civilization"], expected["leader_name"],
        )
        assert row["New ability flags"] == "0"
        assert float(row["New sight"]) == 7 and float(row["New search"]) == 6
        assert float(row["New collision radius"]) == 0.25
        assert abs(float(row["New release (s)"]) - 0.5) <= float(row["Frame duration (s)"]) / 2 + 0.0001


@pytest.mark.parametrize("mode", ["ram", "ra_speed"])
def test_trial_screen_isolates_individual_defence_changes(monkeypatch, mode):
    monkeypatch.syspath_prepend(str(ROOT / "modes/ram"))
    import frontline_review as review
    from army_balance import hit_damage

    control, trial = review.rosters(mode)
    assert control.keys() == trial.keys() == set(range(1, 63))
    expected = deepcopy(control)
    expected[4]["hp"] -= 4
    expected[29]["armour"][4] += 1
    assert expected == trial
    assert trial[4]["hp"] == 114 and trial[29]["armour"][4] == 4
    assert hit_damage(control[4], control[29]) == 15
    assert hit_damage(trial[4], trial[29]) == 14
    assert hit_damage(control[1], control[4]) == hit_damage(trial[1], trial[4]) == 5
    assert hit_damage(control[1], control[29]) == hit_damage(trial[1], trial[29]) == 5
    assert hit_damage(control[35], control[29]) == hit_damage(trial[35], trial[29])
    assert len(list(review.fixed_teams(control))) == 62
    assert len(list(review.ranged_teams())) == 8
    own, other = ([control[c] for c in team] for team in review.RANGED)
    net, hp, _ = review.metrics(own, other, review.CASES[1])
    reverse_net, reverse_hp, _ = review.metrics(other, own, review.CASES[1])
    assert net == pytest.approx(-reverse_net) and hp == pytest.approx(-reverse_hp)
    # Reproduce the original Spanish trial with all seven other timers fixed.
    # The team balance pass also changed Maya, Gurjaras, Turks and Burmese.
    assert own[0]["unit_id"] == 771
    prior = dict(own[0], seconds=12, cap=52 if mode == "ram" else 48)
    base = [dict(u, seconds=t) for u, t in zip(own[1:], (9, 15, 13), strict=True)]
    foes = [dict(u, seconds=t) for u, t in zip(other, (10, 9, 11, 13), strict=True)]
    assert round(review.metrics([prior, *base], foes, review.CASES[1])[0], 1) == 28.6
    assert round(review.metrics([own[0], *base], foes, review.CASES[1])[0], 1) == 40.7
    slower, _, _ = review.metrics([prior, *own[1:]], other, review.CASES[1])
    assert round(slower, 1) == 17.7
    assert round(net, 1) == 29.5


def test_all_building_hits_use_native_castle_and_relevant_team_grants(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "modes/ram"))
    import castle_review
    from army_balance import _numeric_keys, hit_damage, team_with_attacks

    data = json.loads((ROOT / "modes/ram/assets/balance/screen-inputs.json").read_text(encoding="utf-8"))
    units = {u["unit_id"]: _numeric_keys(u) for u in data["units"].values()}
    hits = dict(castle_review.castle_hits(units))
    assert len(hits) == 62
    assert hits[1970] == {"range": 11, "hit": 4, "bonus": {556: 3}}
    assert hits[530]["hit"] == 1 and hits[530]["bonus"] == {556: 2}
    assert hits[556]["bonus"] == {1749: 2} and hits[1009]["bonus"] == {1749: 1}
    assert {i for i, x in hits.items() if 556 in x["bonus"]} == {
        530, 559, 765, 868, 1131, 1802, 1970, 2175, 2389,
    }
    assert sum(bool(x["bonus"]) for x in hits.values()) == 11
    assert hits[1236]["hit"] == 9 and hits[1802]["hit"] == 1
    assert hits[239]["hit"] == 30 and hits[757]["hit"] == 16
    assert [uid for uid, r in hits.items() if r["range"] > 8] == [1970]
    double = team_with_attacks([units[1970], units[556], units[556]])[0]
    assert hit_damage(double, castle_review.CASTLE) == 7
    with (ROOT / "docs/cba-gathering.csv").open(encoding="utf-8", newline="") as s:
        expected = list(castle_review.comparison(units, csv.DictReader(s)))
    with (ROOT / "docs/cba-castle-attacks.csv").open(encoding="utf-8", newline="") as s:
        assert list(csv.DictReader(s)) == [{k: str(v) for k, v in r.items()} for r in expected]


def test_staggered_bursts_keep_observed_stats_and_isolate_uncertainty(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "modes/ram"))
    import burst_review
    import frontline_review

    control, _ = frontline_review.rosters("ra_speed")
    old = deepcopy(control)
    choices = burst_review.options(control[6], control[50])
    assert control == old
    assert choices[6]["5 releases"] == control[6]
    assert choices[50]["3 pierce"] == control[50]
    assert [u["secondary_profile"]["attack"][3] for u in choices[50].values()] == [1, 3, 5]
    assert {u["projectiles"] for u in choices[6].values()} == {5}
    for n, u in zip((3, 4, 5), choices[6].values(), strict=True):
        timing = u["timing"]
        gap = timing["frame_delay"] * timing["frame_seconds"]
        assert u["reload"] == pytest.approx(timing["base_reload"] + (n - 1) * gap)
    for u in choices[50].values():
        assert u["building_attack"] == old[50]["building_attack"]
        assert u["attack"] == old[50]["attack"]
    with pytest.raises(ValueError, match="Castle units"):
        burst_review.options(control[50], control[6])


def test_paired_frontlines_hold_support_fixed_and_boost_only_survivors(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "modes/ram"))
    import frontline_review as review

    control, trial = review.rosters("ra_speed")
    for matchup, first, second in (
        ("allies", [29, 4], []), ("malay_vs_teutons", [29], [4]), ("teutons_vs_malay", [4], [29]),
    ):
        full = list(review.paired_teams(control, matchup, False))
        short = list(review.paired_teams(trial, matchup, True))
        assert len(full) == len(short) == 60
        for (a, b), (c, d) in zip(full, short, strict=True):
            assert len(set(a + b)) == 8 and len(a) == len(b) == 4
            assert c == a[:-1] and d == b
            assert a[:len(first)] == first and b[:len(second)] == second
        supporting = [a[len(first):] + b[len(second):] for a, b in full]
        for seat in zip(*supporting, strict=True):
            assert set(seat) == set(control) - {4, 29}

    old = deepcopy(trial)
    normal = review.staged_roster(trial)
    fast = review.staged_roster(trial, {"movement_multiplier": 2, "fire_rate_multiplier": 1.8})
    for c, u in trial.items():
        assert normal[c] == dict(u, cap=u["cap"] - (0 if c == 14 else 1))
        assert fast[c] == dict(normal[c], speed=2 * u["speed"], reload=u["reload"] / 1.8)
    assert trial == old

    def fake_combat(left, right, case):
        assert len(right) == 4
        assert all(u["speed"] == normal[u["civ"]]["speed"] for u in right)
        return left[0]["hp"] - right[0]["hp"], 0, 1

    for roster in (control, trial):
        for c, u in roster.items():
            u["civ"] = c
    monkeypatch.setattr(review, "metrics", fake_combat)
    results = review.paired_review("ra_speed", control, trial)
    assert len(results) == 32 and sum(row["engagements"] for row in results) == 3840
    for row in results:
        assert row["net_kill_change"] == {
            "allies": 0, "malay_vs_teutons": 4, "teutons_vs_malay": -4,
        }[row["matchup"]]
    assert {row["state"] for row in review.paired_review("ram", control, trial)} == {"4v4"}
