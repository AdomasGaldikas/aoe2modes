"""Combat-screen contracts; no claim that this reproduces native DE outcomes."""

import importlib.util
import json
import math
from copy import deepcopy
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location(
    "ram_army_balance", Path(__file__).resolve().parents[1] / "modes/ram/army_balance.py"
)
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)


def unit(**changes):
    result = {
        "hp": 100.0,
        "speed": 1.0,
        "range": 0.0,
        "reload": 2.0,
        "attack": {4: 10.0},
        "armour": {3: 0.0, 4: 0.0},
        "cap": 60,
        "seconds": 10,
        "accuracy": 1.0,
        "projectiles": 1.0,
        "splash": 0.0,
        "unit_id": 100,
        "class": 6,
        "automatic_tech_candidates": [],
    }
    result.update(changes)
    return result


def test_armour_classes_preserve_counter_and_do_not_invent_damage_to_unrelated_classes():
    spear = unit(attack={4: 4, 8: 15})
    infantry = unit(armour={4: 1, 3: 0, 1: 0})
    cavalry = unit(armour={4: 1, 3: 0, 8: 0})
    assert a.hit_damage(spear, infantry) == 3
    assert a.hit_damage(spear, cavalry) == 18


def test_leitis_ignores_melee_armour_but_does_not_ignore_cavalry_counter_damage():
    leitis = unit(attack={4: 16}, ignore_armour=True, armour={4: 2, 3: 1, 8: 0})
    heavy = unit(armour={4: 8, 3: 2})
    assert a.hit_damage(leitis, heavy) == 16
    ordinary = deepcopy(leitis)
    ordinary["ignore_armour"] = False
    assert a.hit_damage(ordinary, heavy) == 8
    assert a.hit_damage(unit(attack={4: 4, 8: 15}), leitis) == 17


def test_secondary_projectiles_use_their_own_armour_classes_and_damage_floor():
    shooter = unit(attack={3: 8}, range=5, projectiles=5, secondary_profile={"attack": {3: 3, 4: 0}})
    target = unit(armour={4: 0, 3: 2})
    assert a.damage_per_second(shooter, target) == 5
    assert a.volley_damage(shooter, unit()) == 8 + 4 * 3
    assert a.volley_damage(shooter, unit(armour={4: -3, 3: 8})) == 1 + 4 * 3
    with pytest.raises(ValueError, match="secondary attack"):
        a.volley_damage(unit(projectiles=2), target)


@pytest.fixture
def roster():
    path = Path(__file__).resolve().parents[1] / "modes/ram/assets/balance/screen-inputs.json"
    rows = json.loads(path.read_text(encoding="utf-8"))["units"]
    return {int(civ): a._numeric_keys(row) for civ, row in rows.items()}


def test_measured_volleys_and_chemistry_respect_each_native_definition(roster):
    assert {c for c, u in roster.items() if u["projectiles"] > 1} == {6, 24, 34, 39, 50}
    assert roster[6]["secondary_projectile"] == roster[6]["projectile"] == 522
    assert roster[6]["timing"]["base_reload"] == pytest.approx(2.4)
    assert roster[6]["timing"]["extra_delays"] == 4
    assert roster[6]["reload"] == pytest.approx(2.4 + 4 * 19 * 0.011666667, abs=0.0001)
    assert roster[34]["secondary_projectile"] == 510
    assert roster[18]["projectile"] == 471
    assert roster[28]["projectiles"] == 1  # Double Crossbow is not a startup grant.
    # Padded Armour absorbs a point on every ordinary arrow, including
    # secondary projectiles that do not receive the primary's Fletching.
    for civ, expected in {6: 19, 24: 25, 34: 11, 39: 22, 28: 9}.items():
        assert a.volley_damage(roster[civ], roster[6], all_landed=True) == expected
        assert a.volley_damage(roster[civ], roster[6]) <= expected
    assert a.volley_damage(roster[24], roster[37], all_landed=True) == 16
    assert a.volley_damage(roster[39], unit(armour={3: 5, 11: 1, 17: 1}), all_landed=True) == 31


def test_wu_uses_its_short_burst_against_castle_troops(roster):
    wu = roster[50]
    assert wu["unit_id"] == 1970
    assert (wu["range"], wu["projectiles"], wu["reload"]) == pytest.approx((7, 3, 3.5 + 2 / 3))
    assert wu["timing"]["extra_delays"] == 2
    assert wu["secondary_profile"]["estimated"] is True
    assert a.volley_damage(wu, unit(), all_landed=True) == 7 + 2 * 3
    assert a.volley_damage(wu, roster[4], all_landed=True) == 4 + 2 * 1
    target = wu["building_attack"]
    assert (target["range"], target["projectiles"], target["reload"]) == (11, 1, 3.5)
    assert target["timing"]["frame_seconds"] == pytest.approx(0.05)


def test_armour_bypass_respects_siege_and_buildings(roster):
    leitis, composite = roster[35], roster[44]
    assert {c for c, u in roster.items() if 20 in u["armour"]} == {24, 28, 39}
    for defender, melee, pierce in ((roster[4], 17, 5), (roster[24], 15, 1), (roster[28], 16, 1),
                                    (roster[39], 16, 1), ({"armour": {4: 8, 3: 11, 11: 8}}, 9, 1)):
        assert a.hit_damage(leitis, defender) == melee
        assert a.hit_damage(composite, defender) == pierce
    assert a.hit_damage(leitis, {"armour": {4: -3, 20: 0}}) == 20


def test_bonus_resistance_reduces_only_matched_bonus_after_armour(roster):
    serjeant = roster[37]
    assert serjeant["bonus_damage_resistance"] == pytest.approx(0.4)
    assert 771 in serjeant["applied_technology_ids"] and not serjeant["unsupported_combat_effects"]
    target = dict(serjeant, armour={4: 2, 3: 1, 1: 2})
    assert a.hit_damage(unit(attack={4: 4, 3: 5, 1: 7, 8: 15}), target) == 2 + 4 + 3
    assert a.hit_damage(unit(attack={1: 3}), target) == 1
    assert a.hit_damage(unit(attack={4: 7, 1: 7}, ignore_armour=True), target) == 7 + 3


def test_packed_lines_treat_chakrams_and_ballista_bolts_differently(roster):
    for civ, expected in ((42, [4, 8, 12]), (28, [9, 13.5, 18])):
        assert [a.volley_damage(roster[civ], roster[6], crowded=True, formation=f)
                for f in ("loose", "mixed", "packed")] == expected
    for civ in (24, 28, 42):
        single = [a.volley_damage(roster[civ], roster[6], formation=f) for f in a.FORMATIONS]
        assert len(set(single)) == 1
    archer = unit(attack={3: 10}, accuracy=0.5, range=5)
    assert a.volley_damage(archer, unit(), crowded=True) == pytest.approx(5 + 5 * 0.35 * 0.5)
    archer["projectile_profile"] = {"smart_mode": 2}
    assert a.volley_damage(archer, unit(), crowded=True) == pytest.approx(5 + 5 * 0.35)


def test_recovery_depends_on_enemy_bodies_and_does_not_require_friendly_melee():
    shooter = unit(cap=2, attack={3: 10}, range=15, accuracy=0.5, reload=1)
    for enemies, expected in ((1, 10), (5, 11.75)):
        target = unit(cap=enemies, hp=1000)
        for left in ([shooter], [shooter, unit()]):
            result = a.simulate_teams(left, [target], seconds=1, full_start=True, muster_seconds=None)
            assert result["kills"][0] * 1000 == pytest.approx(expected)
    with pytest.raises(ValueError, match="formation"):
        a.simulate_teams([shooter], [unit()], formation="unknown")


def test_team_modifiers_are_local_deduplicated_and_use_existing_classes(roster):
    original = deepcopy(roster)
    team = [roster[i] for i in (4, 8, 51, 53, 53, 28)]
    infantry, cavalry, wei, khitan, _, ballista = a.team_with_attacks(team)
    assert infantry["attack"][15] == khitan["attack"][15] == 2
    assert cavalry["attack"][20] == wei["attack"][20] == 2
    assert 20 not in ballista["attack"]
    assert a.hit_damage(infantry, roster[1]) == a.hit_damage(roster[4], roster[1]) + 2
    assert a.hit_damage(cavalry, roster[24]) == a.hit_damage(roster[8], roster[24]) + 2
    assert a.hit_damage(cavalry, roster[1]) == a.hit_damage(roster[8], roster[1])
    assert a.team_with_attacks([roster[4]]) == [original[4]]
    assert roster == original


def test_every_measured_pair_has_finite_damage_across_formation_choices(roster):
    assert len(roster) == 62
    for shooter in roster.values():
        for target in roster.values():
            rates = [
                a.damage_per_second(shooter, target, True, formation=f) for f in ("loose", "mixed", "packed")
            ]
            assert 0 < rates[0] <= rates[1] <= rates[2] and math.isfinite(rates[2])


def test_special_charge_type_is_not_misread_as_infinite_damage():
    ordinary = unit()
    weird = unit(charge=1.0, recharge=1e18, charge_type=6)
    assert a.damage_per_second(weird, ordinary) == a.damage_per_second(ordinary, ordinary)
    charge = unit(charge=25.0, recharge=0.625, charge_type=1)
    assert a.damage_per_second(charge, ordinary) > a.damage_per_second(ordinary, ordinary)


def test_passive_civ_hp_bonus_requires_actual_prerequisite_and_native_target():
    base = unit(class_=12)
    base["class"] = 12
    base["automatic_tech_candidates"] = [
        {"id": 0, "requirements": [-1] * 6, "required_count": 0},
        {"id": 1, "requirements": [102, -1, -1, -1, -1, -1], "required_count": 1},
    ]
    techs = [{"civ": 9, "effect_id": 0}, {"civ": 9, "effect_id": 1}]
    techs += [{"civ": -1, "effect_id": -1} for _ in range(103)]
    snapshot = {
        "units": {9: base},
        "techs": techs,
        "effects": [
            {"commands": [{"type": 5, "a": -1, "b": 12, "c": 0, "d": 1.25}]},
            {"commands": [{"type": 4, "a": 100, "b": -1, "c": 9, "d": 1026.0}]},
        ],
    }
    early = a.apply_passive_technologies(snapshot)
    later = a.apply_passive_technologies(snapshot, age="castle")
    assert early[9]["hp"] == 125
    assert early[9]["attack"][4] == 10
    assert later[9]["attack"][4] == 12
    base["attack"] = {3: 8}
    assert a.apply_passive_technologies(snapshot, age="castle")[9]["attack"] == {3: 8}
    snapshot["effects"][1]["commands"][0]["d"] = -769
    assert a.apply_passive_technologies(snapshot, age="castle")[9]["attack"] == {3: 7}
    assert base["hp"] == 100


def test_mixed_team_trials_are_reproducible_and_use_distinct_lineups():
    units = {
        1: unit(),
        2: unit(hp=180, armour={4: 3, 3: 2}, speed=0.85),
        3: unit(hp=50, range=6, attack={3: 7}),
        4: unit(hp=70, range=4, attack={3: 5, 1: 8}),
    }
    first = a.mixed_team_screen(units, draws=4, team_sizes=(1, 2))
    assert first == a.mixed_team_screen(units, draws=4, team_sizes=(1, 2))
    assert len(first["trials"]) == 16
    for trial in first["trials"]:
        assert set(trial["left"]).isdisjoint(trial["right"])
    trial = next(t for t in first["trials"] if len(t["left"]) == 2)
    assert len(set(trial["left"] + trial["right"])) == 4


def test_mixed_team_combat_is_symmetric_under_side_swap_and_not_a_pure_mirror():
    frontline = unit(hp=200, attack={4: 14}, armour={4: 3, 3: 3}, speed=0.8)
    archer = unit(hp=40, attack={3: 7}, range=6)
    cavalry = unit(hp=120, attack={4: 12}, speed=1.4, armour={4: 2, 3: 2})
    skirmisher = unit(hp=50, attack={3: 4, 15: 6}, range=4)
    left = [frontline, archer]
    right = [cavalry, skirmisher]
    forward = a.simulate_teams(left, right, seconds=45)
    reverse = a.simulate_teams(right, left, seconds=45)
    assert forward["advantage"] == pytest.approx(-reverse["advantage"])
    assert forward["remaining_hp"] == pytest.approx(reverse["remaining_hp"][::-1])
    assert sum(forward["kills"]) > 0


def test_more_replacements_and_durability_improve_same_matchup_screen():
    baseline = unit()
    opponent = unit(range=3, attack={4: 10})
    stronger = unit(hp=118, cap=72, seconds=9)
    old = a.simulate_teams([baseline], [opponent], seconds=60)
    new = a.simulate_teams([stronger], [opponent], seconds=60)
    assert new["advantage"] > old["advantage"]


def test_all_civilization_rules_are_complete_and_bounded_without_changing_unit_identity():
    units = {1: unit(hp=40), 2: unit(hp=300, range=6)}
    rules = a.propose_rules(units)
    updated = a.with_rules(units, rules)
    assert set(rules) == set(units)
    for cid, row in rules.items():
        assert 0.75 <= row["army_cap"] / units[cid]["cap"] <= 1.25
        assert 0.75 <= row["spawn_seconds"] / units[cid]["seconds"] <= 1.25
        assert updated[cid]["attack"] == units[cid]["attack"]
        assert updated[cid]["range"] == units[cid]["range"]
    with pytest.raises(ValueError, match="every civilization"):
        a.with_rules(units, {1: rules[1]})


def test_composite_bowman_bypasses_pierce_armour_from_native_id_or_mechanics_bit():
    archer = unit(unit_id=1802, attack={3: 4}, range=4)
    heavy = unit(armour={4: 8, 3: 9})
    assert a.hit_damage(archer, heavy) == 4
    explicit = unit(attack={3: 7}, range=5, break_off_combat=1)
    assert a.hit_damage(explicit, heavy) == 7
    ordinary = unit(attack={3: 7}, range=5)
    assert a.hit_damage(ordinary, heavy) == 1


def test_half_population_caps_are_explicit_sensitivity_choices_not_engine_claims():
    karambit = unit(cap=60, population_per_body=0.5)
    assert a.unit_limit(karambit) == 60
    assert a.unit_limit(karambit, "population") == 120
    defaults = unit(cap=60)
    assert a.unit_limit(defaults, "population") == 60
    full_body = a.simulate_teams([karambit], [defaults], seconds=1, full_start=True)
    full_population = a.simulate_teams(
        [karambit], [defaults], seconds=1, full_start=True, cap_basis="population"
    )
    assert full_body["body_limits"][0] == [60]
    assert full_population["body_limits"][0] == [120]
    assert full_population["cap_basis"] == "population"
    with pytest.raises(ValueError, match="finite and positive"):
        a.unit_limit(unit(population_per_body=0))


def test_paired_rounds_give_each_civ_equal_exposure_in_every_lineup_position():
    units = {i: unit(hp=40 + i * 10, range=4 if i % 2 else 0) for i in range(1, 10)}
    report = a.mixed_team_screen(units, draws=19, team_sizes=(1, 2, 4))
    assert set(report["by_team_size"]) == {"1", "2", "4"}
    for size, section in report["by_team_size"].items():
        assert len(set(section["sample_count"].values())) == 1
        expected = section["paired_rounds"] * 4 * int(size)
        assert set(section["sample_count"].values()) == {expected}
        assert all(len(set(v)) == 1 for v in section["lineup_position_counts"].values())
        trials = section["trials"]
        for first, second in zip(trials[::2], trials[1::2], strict=True):
            assert first["left"] == second["right"]
            assert first["right"] == second["left"]
            assert first["normalized_hp_advantage"] == pytest.approx(-second["normalized_hp_advantage"])
            assert first["killfeed_advantage"] == pytest.approx(-second["killfeed_advantage"])


def test_fresh_build_up_and_full_field_are_distinct_scenarios():
    ordinary = unit()
    fresh = a.simulate_teams([ordinary], [ordinary], seconds=1)
    full = a.simulate_teams([ordinary], [ordinary], seconds=1, full_start=True)
    assert fresh["remaining_units"][0][0] == pytest.approx(0.4)
    assert full["remaining_units"][0][0] == 60
    assert fresh["kills"] == full["kills"] == [0, 0]
    assert fresh["remaining_hp_fraction"][0] < full["remaining_hp_fraction"][0]


def test_wide_contacts_allow_melee_to_use_more_of_its_existing_field_force():
    melee = unit(hp=100, attack={4: 10}, cap=100)
    ranged = unit(hp=40, attack={3: 6}, range=5, cap=100)
    frontal = a.simulate_teams([melee], [ranged], seconds=30, full_start=True, frontage=8)
    wide = a.simulate_teams([melee], [ranged], seconds=30, full_start=True, frontage=8, contact_mode="wide")
    assert wide["normalized_hp_advantage"] > frontal["normalized_hp_advantage"]


def test_melee_width_and_half_population_are_independent_for_gathered_armies(roster):
    malay = dict(roster[29], cap=76, seconds=6)
    same = dict(malay, collision=0.2, population_per_body=1)
    options = dict(seconds=25, muster_seconds=180, castles=4)
    equal = a.simulate_teams([malay], [same], **options)
    width = a.simulate_teams([malay], [same], frontage_basis="width", **options)
    weighted = a.simulate_teams([malay], [same], cap_basis="population", frontage_basis="width", **options)
    assert equal["kills"][0] == equal["kills"][1]
    assert width["kills"][0] > width["kills"][1]
    assert equal["starting_units"] == width["starting_units"] == [[76], [76]]
    assert weighted["starting_units"] == [[120], [76]]
    with pytest.raises(ValueError, match="frontage_basis"):
        a.simulate_teams([malay], [same], frontage_basis="area")


def test_equal_hp_trades_can_feed_unequal_native_hero_progress():
    small = unit(hp=50, attack={4: 5}, cap=40, seconds=100)
    large = unit(hp=100, attack={4: 10}, cap=20, seconds=100)
    outcome = a.simulate_teams([small], [large], seconds=15, full_start=True, frontage=100)
    assert outcome["kills"][1] > outcome["kills"][0] * 1.5
    assert outcome["hp_per_kill"] == pytest.approx([100, 50])
    assert outcome["hp_trade_ratio"] == pytest.approx(1, abs=0.08)
    assert outcome["kill_trade_ratio"] < 0.65
    assert outcome["enemy_hero_kills_fed"] == outcome["kills"][::-1]


def test_muster_uses_whole_castle_waves_and_keeps_replacements_at_home():
    attackers = [unit(seconds=9), unit(seconds=13, cap=5)]
    defenders = [unit(seconds=12)]
    result = a.simulate_teams(attackers, defenders, seconds=20, muster_seconds=60, castles=2)
    assert result["starting_units"] == [[12, 5], [10]]
    assert result["births"] == [0, 0]


@pytest.mark.parametrize("rush,allies", [(False, 3), (True, 2)])
def test_fixed_slot_uses_identical_teams_and_equal_exposure(monkeypatch, rush, allies):
    units = {c: unit(unit_id=c) for c in range(1, 9)}
    attackers = {c: dict(u, speed=2) for c, u in units.items()} if rush else None
    seen = []
    simulate = a.simulate_teams

    def capture(left, right, **settings):
        assert len(left) == allies + 1 and len(right) == 4
        assert all(u["speed"] == (2 if rush else 1) for u in left)
        assert all(u["speed"] == 1 for u in right)
        seen.append([u["unit_id"] for u in left + right])
        return simulate(left, right, **settings)

    monkeypatch.setattr(a, "simulate_teams", capture)
    result = a.compare_team_slot(units, attackers=attackers)
    assert result["lineups_per_unit"] == 8 and result["engagements"] == len(seen) == 64
    assert set(result["kill_margin_delta"].values()) == {0}
    assert set(result["hp_margin_delta_pp"].values()) == {0}
    for batch in range(0, 64, 8):
        assert {line[0] for line in seen[batch:batch + 8]} == set(units)
        assert all(line[1:] == seen[batch][1:] for line in seen[batch:batch + 8])
        assert len(set(seen[batch][1:])) == allies + 4
    for position in range(1, allies + 5):
        assert {line[position] for line in seen[::8]} == set(units)


def test_fixed_slot_scores_centered_and_sensitive_to_a_stronger_ally():
    units = {c: unit(unit_id=c) for c in range(1, 9)}
    units[8] = unit(unit_id=8, hp=180, attack={4: 18})
    before = deepcopy(units)
    result = a.compare_team_slot(units, seed=7, contact="wide")
    assert result == a.compare_team_slot(dict(reversed(list(units.items()))), seed=7, contact="wide")
    for metric in ("kill_margin_delta", "hp_margin_delta_pp"):
        assert result[metric][8] > 0
        assert result[metric][1] < 0
        assert abs(sum(result[metric].values())) < 0.001
    assert units == before
    with pytest.raises(ValueError, match="same civilizations"):
        a.compare_team_slot(units, attackers={})
    with pytest.raises(ValueError, match="Gather long enough"):
        a.compare_team_slot(units, muster=1)
