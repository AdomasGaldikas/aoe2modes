"""Check the AI embedded in the shipping files, including its actual map coordinates."""

import re
import shutil
import subprocess
from pathlib import Path

from AoE2ScenarioParser.datasets.effects import EffectId
from AoE2ScenarioParser.datasets.techs import TechInfo

from ascendants_runtime import xs_source


def check_tactician(scenario, tmp_path, ram):
    data = scenario.sections["PlayerDataTwo"]
    per = (Path(__file__).resolve().parents[1] / "modes/cba-tactician.per").read_text("ascii")
    for i in range(8):
        player = scenario.player_manager.players[i + 1]
        assert player.human and not player.lock_personality
        assert data.ai_type[i] == 0 and data.ai_names[i] == "CBA Tactician.ai"
        assert data.ai_files[i].ai_per_file_text.replace("\r\n", "\n") == per
    # No standard AI fallback, side effects or unsolicited worker orders.
    rules = re.sub(r";.*", "", per)
    assert "(load" not in rules and "(resign" not in rules and "(build" not in rules
    assert "(set-strategic-number sn-disable-builder-assistance 1)" in rules

    triggers = scenario.trigger_manager.triggers
    walls, = [t for t in triggers if t.name == "Research Walls"]
    assert len(walls.effects) == 8
    for i, e in enumerate(walls.effects, 1):
        assert e.effect_type == EffectId.RESEARCH_TECHNOLOGY and e.source_player == i
        assert e.technology == TechInfo.FORTIFIED_WALL.ID and e.force_research_technology == 1
    dispatch = [t for t in triggers if t.name.startswith("RAM Signal dispatch — P")]
    assert len(dispatch) == (8 if ram else 0)
    for t in dispatch:
        assert t.effects[-1].effect_type == EffectId.SCRIPT_CALL and t.effects[-1].message == "tacHearSignal"
    source = xs_source(scenario)
    assert "PRIVATE_CBA_QA" not in source and "qaArmy(" not in source
    assert source.count(") { cbaMarkBackup(") == 8
    assert source.count(") { cbaConfirmBackup(") == 8
    assert "xsGetPlayerType(owner) != cPlayerTypeHuman" in source
    run_tactician(source, tmp_path, ram)


def run_tactician(source, tmp_path, ram):
    code = source.split("// CBA_TACTICIAN_BEGIN", 1)[1].split("// CBA_TACTICIAN_END", 1)[0]
    body, rule = code.split("rule cbaTactician")
    assert rule.split() == ["active", "minInterval", "2", "{", "tacTick();", "}"]
    assert body.count("xsBuildUnit(") == 1
    # In DE build 188329 a chained boolean declaration containing an inline
    # subtraction failed at load time even though xs-check and C++ accepted it.
    # Keep arithmetic separate in these declarations in both written maps.
    for expression in re.findall(r"\bbool\s+\w+\s*=\s*([^;]+);", body):
        if "&&" in expression or "||" in expression:
            assert not re.search(r"[\w)]\s*[-+*/%]\s*[\w(]", expression), expression
    for forbidden in ("xsGetLocal", "xsChatData", "xsSetPlayer", "xsSetUnit", "xsCreateUnit",
                      "xsRemoveUnit", "xsSetTriggerVariable", "xsGetSelected", "xsSetObject"):
        assert forbidden not in body
    body = re.sub(r"for \((\w+) = (\d+); (<=?) (.+)\) \{", r"for (int \1 = \2; \1 \3 \4; ++\1) {", body)
    owner = re.search(r"int cbaWorldPlayerForColor\([^}]+\}", source)[0]
    bridge = re.findall(r"void tacHearSignal\([^}]+\}", source)
    assert len(bridge) == int(ram)
    caps = re.findall(r"xsArraySetInt\(gCbaCapByCiv, \d+, \d+\);", source)
    assert len(caps) == 62
    (tmp_path / "cba-tactician.h").write_text(
        "\n".join([f"#define MODE_RAM {int(ram)}", owner, body, *bridge,
                   "void initCaps() {", *caps, "}"]), encoding="utf8",
    )
    if gnu := shutil.which("g++"):
        compiler = [gnu]
    elif zig := shutil.which("zig"):
        compiler = [zig, "c++", "-Wno-nullability-completeness", "-UNDEBUG"]
    else:
        raise AssertionError("Install g++ or Zig to run CBA AI tests")
    binary = tmp_path / "cba-tactician.exe"
    harness = Path(__file__).with_name("cba_tactician_runtime.cpp")
    for cmd in ([*compiler, "-std=c++17", "-Wall", "-Werror", "-I", str(tmp_path), str(harness),
                 "-o", str(binary)], [str(binary)]):
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        assert result.returncode == 0, result.stderr + result.stdout
