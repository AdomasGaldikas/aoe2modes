"""Protect long-form private observations from truncated or misaligned records."""

import re
from types import SimpleNamespace

import pytest

import cba_private_checks as qa


@pytest.mark.parametrize(("mode", "leader"), [("ram", 2750), ("ra_speed", 731)])
def test_match_log_stays_below_engine_limit_and_uses_fixed_records(mode, leader, tmp_path):
    scripts = []
    ctx = SimpleNamespace(
        spec=SimpleNamespace(id=mode),
        um=SimpleNamespace(units=[[SimpleNamespace(unit_const=leader, reference_id=c)] for c in range(9)]),
        add_xs=lambda script, label: scripts.append(script),
    )
    qa.measure(ctx, match=True)
    source, = scripts
    capture = source.split("void qaCapture()", 1)[1]
    assert "qaProfile(" not in capture and "qaArmy(color, owner);" in capture
    assert "now < 10 || now > 7200" in capture and "int slot = now / 5;" in capture
    assert "now > 200 && now <= 600 && slot % 3 != 0" in capture
    assert "now > 600 && now <= 1800 && slot % 6 != 0" in capture
    assert "now > 1800 && slot % 24 != 0" in capture
    slots = [slot for slot in range(2, 1441)
             if slot % (1 if slot <= 40 else 3 if slot <= 120 else 6 if slot <= 360 else 24) == 0]
    assert len(slots) == 151 and slots[-1] * 5 == 7200
    assert len(slots) * 8 * 6 * qa.RECORD.size < 1024 * 1024

    # Each snapshot has a normal status row and five tactical rows. Count
    # repeated producer coordinates, the absent-leader alternative, gate and
    # Castle loop bodies before comparing against the binary decoder.
    army = source.split("void qaArmy(", 1)[1].split("\n}\n", 1)[0]
    rows = re.split(r"qaHeader\(color, owner, -10000[0-4]\);", army)[1:]
    assert len(rows) == 5
    assert [row.count("xsWriteFloat(") for row in rows] == [24, 24, 18, 24, 20]
    assert "index = 0; < 4" in rows[2]
    assert "pad = 0; < 5" in rows[4]
    assert "g = 0; < 3" in rows[4] and "k = 0; < 4" in rows[4]
    assert "// PRIVATE_QUEUE" not in source
    assert not any(name in army for name in ("xsTaskUnits(", "xsBuildUnit(", "xsSet", "xsTrainObject("))
    file = tmp_path / "match.xsdat"
    types = [0, -100000, -100001, -100002, -100003, -100004]
    raw = b"".join(
        qa.RECORD.pack(qa.MAGIC, 2 if mode == "ram" else 1, 100, 2, 2, 7, 29, tag, *range(24))
        for tag in types
    )
    file.write_bytes(raw)
    decoded = list(qa.records(file))
    assert [r["type"] for r in decoded] == types
    assert decoded[2]["foreignBuildings"] == 23 and decoded[3]["workshopAvailable"] == 23
    assert decoded[4]["produced7"] == 23 and decoded[5]["castle3HP"] == 20
    file.write_bytes(bytes(qa.RECORD.size))
    with pytest.raises(ValueError, match="Unexpected QA record"):
        list(qa.records(file))
