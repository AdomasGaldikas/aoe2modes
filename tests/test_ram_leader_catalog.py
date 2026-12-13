"""The complete leader catalog must select land combat units and flag proxies."""

import json
import math
import tomllib
from copy import deepcopy
from importlib import import_module
from pathlib import Path
from types import SimpleNamespace

import pytest

from aoe2modes import registry
from aoe2modes.builder import _load_build_module

ROOT = Path(__file__).resolve().parents[1]
MODE = ROOT / "modes/ram"
leaders = import_module(_load_build_module(registry.get("ram")).__name__ + ".civilization_leaders")


def test_every_leader_keeps_the_original_population_cost_without_economic_prices():
    original = (SimpleNamespace(type=1, amount=55, flag=1), SimpleNamespace(type=3, amount=65, flag=1),
                SimpleNamespace(type=4, amount=1, flag=0))
    costs = leaders._leader_costs(original)
    assert [(cost.type, cost.amount, cost.flag) for cost in costs] == [(1, 0, 1), (3, 0, 1), (4, 1, 0)]
    assert original[0].amount == 55 and original[1].amount == 65


def _storage(kind, amount, flag):
    return SimpleNamespace(type=kind, amount=amount, flag=flag)


def test_half_population_donor_inherits_khan_accounting_and_preserves_other_resources():
    donor = (_storage(4, -0.5, 2), _storage(11, 0.5, 2), _storage(19, 0.5, 1),
             _storage(3, 42, 7))
    khan = (_storage(4, -1.0, 2), _storage(11, 1.0, 2), _storage(19, 1.0, 1),
            _storage(3, 99, 5))
    result = leaders._leader_population_storages(donor, khan)
    assert [(s.type, s.amount, s.flag) for s in result] == [
        (4, -1.0, 2), (11, 1.0, 2), (19, 1.0, 1), (3, 42, 7),
    ]
    assert [(s.type, s.amount, s.flag) for s in donor[:3]] == [
        (4, -0.5, 2), (11, 0.5, 2), (19, 0.5, 1),
    ]
    result[0].amount = -2
    assert khan[0].amount == -1.0 and donor[0].amount == -0.5


@pytest.mark.parametrize(
    "bad_storage", ["donor_missing", "donor_duplicate", "khan_missing", "khan_duplicate"],
)
def test_population_storage_rejects_missing_or_duplicate_types(bad_storage):
    donor = [_storage(4, -0.5, 2), _storage(11, 0.5, 2), _storage(19, 0.5, 1)]
    khan = [_storage(4, -1.0, 2), _storage(11, 1.0, 2), _storage(19, 1.0, 1)]
    target = donor if bad_storage.startswith("donor") else khan
    if bad_storage.endswith("missing"):
        target.pop()
    else:
        target.append(_storage(4, -1.0, 2))
    with pytest.raises(ValueError, match="(Missing|Duplicate) leader population storage"):
        leaders._leader_population_storages(donor, khan)


def test_complete_catalog_and_requested_native_leaders():
    rows = leaders.load_leader_catalog(MODE)
    catalog = {row["civilization"]: row for row in rows}
    assert set(catalog) == set(range(1, 63))
    assert (catalog[1]["leader_name"], catalog[1]["source_unit_id"]) == ("Robin Hood", 200)
    assert (catalog[35]["leader_name"], catalog[35]["source_unit_id"]) == ("Lithuanian Grand Duke", 2701)
    assert catalog[12]["source_unit_id"] == 731
    assert catalog[60]["source_unit_id"] == 2701
    assert catalog[61]["source_unit_id"] == 2700
    assert not {203, 844} & {row["source_unit_id"] for row in rows}  # Both are ships.
    assert all(row["note"] for row in rows if row["fallback"])
    assert {row["role"] for row in rows} == {"ranged", "ranged_cavalry"}
    voices = json.loads((MODE / "assets/selection_audio/manifest.json").read_text(encoding="utf-8"))
    assert {row["civilization"]: row["civilization_name"] for row in rows} == {
        row["id"]: row["name"] for row in voices["civilizations"]
    }


@pytest.mark.parametrize("change", ["duplicate", "invalid_role", "missing_note"])
def test_rejects_ambiguous_or_undocumented_catalog(tmp_path, change):
    data = json.loads((MODE / "assets/leaders/catalog.json").read_text(encoding="utf-8"))
    if change == "duplicate":
        data["civilizations"].append(data["civilizations"][0])
    elif change == "invalid_role":
        data["civilizations"][0]["role"] = "ship"
    else:
        data["civilizations"][0]["note"] = ""
    path = tmp_path / "assets/leaders/catalog.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError):
        leaders.load_leader_catalog(tmp_path)


def test_every_catalog_actor_has_a_documented_native_bow_or_firearm():
    rows = leaders.load_leader_catalog(MODE)
    assert len({row["source_unit_id"] for row in rows}) >= 30
    assert {row["weapon"] for row in rows} == {"bow", "crossbow", "firearm"}
    # These native heroes use melee, thrown axes/javelins/scimitars, or a sling.
    # They cannot meet the all-bow/firearm request by just changing range stats.
    excluded = {173, 1281, 165, 424, 426, 1036, 1075, 1296, 1298, 2721}
    assert not excluded & {row["source_unit_id"] for row in rows}
    for row in rows:
        assert row["source_projectile_unit_id"] >= 0
        assert row["source_attack_graphic"] >= 0
        assert row["source_projectile_unit_id"] not in {365, 366, 515, 736, 187, 1055, 2719, 2623}
    catalog = {row["civilization"]: row for row in rows}
    assert catalog[27]["source_unit_id"] == 1034  # Musa has a bow; Tariq throws javelins.
    assert catalog[50]["source_unit_id"] == 2042  # Native Wu mounted bow hero.
    assert catalog[59]["source_unit_id"] == 2642  # Native Arariboia bow variant.
    assert catalog[35]["fallback"] and "Vytautas" in catalog[35]["note"]


def _profile():
    return {"hit_points": 300, "attack": 25, "reload_seconds": 2.0, "release_seconds": 0.5, "melee_armour": 2,
            "pierce_armour": 2, "range": 5.0, "speed": 1.4, "accuracy_percent": 100}


def _donor():
    return SimpleNamespace(
        class_=0, hit_points=45, speed=0.8, line_of_sight=9.0,
        collision_size_x=0.45, collision_size_y=0.45, terrain_restriction=20,
        standing_graphic=(12, -1), dying_graphic=13,
        dead_fish=SimpleNamespace(walking_graphic=14, running_graphic=15),
        creatable=SimpleNamespace(displayed_pierce_armour=0),
        type_50=SimpleNamespace(projectile_unit_id=511, attack_graphic=16, max_range=6.0,
                                break_off_combat=1, garrison_firepower=1.1, interrupt_frame=19,
                                attacks=[SimpleNamespace(class_=3, amount=8)],
                                armours=[SimpleNamespace(class_=1, amount=4)], base_armor=0),
        selection_sound=11, wwise_selection_sound_id=111,
        bird=SimpleNamespace(tasks=[SimpleNamespace(action_type=7)], move_sound=22,
                             attack_sound=33, wwise_move_sound_id=222, wwise_attack_sound_id=333),
    )


def test_equal_profiles_and_native_visuals_survive_common_counter_normalization():
    settings = tomllib.loads((MODE / "mode.toml").read_text(encoding="utf-8"))["civilization_leaders"]
    assert leaders._profiles(settings) == {role: _profile() for role in leaders.ROLES}
    donor = _donor()
    original_visuals = leaders._native_visuals(donor)
    clone = deepcopy(donor)
    khan = SimpleNamespace(
        class_=36, collision_size_x=0.25, collision_size_y=0.25, terrain_restriction=28,
        type_50=SimpleNamespace(base_armor=10000, garrison_firepower=1.0, interrupt_frame=-1, armours=[
            SimpleNamespace(class_=3, amount=0), SimpleNamespace(class_=4, amount=0),
            SimpleNamespace(class_=19, amount=0)]),
    )
    leaders._copy_counter_template(clone, khan)
    leaders._normalise_ranged_stats(clone, _profile())
    assert clone.class_ == 36 and clone.type_50.base_armor == 10000
    assert clone.type_50.break_off_combat == 0 and donor.type_50.break_off_combat == 1
    assert clone.line_of_sight == 7 and clone.bird.search_radius == 6
    assert clone.collision_size_x == clone.collision_size_y == 0.25
    assert clone.terrain_restriction == 28 and clone.type_50.interrupt_frame == -1
    assert clone.type_50.garrison_firepower == 1.0
    assert {a.class_: a.amount for a in clone.type_50.armours} == {3: 2, 4: 2, 19: 0}
    assert {a.class_: a.amount for a in khan.type_50.armours} == {3: 0, 4: 0, 19: 0}
    assert [(a.class_, a.amount) for a in clone.type_50.attacks] == [(3, 25)]
    assert clone.hit_points == 300 and math.isclose(clone.speed, 1.4)
    assert clone.type_50.max_range == clone.type_50.displayed_range == 5
    assert clone.type_50.min_range == 0 and clone.line_of_sight >= 7
    assert clone.type_50.accuracy_percent == 100 and clone.type_50.accuracy_dispersion == 0
    assert clone.type_50.reload_time == clone.type_50.displayed_reload_time == 2
    assert leaders._native_visuals(clone) == original_visuals
    assert donor.class_ == 0 and donor.hit_points == 45 and donor.type_50.attacks[0].amount == 8


@pytest.mark.parametrize(("frames", "duration"), [(30, 0.023333), (45, 0.026), (60, 0.021667)])
def test_leader_release_uses_animation_time_and_nearest_frame(frames, duration):
    graphic = SimpleNamespace(frame_count=frames, frame_duration=duration)
    frame = leaders._release_frame(graphic, 0.5)
    assert 0 < frame < frames
    assert abs(frame * duration - 0.5) <= duration / 2


@pytest.mark.parametrize("duration", [0, -1, float("nan"), 0.001, 2])
def test_release_rejects_unusable_graphic_timing(duration):
    with pytest.raises(ValueError):
        leaders._release_frame(SimpleNamespace(frame_count=30, frame_duration=duration), 0.5)


def test_leader_command_mute_keeps_selection_and_native_attack_tasks():
    clone = _donor()
    tasks = clone.bird.tasks
    leaders.mute_command_sounds(clone)
    assert leaders.command_sounds(clone) == leaders.MUTED_COMMAND_SOUNDS
    assert (clone.selection_sound, clone.wwise_selection_sound_id) == (11, 111)
    assert clone.bird.tasks is tasks


@pytest.mark.parametrize(("field", "value"), [("range", 0), ("range", 21), ("speed", 0),
                                                ("release_seconds", 0), ("release_seconds", 2.0),
                                                ("speed", float("nan")),
                                                ("accuracy_percent", 101),
                                                ("accuracy_percent", 99.5)])
def test_rejects_unbounded_leader_combat_profiles(field, value):
    profile = _profile()
    profile[field] = value
    with pytest.raises(ValueError):
        leaders._profiles({"profiles": {role: deepcopy(profile) for role in leaders.ROLES}})


def test_rejects_unequal_profiles_and_changed_native_actor_snapshots():
    with pytest.raises(ValueError, match="identical"):
        leaders._profiles({"profiles": {"ranged": _profile(),
                                        "ranged_cavalry": {**_profile(), "attack": 26}}})
    row = {"role": "ranged", "weapon": "bow",
           "source_projectile_unit_id": 511, "source_attack_graphic": 16}
    donor = _donor()
    leaders._validate_ranged_donor(donor, row, 1)
    donor.type_50.attack_graphic = 17
    with pytest.raises(ValueError, match="differs"):
        leaders._validate_ranged_donor(donor, row, 1)
    donor.type_50.attack_graphic = 16
    donor.type_50.projectile_unit_id = 515
    with pytest.raises(ValueError):
        leaders._validate_ranged_donor(donor, {**row, "source_projectile_unit_id": 515}, 1)
