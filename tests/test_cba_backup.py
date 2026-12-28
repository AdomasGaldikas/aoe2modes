"""Run the shared six-slot delivery and expiry code against independent object state."""

import os
import re
import shutil
import subprocess
from pathlib import Path


def test_backup_group_refunds_partial_placement_and_expires_only_its_own_references(tmp_path):
    root = Path(__file__).resolve().parents[1]
    xs = (root / "xs/lib/cba-scorpion-backup.xs").read_text()
    xs = re.sub(r"for \((\w+) = 0; < (\d+)\)", r"for (int \1 = 0; \1 < \2; ++\1)", xs)
    pads = "\n".join(f"xsArraySetVector(gBackupPads, {slot}, vector({slot}, 0, 0));" for slot in range(48))
    xs += "\n" + (root / "xs/lib/cba-confirm-backup.xs").read_text()
    harness = (root / "tests/cba_backup_runtime.cpp").read_text()
    source = tmp_path / "backup.cpp"
    source.write_text(harness.replace("// BACKUP_XS", xs.replace("/* PADS */", pads)))
    program = tmp_path / ("backup.exe" if os.name == "nt" else "backup")
    compiler = [shutil.which("g++")] if shutil.which("g++") else [shutil.which("zig"), "c++"]
    assert compiler[0], "The executable CBA tests need g++ or Zig."
    subprocess.run([*compiler, "-std=c++17", "-O0", "-UNDEBUG", str(source), "-o", str(program)],
                   check=True, capture_output=True, text=True, timeout=120)
    subprocess.run([str(program)], check=True, timeout=10)
