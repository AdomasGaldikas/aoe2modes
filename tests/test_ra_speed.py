"""Serialized base parity and executable contracts for the independent Speed mode."""

import json
import os
import re
import shutil
import subprocess

import pytest
from AoE2ScenarioParser.scenarios.aoe2_de_scenario import AoE2DEScenario

from aoe2modes import registry
from aoe2modes.builder import _load_build_module, build_mode
from aoe2modes.lib.audit import audit_scenario
from aoe2modes.lib.verify import snapshot
from army_staging import assert_staged_opening
from ascendants_runtime import xs_source


@pytest.fixture(scope="module")
def cpp_compiler():
    if compiler := shutil.which("g++"):
        return [compiler]
    if zig := shutil.which("zig"):
        return [zig, "c++", "-Wno-nullability-completeness", "-UNDEBUG"]
    pytest.fail("Install g++ or Zig to run the Speed XS execution tests")


@pytest.fixture(scope="module")
def candidates(repo, tmp_path_factory):
    directory = tmp_path_factory.mktemp("ra-speed")
    result = {}
    for mode in ("evolution_alpha", "ra_speed"):
        artifact = build_mode(registry.get(mode, repo), out_dir=directory, xs_check=mode == "ra_speed")
        result[mode] = AoE2DEScenario.from_file(str(artifact.output))
    return result


def test_speed_preserves_ra_map_units_players_and_every_gameplay_trigger(candidates, repo):
    base, speed = (snapshot(candidates[name]) for name in ("evolution_alpha", "ra_speed"))
    for field in ("map_size", "active_players", "terrain", "options"):
        assert base[field] == speed[field], field
    for color, (normal, variant) in enumerate(zip(base["players"], speed["players"], strict=True)):
        expected = dict(normal)
        if 1 <= color <= 8:
            banned = set(normal["disabled_buildings"]) | {1806, 2119, 2172}
            expected["disabled_buildings"] = tuple(sorted(banned))
        assert expected == variant
    from AoE2ScenarioParser.datasets.units import UnitInfo

    assert_staged_opening(candidates["ra_speed"])
    for original, variant in zip(base["units"], speed["units"], strict=True):
        expected_unit = original.copy()
        if original["unit_const"] == UnitInfo.SHEEP.ID and original["player"] > 0:
            expected_unit.update(x=variant["x"], y=variant["y"])
        assert expected_unit == variant
    assert speed["variables"][:-2] == base["variables"]
    assert [name for _id, name in speed["variables"][-2:]] == ["speed_t1seconds", "speed_t2seconds"]
    normal_spec, speed_spec = (registry.get(name, repo) for name in ("evolution_alpha", "ra_speed"))
    normal_name = f"{normal_spec.name} v{normal_spec.version}"
    speed_name = f"{speed_spec.name} v{speed_spec.version}"
    variants = {trigger["name"]: trigger for trigger in speed["triggers"]}
    assert set(variants) - {trigger["name"] for trigger in base["triggers"]} == {
        f"{prefix}Speed Rush HUD Team {team}"
        for team in (1, 2) for prefix in ("", "Show ", "Hide ")
    } | {f"Assemble Scorpion Backup P{color}" for color in range(1, 9)}
    original_claims = {t["name"]: t for t in base["triggers"] if t["name"].startswith("King Island S")}
    for color in range(1, 9):
        prep = variants[f"Assemble Scorpion Backup P{color}"]
        assert prep["attrs"]["enabled"] and prep["attrs"]["looping"]
        (factory, timer), *eligibility = prep["conditions"]
        assert factory == "timer" and timer["timer"] == 1
        original = original_claims[f"King Island S{color} W1"]["conditions"]
        assert eligibility == [(kind, fields) for kind, fields in original if kind == "bring_object_to_area"
                               or (kind == "variable_value" and fields["variable"] != 39 + color)]
        effect, = prep["effects"]
        assert effect == ("script_call", {"string_id": -1, "message": f"cbaPrepareBackupP{color}"})
    for normal in base["triggers"]:
        variant = variants[normal["name"]]
        if normal["name"] == "XS SCRIPT":
            assert normal["attrs"] == variant["attrs"]
            continue
        expected = json.loads(json.dumps(normal).replace(normal_name, speed_name))
        if match := re.fullmatch(r"Color Owner Detect S([1-8]) W[1-8]", normal["name"]):
            for factory, fields in expected["effects"]:
                if factory == "change_variable" and fields["variable"] == 88 + int(match[1]):
                    assert fields["quantity"] == 3
                    fields["quantity"] = 0
        if match := re.fullmatch(r"King Island S([1-8]) W[1-8]", normal["name"]):
            expected["effects"] = [e for e in expected["effects"] if e[0] not in
                                   {"create_object", "change_object_hp", "change_object_attack"}]
            expected["conditions"] = [c for c in expected["conditions"] if c[0] == "variable_value"]
            expected["conditions"].append(["script_call", {"xs_function": f"cbaHasBackupP{match[1]}"}])
        if match := re.fullmatch(r"(King Island Cleanup|Color Elimination Cleanup) S([1-8]) W[1-8]",
                                 normal["name"]):
            if match[1] == "King Island Cleanup":
                expected["effects"] = [e for e in expected["effects"] if e[0] != "remove_object"]
            release = {"string_id": -1, "message": f"cbaReleaseBackupP{match[2]}"}
            expected["effects"].append(["script_call", release])
        if normal["name"] == "ge kan":
            expected["conditions"].append(["script_call", {"xs_function": "cbaLeaderCanGrow"}])
            for factory, fields in expected["effects"]:
                if factory == "change_object_attack":
                    fields["armour_attack_class"] = 3
                if factory == "change_object_hp":
                    fields["operation"] = 2
        hero = re.fullmatch(r"Hero Boost (K\d+[AB]?) S[1-8] W[1-8]", normal["name"])
        super_khan = re.fullmatch(r"Hero Milestone S[1-8] W[1-8] K2000", normal["name"])
        if hero or super_khan:
            stages = {"K2000": (15, 180, 5), "K2501": (25, 210, 4), "K3001": (50, 250, 4),
                      "K3500": (50, 250, 3), "K5000A": (50, 250, 4), "K5000B": (50, 250, 6)}
            attack, hp, interval = stages[hero[1] if hero else "K2000"]
            for factory, fields in expected["effects"]:
                if factory == "change_object_attack":
                    fields.update(armour_attack_class=3, armour_attack_quantity=attack)
                if factory == "change_object_hp":
                    fields["quantity"] = hp
                if factory == "change_object_range":
                    fields["quantity"] = 8
            for factory, fields in expected["conditions"]:
                if factory == "timer":
                    fields["timer"] = interval
        assert expected == json.loads(json.dumps(variant)), normal["name"]
    assert "cbaSpeedTick" not in xs_source(candidates["evolution_alpha"])
    source = xs_source(candidates["ra_speed"])
    assert source.count("void main() {") == 1
    assert source.index("void cbaSpeedInitialize()") < source.index("void main() {")
    assert "void main() {\n    cbaSpeedInitialize();" in source
    assert "rule cbaSpeedRush" in source
    assert "SPEED RUSH" in candidates["ra_speed"].message_manager.instructions


def test_speed_only_shows_active_countdowns_and_includes_worker_roles(candidates):
    from AoE2ScenarioParser.datasets.effects import EffectId
    from AoE2ScenarioParser.datasets.trigger_lists import Comparison
    from AoE2ScenarioParser.datasets.units import UnitInfo

    speed = candidates["ra_speed"]
    triggers = {t.name: t for t in speed.trigger_manager.triggers}
    for team in (1, 2):
        row = triggers[f"Speed Rush HUD Team {team}"]
        show = triggers[f"Show Speed Rush HUD Team {team}"]
        hide = triggers[f"Hide Speed Rush HUD Team {team}"]
        assert not row.enabled and show.enabled and not hide.enabled
        for gate, next_gate, active in ((show, hide, True), (hide, show, False)):
            condition, = gate.conditions
            assert (condition.variable, condition.quantity) == (152 + team, int(active))
            assert condition.comparison == (Comparison.LARGER_OR_EQUAL if active else Comparison.EQUAL)
            effect, rearm = gate.effects
            assert effect.trigger_id == row.trigger_id
            expected_effect = EffectId.ACTIVATE_TRIGGER if active else EffectId.DEACTIVATE_TRIGGER
            assert effect.effect_type == expected_effect
            assert (rearm.effect_type, rearm.trigger_id) == (EffectId.ACTIVATE_TRIGGER, next_gate.trigger_id)
    source = xs_source(speed)
    boosts = source.split("void cbaSpeedSetOwner(", 1)[1].split("void cbaSpeedTick()", 1)[0]
    for unit in UnitInfo.vils():
        assert f"cMulAttribute, {unit.ID}, cMovementSpeed, movement, owner" in boosts
    assert f"cMulAttribute, {UnitInfo.TREBUCHET_PACKED.ID}, cMovementSpeed, movement, owner" in boosts
    assert f"cMulAttribute, {UnitInfo.TREBUCHET.ID}, cAttackReloadTime" not in boosts
    castle_wave = source.split("void cbaCreateWave(", 1)[1].split("void cbaSpawnColor(", 1)[0]
    assert castle_wave.count("cbaArmyHasRoom(worldPlayer, unitId)") == 32


def test_speed_passes_strict_serialized_audit(candidates):
    report = audit_scenario(candidates["ra_speed"])
    assert report.errors == report.warnings == [], report


def test_speed_emitted_state_machine_handles_losses_refresh_expiry_and_independent_owners(
    candidates, repo, tmp_path, cpp_compiler,
):
    source = xs_source(candidates["ra_speed"])
    runtime = "// RA Speed Rush:" + source.split("// RA Speed Rush:", 1)[1].split("void cbaCreateWave(", 1)[0]
    runtime = re.sub(r"for \((\w+) = (\d+); <= (\d+)\)",
                     lambda m: f"for (int {m[1]} = {m[2]}; {m[1]} <= {m[3]}; ++{m[1]})", runtime)
    harness = (repo.root / "tests/ra_speed_runtime.cpp").read_text()
    output = tmp_path / "speed-runtime.cpp"
    output.write_text(harness.replace("// GENERATED_RUNTIME", runtime))
    binary = tmp_path / ("speed-runtime.exe" if os.name == "nt" else "speed-runtime")
    compiled = subprocess.run(
        [*cpp_compiler, "-std=c++17", "-O2", "-Wall", "-Werror", str(output), "-o", str(binary)],
        capture_output=True, text=True, timeout=60,
    )
    assert compiled.returncode == 0, compiled.stderr
    result = subprocess.run([str(binary)], capture_output=True, text=True, timeout=15)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "Speed runtime contracts passed" in result.stdout


@pytest.mark.parametrize("field, value", [
    ("delay_seconds", -1), ("duration_seconds", 0), ("delay_seconds", 0.5),
    ("movement_multiplier", 0), ("fire_rate_multiplier", 5),
    ("movement_multiplier", float("nan")), ("fire_rate_multiplier", True),
])
def test_speed_rejects_invalid_settings(field, value, repo, tmp_path):
    module = _load_build_module(registry.get("ra_speed", repo))
    rush = __import__(module.__package__ + ".rush", fromlist=["load_settings"])
    values = dict(delay_seconds=900, duration_seconds=300, movement_multiplier=2.0, fire_rate_multiplier=1.8)
    values[field] = value
    def toml(value):
        if isinstance(value, bool):
            return str(value).lower()
        return str(value)
    (tmp_path / "mode.toml").write_text("[speed_rush]\n" + "\n".join(
        f"{key} = {toml(value)}" for key, value in values.items()))
    with pytest.raises(ValueError):
        rush.load_settings(tmp_path)


@pytest.mark.parametrize("mode", ["evolution_alpha", "ra_speed"])
def test_same_type_selection_initializes_every_runtime_owner_and_future_type(
    candidates, mode, tmp_path, cpp_compiler,
):
    source = xs_source(candidates[mode])
    marker = "int objectCount = xsGetPlayerNumberOfObjects(worldPlayer);"
    assert source.count(marker) == 1
    initialization = marker + source.split(marker, 1)[1].split("cbaRefreshCombatValues(worldPlayer);", 1)[0]
    assert "xsEffectAmount(cSetAttribute, objectId, 140, 255, worldPlayer);" in initialization
    initialization = re.sub(r"for \((\w+) = (\d+); < (\w+)\)",
                            lambda m: f"for (int {m[1]} = {m[2]}; {m[1]} < {m[3]}; ++{m[1]})",
                            initialization)
    # Execute the serialized initialization with independently numbered owners and
    # differing table lengths. High IDs stand for future/DLC/upgraded definitions.
    harness = r'''
#include <cassert>
#include <map>
#include <tuple>
constexpr int cSetAttribute = 0;
constexpr int cFoodCost = 103, cWoodCost = 104, cGoldCost = 105, cStoneCost = 106;
std::map<std::tuple<int,int,int>, float> writes;
int xsGetPlayerNumberOfObjects(int owner) { return 2400 + owner * 3; }
void xsEffectAmount(int operation, int type, int attribute, float value, int owner) {
    assert(operation == cSetAttribute && owner >= 1 && owner <= 8);
    assert(attribute == 140 || (attribute >= 103 && attribute <= 106));
    assert(type >= 0 && type < xsGetPlayerNumberOfObjects(owner));
    assert(writes.emplace(std::make_tuple(owner, type, attribute), value).second);
}
void initialize(int worldPlayer) {
// INITIALIZATION
}
int main() {
    for (int owner : {7, 2, 5, 8, 3, 1, 4, 6}) initialize(owner);
    for (int owner = 1; owner <= 8; ++owner) {
        for (int type = 0; type < xsGetPlayerNumberOfObjects(owner); ++type) {
            assert(writes.at({owner, type, 140}) == 255);
            for (int cost = 103; cost <= 106; ++cost) assert(writes.at({owner, type, cost}) == 0);
        }
    }
}
'''
    cpp = tmp_path / "selection.cpp"
    cpp.write_text(harness.replace("// INITIALIZATION", initialization))
    binary = tmp_path / ("selection.exe" if os.name == "nt" else "selection")
    result = subprocess.run([*cpp_compiler, "-std=c++17", "-Wall", "-Werror", str(cpp), "-o", str(binary)],
                            capture_output=True, text=True, timeout=60)
    assert result.returncode == 0, result.stderr
    subprocess.run([str(binary)], check=True, timeout=15)


@pytest.mark.parametrize("mode", ["evolution_alpha", "ra_speed"])
def test_current_hero_roster_removes_archer_and_subotai_and_unlocks_harald_at_800(candidates, mode):
    from AoE2ScenarioParser.datasets.conditions import ConditionId
    from AoE2ScenarioParser.datasets.heroes import HeroInfo
    from AoE2ScenarioParser.datasets.trigger_lists import Attribute

    from ascendants_runtime import birth_descriptors, logical_effects

    scenario = candidates[mode]
    retired = {HeroInfo.ARCHER_OF_THE_EYES.ID, HeroInfo.SUBOTAI.ID}
    assert not any(u.unit_const in retired for row in scenario.unit_manager.units for u in row)
    births = birth_descriptors(scenario)
    assert not any(unit in retired for _family, _color, unit, _x, _y, _sound in births.values())
    for trigger in scenario.trigger_manager.triggers:
        assert not re.fullmatch(r"Hero Milestone S[1-8] W[1-8] K(?:100|700)", trigger.name)
        assert not any(e.object_list_unit_id in retired for e in logical_effects(scenario, trigger))
        match = re.fullmatch(r"Hero Milestone S([1-8]) W([1-8]) K800", trigger.name)
        if match:
            effects = list(logical_effects(scenario, trigger))
            assert sum(e.object_list_unit_id == HeroInfo.HARALD_HARDRADA.ID for e in effects) == 1
            timer, = [c.timer for c in trigger.conditions if c.condition_type == ConditionId.TIMER]
            assert timer == 5
            bands = {(c.quantity, bool(c.inverted)) for c in trigger.conditions
                     if c.condition_type == ConditionId.ACCUMULATE_ATTRIBUTE
                     and c.attribute == Attribute.UNITS_KILLED}
            assert bands == {(800, False), (1000, True)}
    assert sum(bool(re.fullmatch(r"Hero Milestone S[1-8] W[1-8] K800", t.name))
               for t in scenario.trigger_manager.triggers) == 64
    instructions = scenario.message_manager.instructions
    assert "800 Harald Hardrada" in instructions
    assert "Archer of the Eyes" not in instructions and "Subotai" not in instructions

def test_speed_embeds_every_reviewed_castle_army_and_leaves_normal_ra_independent(candidates, repo):
    import tomllib

    base = _load_build_module(registry.get("evolution_alpha", repo)).CIV_SPAWN_RULES
    normal = xs_source(candidates["evolution_alpha"])
    speed = xs_source(candidates["ra_speed"])
    config = tomllib.loads((repo.root / "modes/ra_speed/mode.toml").read_text())
    rows = config["civilization_balance"]["adjustments"]
    assert {row["civilization"] for row in rows} == set(base)
    for row in rows:
        civ = row["civilization"]
        unit, normal_cap, normal_seconds = base[civ]
        for source, cap, interval in ((speed, row["army_cap"], row["spawn_seconds"]),
                                      (normal, normal_cap, normal_seconds)):
            assert source.count(f"xsArraySetInt(gCbaUnitByCiv, {civ}, {unit});") == 1
            assert source.count(f"xsArraySetInt(gCbaCapByCiv, {civ}, {cap});") == 1
            assert source.count(f"xsArraySetInt(gCbaIntervalByCiv, {civ}, {interval});") == 1
        hp = row.get("hit_points_bonus", 0)
        if hp:
            assert f"if (xsGetPlayerCivilization(worldPlayer) == {civ})" in speed
            assert speed.count(f"xsEffectAmount(cAddAttribute, {unit}, 0, {hp}, worldPlayer);") == 1
    for switched in (2102, 557):
        assert speed.count(f"xsEffectAmount(cAddAttribute, {switched}, 0, 4, worldPlayer);") == 1
