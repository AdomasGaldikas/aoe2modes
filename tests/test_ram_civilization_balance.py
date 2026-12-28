"""All-civilization decisions and owner-aware native stat edits remain explicit."""

import ast
import tomllib
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from aoe2modes import registry
from aoe2modes.lib import civilization_balance as b

BASE = {9: (556, 68, 12), 14: (771, 60, 10), 35: (1236, 60, 10)}


def context(tmp_path, rows, enabled=True):
    text = "[civilization_balance]\nenabled = " + str(enabled).lower() + "\n"
    for row in rows:
        text += "\n[[civilization_balance.adjustments]]\n"
        for k, v in row.items():
            text += f'{k} = "{v}"\n' if isinstance(v, str) else f"{k} = {v}\n"
    (tmp_path / "mode.toml").write_text(text)
    return SimpleNamespace(mode_dir=tmp_path)


def rows():
    return [
        {"civilization": 9, "army_cap": 56, "spawn_seconds": 14, "reason": "Reported excessive camel mass."},
        {
            "civilization": 14,
            "army_cap": 48,
            "spawn_seconds": 12,
            "reason": "Reported excessive gunpowder mass.",
        },
        {
            "civilization": 35,
            "army_cap": 72,
            "spawn_seconds": 9,
            "hit_points_bonus": 18,
            "reason": "Reported insufficient mounted frontline.",
        },
    ]


def test_opening_armour_from_both_scenarios_applies_once_without_mutating_input():
    bonus = "xsEffectAmount(cAddAttribute, 1125, 8, 1025, worldPlayer);"
    base = {29: {"unit_id": 1125, "armour": {4: 3, 3: 3}}, 4: {"unit_id": 554, "armour": {4: 9}}}
    changed = b.opening_defenders(base, bonus, bonus)
    assert changed[29]["armour"] == {4: 4, 3: 3}
    assert changed[4] == base[4]
    assert base[29]["armour"][4] == 3
    assert b.opening_defenders(base, "", "") == base
    assert b.opening_defenders({1125: {"armour": {4: 3}}}, bonus)[1125]["armour"][4] == 4
    with pytest.raises(ValueError, match="Separate"):
        b.opening_defenders(base, bonus, "")
    with pytest.raises(ValueError, match="changed"):
        b.opening_defenders(base, bonus + bonus)
    with pytest.raises(ValueError, match="no corresponding"):
        b.opening_defenders({}, bonus)


def test_live_report_changes_preserve_native_ids_and_keep_other_stats_out_of_xs(tmp_path):
    ctx = context(tmp_path, rows())
    assert b.balanced_spawn_rules(ctx, BASE) == {9: (556, 56, 14), 14: (771, 48, 12), 35: (1236, 72, 9)}
    source = b.render_civilization_balance(ctx, BASE)
    assert "xsGetPlayerCivilization(worldPlayer) == 35" in source
    assert "cAddAttribute, 1236, 0, 18, worldPlayer" in source
    assert source.count("xsEffectAmount") == 1
    assert BASE[35] == (1236, 60, 10)


def test_enabled_review_requires_every_civilization_and_detects_new_civ(tmp_path):
    ctx = context(tmp_path, rows()[:-1])
    with pytest.raises(ValueError, match="every civilization"):
        b.balanced_spawn_rules(ctx, BASE)
    ctx = context(tmp_path, rows())
    with pytest.raises(ValueError, match="missing="):
        b.balanced_spawn_rules(ctx, {**BASE, 63: (2800, 80, 8)})


def test_disabled_balance_is_a_complete_noop(tmp_path):
    ctx = context(tmp_path, [], enabled=False)
    assert b.balanced_spawn_rules(ctx, BASE) == BASE
    assert b.render_civilization_balance(ctx, BASE) == ""


@pytest.mark.parametrize(("mode", "expected"), [("ram", "0.14.0"), ("ra_speed", "0.3.0")])
def test_private_trial_changes_only_owner_specific_defence(mode, expected):
    spec = registry.get(mode)
    previous = b.control_spec(spec)
    assert previous.version == expected and previous.output_name != spec.output_name
    ctx = SimpleNamespace(mode_dir=spec.directory, spec=spec)
    test = SimpleNamespace(mode_dir=previous.directory, spec=previous)
    root = spec.directory.parent
    tree = ast.parse((root / "ram/build.py").read_text(encoding="utf-8"))
    units = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == "CIV_SPAWN_RULES" for t in n.targets))
    assert b.balanced_spawn_rules(ctx, units) == b.balanced_spawn_rules(test, units)
    control = b.render_civilization_balance(test, units)
    modified = b.render_civilization_balance(ctx, units)
    teuton = "xsEffectAmount(cAddAttribute, 554, 0, 8, worldPlayer);"
    malay = "xsEffectAmount(cAddAttribute, 1125, 0, 8, worldPlayer);"
    extra = "xsEffectAmount(cAddAttribute, 1125, 8, 1025, worldPlayer);"
    assert modified.count(extra) == 1 and extra not in control
    assert modified == control.replace(teuton, teuton.replace("0, 8,", "0, 4,")).replace(
        malay, malay + "\n            " + extra,
    )
    assert "xsGetPlayerCivilization(worldPlayer) == 29) {\n            " + malay in modified
    ctx.spec = replace(spec, version=expected)
    assert b.render_civilization_balance(ctx, units) == modified
    with pytest.raises(ValueError, match="control version"):
        b.control_spec(ctx.spec)
    rows = tomllib.loads((spec.directory / "mode.toml").read_text(encoding="utf-8"))
    rows = rows["civilization_balance"]["adjustments"]
    old = b.frontline_controls(spec.directory, rows, units)
    assert {r["civilization"] for r, after in zip(old, rows, strict=True) if r != after} == {4, 29}
    assert next(r for r in rows if r["civilization"] == 4)["hit_points_bonus"] == 4
    assert next(r for r in rows if r["civilization"] == 29)["melee_armour_bonus"] == 1


def test_frontline_trial_rejects_tampered_settings_and_unrelated_modes():
    with pytest.raises(ValueError, match="only RAM and Speed"):
        b.control_spec(registry.get("evolution_alpha"))
    settings = Path(__file__).resolve().parents[1] / "modes/cba-frontline-trial.toml"
    changes = tomllib.loads(settings.read_text(encoding="utf-8"))["adjustments"]
    rows = [dict(civilization=4, hit_points_bonus=4), dict(civilization=29, hit_points_bonus=8,
                                                            melee_armour_bonus=1)]
    baseline = {4: (554, 68, 9), 29: (1125, 76, 6)}
    for tweak in ({"unit": 534}, {"control_hp": 0}, {"melee_armour_bonus": 2}, {"hit_points_bonus": -1}):
        with pytest.raises(ValueError):
            b.control_rows(rows, baseline, [changes[0], {**changes[1], **tweak}])
    with pytest.raises(ValueError):
        b.control_rows(rows, baseline, changes[:1])
    with pytest.raises(ValueError):
        b.control_rows(rows, baseline, changes + changes[:1])


@pytest.mark.parametrize(
    "mutation",
    [
        {"civilization": 99},
        {"army_cap": 1000},
        {"spawn_seconds": 0},
        {"hit_points_bonus": 21},
        {"hit_points_bonus": -1},
        {"army_cap": True},
        {"reason": " "},
        {"attack_bonus": 20},
    ],
)
def test_out_of_scope_or_unbounded_edits_are_rejected(tmp_path, mutation):
    data = rows()
    data[-1].update(mutation)
    with pytest.raises(ValueError):
        b.balanced_spawn_rules(context(tmp_path, data), BASE)


def test_release_reports_are_applied_without_changing_native_unit_identity():
    root = Path(__file__).resolve().parents[1]
    tree = ast.parse((root / "modes/ram/build.py").read_text())
    baseline = next(
        ast.literal_eval(n.value)
        for n in tree.body
        if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "CIV_SPAWN_RULES" for t in n.targets)
    )
    ctx = SimpleNamespace(mode_dir=root / "modes/ram")
    rules = b.balanced_spawn_rules(ctx, baseline)
    assert set(rules) == set(baseline)
    assert rules[9] == (556, 56, 14)
    assert rules[14] == (771, 60, 11)
    speed = SimpleNamespace(mode_dir=root / "modes/ra_speed")
    assert b.balanced_spawn_rules(speed, baseline)[14] == (771, 60, 11)
    assert rules[3] == (761, 72, 10)
    assert b.balanced_spawn_rules(speed, baseline)[3] == (761, 72, 10)
    assert rules[35] == (1236, 68, 10)
    assert rules[42] == (1743, 36, 12)
    assert rules[43] == (1792, 52, 10)
    assert rules[61] == (2709, 60, 10)
    assert all(rules[civ][0] == baseline[civ][0] for civ in baseline)
    source = b.render_civilization_balance(ctx, baseline)
    assert "cAddAttribute, 1236, 0, 8, worldPlayer" in source
    import tomllib

    rows = tomllib.loads((ctx.mode_dir / "mode.toml").read_text())["civilization_balance"]["adjustments"]
    assert source.count("xsEffectAmount") == sum(row.get("hit_points_bonus", 0) > 0 for row in rows) + 3
    assert source.count("cAddAttribute, 1125, 8, 1025, worldPlayer") == 1
    assert "cAddAttribute, 2102, 0, 4, worldPlayer" in source  # Immortal melee
    assert "cAddAttribute, 557, 0, 4, worldPlayer" in source  # Elite Janissary



def test_whole_roster_report_matches_shipped_targets_and_preserves_pace():
    import json
    import tomllib

    mode = Path(__file__).resolve().parents[1] / "modes/ram"
    rows = tomllib.loads((mode / "mode.toml").read_text())["civilization_balance"]["adjustments"]
    review = json.loads((mode / "assets/balance/review.json").read_text())
    inputs = json.loads((mode / "assets/balance/screen-inputs.json").read_text())
    targets = {row["civilization"]: row for row in rows}
    assert set(targets) == set(range(1, 63))
    before_rate = after_rate = 0
    for row in review["rules"]:
        target = targets[row["civilization"]]
        for field in ("army_cap", "spawn_seconds", "reason"):
            assert target[field] == row[field]
        assert target.get("hit_points_bonus", 0) == row["hit_points_bonus"]
        assert target.get("melee_armour_bonus", 0) == row.get("melee_armour_bonus", 0)
        assert row["role"] and row["native_mechanics_note"]
        native = inputs["units"][str(row["civilization"])]
        assert row["unit_id"] == native["unit_id"]
        # Small flat additions support survival without turning glass units into tanks.
        assert 0 <= row["hit_points_bonus"] <= 0.20 * native["hp"]
        before_rate += 4 / row["previous"]["spawn_seconds"]
        after_rate += 4 / row["spawn_seconds"]
    assert 0.95 <= after_rate / before_rate <= 1.05
    assert inputs["units"]["44"]["ignore_armour"] is True
    assert inputs["units"]["35"]["ignore_armour"] is True
    assert inputs["units"]["29"]["population_per_body"] == 0.5

def test_feudal_screen_applies_scenario_grants_to_starting_armies():
    import json

    root = Path(__file__).resolve().parents[1]
    units = json.loads((root / "modes/ram/assets/balance/screen-inputs.json").read_text())["units"]
    assert 215 in units["4"]["applied_technology_ids"]
    assert units["4"]["speed"] == pytest.approx(0.88)
    assert 47 in units["18"]["applied_technology_ids"]
    assert units["18"]["attack"]["3"] == 11
    assert all(set(u["opening_techs"]) >= {67, 74, 81, 199, 211} for u in units.values())
    assert {cid for cid, u in units.items() if 200 in u["opening_techs"]} == {"11", "25", "29"}
    malay = units["29"]
    assert (malay["attack"]["4"], malay["armour"]["4"], malay["armour"]["3"]) == (10, 3, 3)
    assert {47, 437}.issubset(units["6"]["applied_technology_ids"])
