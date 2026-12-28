"""Check the native selection links and run the embedded report with mock engine readings."""

import re
import shutil
import subprocess
from pathlib import Path

from AoE2ScenarioParser.datasets.buildings import BuildingInfo
from AoE2ScenarioParser.datasets.conditions import ConditionId
from AoE2ScenarioParser.datasets.effects import EffectId
from AoE2ScenarioParser.datasets.trigger_lists import Comparison
from AoE2ScenarioParser.datasets.units import UnitInfo

from ascendants_runtime import xs_source


def _check_selectors(scenario):
    graph = scenario.trigger_manager.triggers
    by_name = {t.name: t for t in graph}
    assert sum(t.name.startswith("Army report ") for t in graph) == 64
    assert "ARMY REPORT" in scenario.message_manager.instructions
    references = set()
    for color in range(1, 9):
        kings = {u.reference_id for u in scenario.unit_manager.units[color]
                 if u.unit_const == UnitInfo.KING.ID}
        selected = set()
        for owner in range(1, 9):
            tag = f"S{color} W{owner}"
            name, = (e for e in by_name[f"White King Kills {tag}"].effects
                     if e.effect_type == EffectId.CHANGE_OBJECT_NAME)
            king, = name.selected_object_ids
            assert name.source_player == owner and king in kings
            selected.add(king)
            press = by_name[f"Army report select {tag}"]
            assert press.enabled and press.looping
            timer, native, active, click = press.conditions
            assert timer.condition_type == ConditionId.TIMER and timer.timer == 1
            for condition, key, value in [(native, 39 + color, owner), (active, 31 + color, 1)]:
                assert condition.condition_type == ConditionId.VARIABLE_VALUE
                assert condition.comparison == Comparison.EQUAL and not condition.inverted
                assert (condition.variable, condition.quantity) == (key, value)
            assert click.condition_type == ConditionId.OBJECT_SELECTED_MULTIPLAYER
            assert (click.source_player, click.unit_object, click.inverted) == (owner, king, 0)
            call, = press.effects
            assert call.effect_type == EffectId.SCRIPT_CALL and call.message == f"cbaReadReportP{color}"
        assert len(selected) == 1
        references.update(selected)
    assert len(references) == 8


def _check_progression(scenario, rules):
    graph = {t.name: t for t in scenario.trigger_manager.triggers}
    assert "Castles have fallen" not in scenario.message_manager.loss
    assert not any(" kills (p" in name or name.startswith(("feudal ups", "Sparse Feudal", "castle ups"))
                   for name in graph)
    for slot in range(1, 9):
        stages = {"Opening": rules.opening, "Second": rules.second, "Castle": (102,), "Imperial": (103,)}
        stages.update({f"Extra{civ}": techs for civ, techs in rules.extra.items()})
        for stage, grants in stages.items():
            t = graph[f"CBA {stage} W{slot}"]
            assert not t.looping and bool(t.enabled) == (stage != "Imperial")
            *timers, gate = t.conditions
            assert gate.condition_type == ConditionId.SCRIPT_CALL
            assert gate.xs_function == f"cba{stage}W{slot}"
            assert [c.timer for c in timers] == {"Second": [8], "Imperial": [1]}.get(stage, [])
            assert all(c.condition_type == ConditionId.TIMER for c in timers)
            assert tuple(e.technology for e in t.effects
                         if e.effect_type == EffectId.RESEARCH_TECHNOLOGY) == grants
            for effect in t.effects:
                if effect.effect_type == EffectId.ACTIVATE_TRIGGER:
                    assert stage == "Castle"
                    assert effect.trigger_id == graph[f"CBA Imperial W{slot}"].trigger_id
                else:
                    assert effect.source_player == slot
            if stage == "Castle":
                assert t.effects[-1].effect_type == EffectId.ACTIVATE_TRIGGER


def check_report(scenario, tmp_path):
    assert scenario.sections["Options"].all_techs == 0
    _check_selectors(scenario)
    source = xs_source(scenario)
    report = source.split("// CBA_ARMY_REPORT_BEGIN", 1)[1].split("// CBA_ARMY_REPORT_END", 1)[0]
    body, rule = report.split("rule cbaWaveHints")
    assert rule.split() == ["active", "minInterval", "1", "{", "cbaWaveHintTick();", "}"]
    body = re.sub(r"for \((\w+) = (\d+); <= (\d+)\)", r"for (int \1 = \2; \1 <= \3; ++\1)", body)
    # XS concatenates a string literal and an integer. C++ needs an owned
    # string on the left to avoid treating the integer as a pointer offset.
    body = re.sub(r'xsChatData\(("[^"]*") \+ ', r"xsChatData(string(\1) + ", body)
    functions = [
        re.search(r"(?:int|bool|float) " + name + r"\([^}]+\}", source)[0]
        for name in ("cbaWorldPlayerForColor", "cbaValidRearOwner", "cbaPopulationRoom", "cbaPopulationCost",
                     "cbaHasPopulationRoom")
    ]
    functions.append(source.split("// CBA_ADMISSION_BEGIN", 1)[1].split("// CBA_ADMISSION_END", 1)[0])
    ages = source.split("// CBA_PROGRESSION_BEGIN", 1)[1].split("// CBA_PROGRESSION_END", 1)[0]
    functions.append(re.sub(r"for \((\w+) = (\d+); <= (\d+)\)",
                            r"for (int \1 = \2; \1 <= \3; ++\1)", ages))
    from aoe2modes.lib.cba_progression import progression

    rules = progression(Path(__file__).resolve().parents[1] / "modes", range(1, 63))
    _check_progression(scenario, rules)
    assert "Gather waves. Push together." in source and "building razings" not in source
    for i, age in enumerate(("Castle", "Imperial")):
        thresholds = ", ".join(str(rules.ages[c][i]) for c in range(1, 63))
        functions.append(f"const int expected{age}[] = {{-1, {thresholds}}};")
    setup = re.findall(r"xsArraySetInt\(gCba(?:Interval|Cap|Unit)ByCiv, \d+, \d+\);", source)
    assert len(setup) == 62 * 3
    setup.extend(f"living[{u.reference_id}] = {9 - color};"
                 for color, row in enumerate(scenario.unit_manager.units) if color
                 for u in row if u.unit_const == BuildingInfo.CASTLE.ID)
    assert len(setup) == 62 * 3 + 32
    (tmp_path / "cba-report.h").write_text(
        "\n".join([*functions, body, "void initTables() {", *setup, "}"]), encoding="utf8",
    )
    if gnu := shutil.which("g++"):
        compiler = [gnu]
    elif zig := shutil.which("zig"):
        compiler = [zig, "c++", "-Wno-nullability-completeness", "-UNDEBUG"]
    else:
        raise AssertionError("Install g++ or Zig to run CBA report tests")
    binary = tmp_path / "cba-report.exe"
    harness = Path(__file__).with_name("cba_report_runtime.cpp")
    for cmd in ([*compiler, "-std=c++17", "-Wall", "-Werror", "-I", str(tmp_path), str(harness),
                 "-o", str(binary)], [str(binary)]):
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        assert result.returncode == 0, result.stderr + result.stdout
