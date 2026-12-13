"""After build.ps1, run pytest releases/windows-setup against the packaged Windows EXE."""

import json
import os
import re
import subprocess
from pathlib import Path
from zipfile import ZipFile

import pytest

ROOT = Path(__file__).resolve().parents[2]
DIST = ROOT / "dist"


def version(mode):
    # A local Data Mod candidate may be ahead of the multiplayer installer.
    installer = Path(__file__).with_name("Installer.cs").read_text(encoding="utf-8")
    value, = re.findall(rf'const string {mode}Scenario = "[^"]+ v(\d+\.\d+\.\d+)\.aoe2scenario";', installer)
    return value


@pytest.mark.skipif(os.name != "nt", reason="Windows installer")
def test_upgrade_with_game_cached_ram_metadata(tmp_path):
    ram, speed = version("Ram"), version("Speed")
    setup = DIST / "windows-setup" / f"CBA-RAM-{ram}-and-RA-Speed-{speed}-Setup.exe"
    profile = tmp_path / "Test & upgrade" / "76561198000000001"
    scenarios = profile / "resources/_common/scenario"
    scenarios.mkdir(parents=True)
    new = scenarios / f"CBA Hero 4v4 RA Speed v{speed}.aoe2scenario"
    old = scenarios / "CBA Hero 4v4 RA Speed v0.2.0.aoe2scenario"
    old.write_bytes(b"previous release")
    mod = profile / f"mods/local/RAM-v{ram}"
    info = mod / "info.json"

    def install(*flags, expected=0):
        result = subprocess.run([setup, "--profile", profile, *flags], capture_output=True, timeout=180)
        assert result.returncode == expected, (result.stdout, result.stderr)
        assert not list(profile.glob(".cba-setup-*"))
        assert old.read_bytes() == b"previous release"

    install("--ram-only")
    assert not new.exists()
    with ZipFile(DIST / f"ram-mod/RAM-v{ram}-mixed-content.zip") as package:
        for member in package.namelist():
            assert (mod / member).read_bytes() == package.read(member), member

    # Match DE's on-disk rewrite on first load, without reading a real game profile.
    metadata = json.loads(info.read_bytes())
    metadata.update(Author="Unpublished", CacheStatus=0)
    cached = json.dumps(metadata, sort_keys=True, separators=(",", ":")).encode()
    info.write_bytes(cached)
    stamp = info.stat().st_mtime_ns
    install()
    assert info.read_bytes() == cached and info.stat().st_mtime_ns == stamp
    assert new.read_bytes() == (DIST / new.name).read_bytes()
    installed = new.stat().st_mtime_ns
    install("--speed-only")
    assert new.stat().st_mtime_ns == installed

    # Only the known rewrite at this exact metadata path is safe to ignore.
    new.unlink()
    info.write_bytes(b"personal edit")
    install(expected=1)
    assert info.read_bytes() == b"personal edit" and not new.exists()
    info.write_bytes(cached)
    gameplay = mod / "resources/_common/scenario" / f"CBA Hero 4v4 RAM v{ram}.aoe2scenario"
    gameplay.write_bytes(cached)
    install(expected=1)
    assert gameplay.read_bytes() == cached and not new.exists()
