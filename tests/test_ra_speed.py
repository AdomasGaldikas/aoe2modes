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


def test_speed_friendly_passages_builders_and_backup(candidates):
    from cba_safety_checks import check_safety

    check_safety(candidates["ra_speed"])


def test_speed_staged_mixed_forces(candidates):
    from cba_muster_runtime import check_muster

    check_muster(candidates["ra_speed"])


def test_speed_private_wave_report(candidates, tmp_path):
    from cba_report import check_report

    check_report(candidates["ra_speed"], tmp_path)


def test_speed_computers(candidates, tmp_path):
    from cba_tactician import check_tactician

    check_tactician(candidates["ra_speed"], tmp_path, ram=False)


def _resolve_targets(rows):
    # Progression retires obsolete triggers. Compare links by identity across
    # the ID remap and fail on a dangling or out-of-range reference.
    assert len({row["name"] for row in rows}) == len(rows)
    for row in rows:
        for kind, fields in (*row["conditions"], *row["effects"]):
            if kind in ("trigger_active", "activate_trigger", "deactivate_trigger"):
                assert 0 <= fields["trigger_id"] < len(rows)
                fields["trigger_id"] = rows[fields["trigger_id"]]["name"]


def test_speed_preserves_ra_map_units_players_and_every_gameplay_trigger(candidates, repo):
    base, speed = (snapshot(candidates[name]) for name in ("evolution_alpha", "ra_speed"))
    from AoE2ScenarioParser.datasets.terrains import TerrainId

    from aoe2modes.lib.cba_safety import BUILDER_MESSAGE, HAZARD_HELP, KING_HELP, ROUTE_HELP
    from cba_safety_checks import cell

    snow = {cell(c, x, y) for c in range(1, 9) for x in (0, 1) for y in range(38, 41)}
    for x in range(144):
        for y in range(144):
            normal_tile = candidates["evolution_alpha"].map_manager.get_tile(x=x, y=y)
            speed_tile = candidates["ra_speed"].map_manager.get_tile(x=x, y=y)
            assert normal_tile.elevation == speed_tile.elevation
            terrain, layer = normal_tile.terrain_id, normal_tile.layer
            if (x, y) in snow:
                terrain, layer = TerrainId.SNOW, -1
            assert (terrain, layer) == (speed_tile.terrain_id, speed_tile.layer)
    for field in ("map_size", "active_players", "terrain_tiles", "options"):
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
    _resolve_targets(base["triggers"])
    _resolve_targets(speed["triggers"])
    targets = {t["name"] for t in base["triggers"]
               if any(k == "research_technology" and f["technology"] in {67, 68, 102, 103}
                      for k, f in t["effects"])}
    sources = {t["name"] for t in base["triggers"]
               if any(k == "activate_trigger" and f["trigger_id"] in targets for k, f in t["effects"])}
    assert len(targets) == 171 and len(sources) == 472
    variants = {trigger["name"]: trigger for trigger in speed["triggers"]}
    retired = {t["name"] for t in base["triggers"] if t["name"].startswith("No trebs in p")}
    assert len(retired) == 64
    assert {t["name"] for t in base["triggers"]} - variants.keys() == targets | sources | retired
    assert set(variants) - {trigger["name"] for trigger in base["triggers"]} == {
        f"{prefix}Speed Rush HUD Team {team}"
        for team in (1, 2) for prefix in ("", "Show ", "Hide ")
    } | {
        f"{stage} Scorpion Backup P{color}" for color in range(1, 9) for stage in ("Assemble", "Confirm")
    } | {
        f"Army report select S{color} W{owner}" for color in range(1, 9) for owner in range(1, 9)
    } | {
        f"CBA {label} W{owner}" for owner in range(1, 9)
        for label in ("Opening", "Extra4", "Extra6", "Extra18", "Extra46", "Extra47", "Extra51",
                      "Second", "Castle", "Imperial")
    }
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
        if normal["name"] in targets | sources | retired:
            continue
        variant = variants[normal["name"]]
        if normal["name"] == "XS SCRIPT":
            assert normal["attrs"] == variant["attrs"]
            continue
        expected = json.loads(json.dumps(normal).replace(normal_name, speed_name))
        if match := re.fullmatch(r"Allied Route Guard P([1-8]) W[1-8]", normal["name"]):
            expected["conditions"].append(["script_call", {"xs_function": f"cbaRearOwnerP{match[1]}"}])
            # Every tile, owner, order, state and unit filter is checked in cba_safety_checks.
            expected["effects"] = json.loads(json.dumps(variant["effects"]))
        if normal["name"] == "Allied Route Gate Labels":
            expected["effects"][0][1]["message"] = ROUTE_HELP
        if normal["name"] == "Enemy Route Hazard Labels":
            expected["effects"][0][1]["message"] = HAZARD_HELP
        if normal["name"].startswith("Builder Move S"):
            expected["effects"][0][1]["message"] = BUILDER_MESSAGE
        if normal["name"].startswith("Occupied Slot S"):
            for factory, fields in expected["effects"]:
                if factory == "change_object_name" and fields["message"] == "Skorpion King":
                    fields["message"] = "Backup King"
                if factory == "change_object_description" and "Scorpions" in fields["message"]:
                    fields["message"] = KING_HELP + " The white King only reports your progress."
        if normal["name"] == "Research Walls":
            for factory, fields in expected["effects"]:
                assert factory == "research_technology"
                fields["force_research_technology"] = 1
        if match := re.fullmatch(r"Center Kills S[1-8] W([1-8])", normal["name"]):
            chat, tribute = expected["effects"]
            assert tribute == ["tribute", {"quantity": 10, "tribute_list": 20, "source_player": 0,
                                           "target_player": int(match[1])}]
            chat[1]["message"] = "Center +10 kills | 3 min cooldown"
            expected["effects"][-1] = ["modify_resource", {"quantity": 10, "tribute_list": 20,
                                                          "source_player": int(match[1]), "operation": 2}]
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
            assert "cbaLeaderCanGrow" not in xs_source(candidates["ra_speed"])
            assert "every 8 game seconds while alive" in candidates["ra_speed"].message_manager.instructions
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


def test_speed_boosts_the_whole_castle_army_including_both_konnik_lives(candidates, repo):
    from AoE2ScenarioParser.datasets.units import UnitInfo

    speed = candidates["ra_speed"]
    base = _load_build_module(registry.get("evolution_alpha", repo))
    castle_ids = {unit for unit, _, _ in base.CIV_SPAWN_RULES.values()}
    assert len(castle_ids) == 62
    source = xs_source(speed).split("void cbaSpeedSetOwner(", 1)[1].split("void cbaSpeedTick()", 1)[0]
    movement = list(map(int, re.findall(r"cMulAttribute, (\d+), cMovementSpeed,", source)))
    reloads = list(map(int, re.findall(r"cMulAttribute, (\d+), cAttackReloadTime,", source)))
    delays = [(int(unit), int(slot)) for unit, slot in re.findall(
        r"cbaSpeedFrameDelay\(owner, (\d+), (\d+), enabled, reload\)", source,
    )]
    assert reloads == sorted(set(reloads))
    assert movement == [*reloads, UnitInfo.TREBUCHET_PACKED.ID]
    assert delays == [(unit, slot) for slot, unit in enumerate(reloads)]
    # Mounted and dismounted, both weapons for Ratha and Immortal, upgraded Janissary.
    assert castle_ids | {1225, 1227, 1252, 1253, 1740, 1761, 2102, 2175, 557} <= set(reloads)
    assert not {4, 38, 74, 93, 1254, 1255, 1258, 1663, 1697, 1699}.intersection(movement)
    assert "including dismounted Konniks" in speed.message_manager.instructions
    for player in speed.player_manager.players[1:9]:
        assert {1225, 1227, 1254, 1255} <= set(player.disabled_units)
        assert not {1252, 1253}.intersection(player.disabled_units)


def test_speed_passes_strict_serialized_audit(candidates):
    report = audit_scenario(candidates["ra_speed"])
    assert report.errors == report.warnings == [], report


def test_speed_emitted_state_machine_handles_losses_refresh_expiry_and_independent_owners(
    candidates, repo, tmp_path, cpp_compiler,
):
    source = xs_source(candidates["ra_speed"])
    runtime = "// RA Speed Rush:" + source.split("// RA Speed Rush:", 1)[1].split("void cbaCreateWave(", 1)[0]
    notices = source.split("// CBA_HERO_NOTICES_BEGIN", 1)[1].split("// CBA_HERO_NOTICES_END", 1)[0]
    functions, rule = notices.split("rule cbaHeroUpdates", 1)
    assert "active" in rule and "minInterval 1" in rule and "cbaHeroNotices();" in rule
    assert "cbaHeroNotices" not in xs_source(candidates["evolution_alpha"])
    runtime += functions
    runtime = runtime.replace("for (cursor = 0; < xsArrayGetSize(gRaSpeedRefs))",
                              "for (int cursor = 0; cursor < xsArrayGetSize(gRaSpeedRefs); ++cursor)")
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
def test_only_speed_groups_male_and_female_villagers_across_jobs_for_every_owner(
    candidates, mode, tmp_path, cpp_compiler,
):
    from AoE2ScenarioParser.datasets.units import UnitInfo

    workers = {unit.ID for unit in UnitInfo.vils()}
    # The stock dataset includes 27 worker forms. Pin the ordinary reward pair
    # and the two jobs common to CBA independently of the renderer's enum query.
    assert len(workers) == 27
    assert {83, 293, 118, 212, 156, 222} <= workers
    grouped = workers if mode == "ra_speed" else set()
    source = xs_source(candidates[mode])
    marker = "int objectCount = xsGetPlayerNumberOfObjects(worldPlayer);"
    assert source.count(marker) == 1
    initialization = marker + source.split(marker, 1)[1].split("cbaRefreshCombatValues(worldPlayer);", 1)[0]
    assert "xsEffectAmount(cSetAttribute, objectId, 140, 255, worldPlayer);" in initialization
    # Rush transitions and reward triggers must leave the owner's selection rules alone.
    writes = r"xsEffectAmount\s*\(\s*\w+\s*,\s*[^,]+,\s*140\s*,"
    assert len(re.findall(writes, source)) == len(re.findall(writes, initialization)) == 1 + len(grouped)
    assert not any(
        effect.object_attributes == 140
        for trigger in candidates[mode].trigger_manager.triggers
        for effect in trigger.effects
    )
    initialization = re.sub(r"for \((\w+) = (\d+); < (\w+)\)",
                            lambda m: f"for (int {m[1]} = {m[2]}; {m[1]} < {m[3]}; ++{m[1]})",
                            initialization)
    # Execute the serialized initialization with independently numbered owners and
    # differing table lengths. High IDs stand for future/DLC/upgraded definitions.
    harness = r'''
#include <cassert>
#include <map>
#include <set>
#include <tuple>
constexpr int cSetAttribute = 0;
constexpr int cFoodCost = 103, cWoodCost = 104, cGoldCost = 105, cStoneCost = 106;
const std::set<int> villagers = {GROUPED_TYPES};
std::map<std::tuple<int,int,int>, float> writes;
int xsGetPlayerNumberOfObjects(int owner) { return owner == 7 ? 1892 : 2400 + owner * 3; }
void xsEffectAmount(int operation, int type, int attribute, float value, int owner) {
    assert(operation == cSetAttribute && owner >= 1 && owner <= 8);
    assert(attribute == 140 || (attribute >= 103 && attribute <= 106));
    assert(type >= 0 && type < xsGetPlayerNumberOfObjects(owner));
    auto result = writes.emplace(std::make_tuple(owner, type, attribute), value);
    if (!result.second) {
        assert(attribute == 140 && villagers.count(type) && result.first->second == 255 && value == 1);
        result.first->second = value;
    }
}
void initialize(int worldPlayer) {
// INITIALIZATION
}
int main() {
    for (int owner : {7, 2, 5, 8, 3, 1, 4, 6}) initialize(owner);
    for (int owner = 1; owner <= 8; ++owner) {
        for (int type = 0; type < xsGetPlayerNumberOfObjects(owner); ++type) {
            assert(writes.at({owner, type, 140}) == (villagers.count(type) ? 1 : 255));
            for (int cost = 103; cost <= 106; ++cost) assert(writes.at({owner, type, cost}) == 0);
        }
    }
}
'''
    cpp = tmp_path / "selection.cpp"
    harness = harness.replace("GROUPED_TYPES", ", ".join(map(str, sorted(grouped))))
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
    expected = "800-999 | Harald Hardrada every 5s" if mode == "ra_speed" else "800 Harald Hardrada"
    assert expected in instructions
    assert "Archer of the Eyes" not in instructions and "Subotai" not in instructions


def test_speed_hero_guide_and_messages_match_every_native_spawn_stream(candidates):
    from collections import Counter

    from AoE2ScenarioParser.datasets.conditions import ConditionId
    from AoE2ScenarioParser.datasets.effects import EffectId
    from AoE2ScenarioParser.datasets.trigger_lists import Attribute, DamageClass, Operation

    from ascendants_runtime import logical_effects

    scenario = candidates["ra_speed"]
    guide = scenario.message_manager.instructions
    assert "0-199 | Starting commander only" in guide
    assert "Bonuses apply to new arrivals only" in guide
    # Actual CBA triggers include an inclusive lower and an exclusive upper limit.
    labels = {200: (200, "Robin Hood"), 400: (168, "Theodoric the Goth"), 600: (424, "Charles Martel"),
              800: (426, "Harald Hardrada"), 1000: (731, "Genghis Khan"), 1500: (731, "Genghis Khan"),
              2000: (731, "Super Khan"), 2501: (731, "Veteran Khan"), 3001: (731, "Elite Khan"),
              3500: (731, "Elite Khan"), 5000: (731, "Dual Elite Khans")}
    rows = re.findall(r'if \(tier == (\d+)\) xsChatData\("<YELLOW>([^"]+)"\);', xs_source(scenario))
    assert [int(lower) for lower, _ in rows] == list(labels)
    messages = {int(lower): message for lower, message in rows}
    streams = Counter()
    for trigger in scenario.trigger_manager.triggers:
        match = re.fullmatch(r"Hero (?:Milestone|Boost K\d+[AB]?) S([1-8]) W([1-8])(?: K\d+)?", trigger.name)
        if not match:
            continue
        color, owner = map(int, match.groups())
        kills = [c for c in trigger.conditions if c.condition_type == ConditionId.ACCUMULATE_ATTRIBUTE
                 and c.attribute == Attribute.UNITS_KILLED]
        assert all(c.source_player == owner for c in kills)
        lo, = [c.quantity for c in kills if not c.inverted]
        hi = [c.quantity for c in kills if c.inverted]
        band = f"{lo:,}-{hi[0] - 1:,}" if hi else f"{lo:,}+"
        hero, title = labels[lo]
        text = messages[lo]
        assert text.startswith(f"{band} kills | {title}")
        assert len(text) <= 115
        if hi:
            assert text.endswith(f" at {hi[0]:,}")
        shown = text.rsplit(" | ", 1)[0] if hi else text
        assert "\r" + shown.replace(" kills | ", " | ") + "\r" in guide
        timer, = [c.timer for c in trigger.conditions if c.condition_type == ConditionId.TIMER]
        assert f"every {timer}s" in shown
        effects = list(logical_effects(scenario, trigger))
        birth, = [e for e in effects if e.effect_type == EffectId.CREATE_OBJECT]
        assert birth.object_list_unit_id == hero
        for effect in effects:
            if effect.effect_type == EffectId.CHANGE_OBJECT_HP:
                assert effect.operation == Operation.ADD and f"+{effect.quantity} HP" in shown
            if effect.effect_type == EffectId.CHANGE_OBJECT_ATTACK:
                assert effect.operation == Operation.ADD
                assert effect.armour_attack_class == DamageClass.BASE_PIERCE
                assert f"+{effect.armour_attack_quantity} pierce attack" in shown
            if effect.effect_type == EffectId.CHANGE_OBJECT_RANGE:
                assert effect.operation == Operation.SET and f"{effect.quantity} range" in shown
        streams[color, owner, lo] += 1
    assert streams == {(c, o, tier): 2 if tier == 5000 else 1
                       for c in range(1, 9) for o in range(1, 9) for tier in labels}


def test_speed_embeds_every_reviewed_castle_army_and_leaves_normal_ra_independent(candidates, repo):
    import tomllib

    base = _load_build_module(registry.get("evolution_alpha", repo)).CIV_SPAWN_RULES
    normal = xs_source(candidates["evolution_alpha"])
    speed = xs_source(candidates["ra_speed"])
    assert "cbaTeamInterval(" in speed and "cbaTeamInterval(" not in normal
    assert "xsEffectAmount(cAddAttribute, 761, 0," not in speed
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
