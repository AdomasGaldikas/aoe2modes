"""Windows manual installation needs only the two profile trees and instructions."""

import hashlib
import importlib.util
import shutil
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import pytest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("copy_bundle", HERE / "copy_bundle.py")
bundle = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bundle)


@pytest.mark.parametrize("name", [
    "../test.wav", "C:/bad.wav", "/absolute.json", "evil.cmd", "bad.exe", "bad.dll",
    "folder./test.txt", "scripts/launch.ps1", "x.zip", "dir\\..\\app.txt", "object:stream.txt",
])
def test_reject_non_game_entries(name):
    with pytest.raises(ValueError):
        bundle.validate_member(name)


def test_copy_to_profile(tmp_path, monkeypatch):
    dist = tmp_path / "dist"
    (dist / "ram-mod").mkdir(parents=True)
    ram = dist / "CBA Hero 4v4 RAM v1.0.2.aoe2scenario"
    speed = dist / "CBA Hero 4v4 RA Speed v1.0.3.aoe2scenario"
    ram.write_bytes(b"new RAM")
    speed.write_bytes(b"new Speed")
    mod = dist / "ram-mod/RAM-v1.0.2-mixed-content.zip"
    with ZipFile(mod, "w", ZIP_DEFLATED) as package:
        package.writestr("info.json", b"{}")
        package.writestr(bundle.DATASET, b"local data")
        package.writestr(bundle.SCENARIOS + ram.name, ram.read_bytes())
        package.writestr("resources/_common/drs/sounds/voice.wav", b"voice")
        package.writestr("RAM_AUDIO_LICENSES.txt", b"license")
    hashes = bundle.digest(mod), bundle.digest(speed)
    monkeypatch.setattr(bundle, "release_inputs", lambda: ("1.0.2", "1.0.3", *hashes))
    path = bundle.build(dist)
    original = path.read_bytes()
    assert bundle.build(dist).read_bytes() == original
    assert path.with_suffix(".zip.sha256").read_text() == (
        f"{hashlib.sha256(original).hexdigest()}  {path.name}\n"
    )
    extracted = tmp_path / "Downloads" / path.stem
    with ZipFile(path) as package:
        assert package.testzip() is None
        assert {name.split("/")[0] for name in package.namelist()} == {"mods", "resources", "START-HERE.txt"}
        package.extractall(extracted)
    instructions = (extracted / "START-HERE.txt").read_text(encoding="utf-8")
    for text in (r"%USERPROFILE%\Games\Age of Empires 2 DE", "1.0.2", "1.0.3", "Definitive Set"):
        assert text in instructions
    account = tmp_path / "Test & user" / "Games" / "Age of Empires 2 DE" / "76561198000000001"
    scenario = account / "resources/_common/scenario"
    scenario.mkdir(parents=True)
    (scenario / "older.aoe2scenario").write_bytes(b"unrelated")
    other = account / "mods/local/other"
    other.mkdir(parents=True)
    (other / "info.json").write_bytes(b"existing mod")
    for tree in ("mods", "resources"):
        shutil.copytree(extracted / tree, account / tree, dirs_exist_ok=True)
    assert (scenario / "older.aoe2scenario").read_bytes() == b"unrelated"
    assert (other / "info.json").read_bytes() == b"existing mod"
    assert (scenario / speed.name).read_bytes() == speed.read_bytes()
    assert (scenario / ram.name).read_bytes() == ram.read_bytes()
    assert not (account / bundle.DATASET).exists()
    with ZipFile(mod) as package:
        for member in package.namelist():
            assert (account / "mods/local/RAM-v1.0.2" / member).read_bytes() == package.read(member)
    speed.write_bytes(b"changed payload")
    with pytest.raises(ValueError, match="selected release"):
        bundle.build(dist)
    speed.write_bytes(b"new Speed")
    ram.write_bytes(b"changed scenario")
    with pytest.raises(ValueError, match="differs"):
        bundle.build(dist)
    assert original == path.read_bytes()
    ram.write_bytes(b"new RAM")
    path.write_bytes(b"user file")
    with pytest.raises(FileExistsError):
        bundle.build(dist)
    assert path.read_bytes() == b"user file"
