"""Build a Windows File Explorer install from the two exact, pinned game payloads."""

from __future__ import annotations

import hashlib
import re
import shutil
from pathlib import Path, PureWindowsPath
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
DIST = HERE.parents[1] / "dist"
ALLOWED = {".txt", ".json", ".aoe2scenario", ".dat", ".wem", ".wav"}
SCENARIOS = "resources/_common/scenario/"
DATASET = "resources/_common/dat/empires2_x2_p1.dat"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def release_inputs():
    source = (HERE / "Installer.cs").read_text(encoding="utf-8")
    values = dict(re.findall(r'const string (\w+) = "([^"]+)";', source))
    ram, speed = (
        re.fullmatch(rf"CBA Hero 4v4 {label} v(\d+\.\d+\.\d+)\.aoe2scenario", values[key])[1]
        for label, key in (("RAM", "RamScenario"), ("RA Speed", "SpeedScenario"))
    )
    return ram, speed, values["RamZipHash"], values["SpeedHash"]


def validate_member(name):
    path = PureWindowsPath(name)
    if (path.drive or path.root or path.as_posix() != name or ".." in path.parts or ":" in name
            or path.suffix not in ALLOWED or any(p.endswith((" ", ".")) for p in path.parts)):
        raise ValueError(f"Unexpected game entry {name}")


def publish_copy(source, target):
    if target.exists():
        if target.is_symlink() or not target.is_file() or digest(target) != digest(source):
            raise FileExistsError(f"Preserving a different file at {target}")
        return
    with source.open("rb") as src, target.open("xb") as dst:
        shutil.copyfileobj(src, dst)


def build(dist=DIST):
    ram, speed, ram_hash, speed_hash = release_inputs()
    ram_zip = dist / f"ram-mod/RAM-v{ram}-mixed-content.zip"
    ram_map = dist / f"CBA Hero 4v4 RAM v{ram}.aoe2scenario"
    speed_map = dist / f"CBA Hero 4v4 RA Speed v{speed}.aoe2scenario"
    if digest(ram_zip) != ram_hash or digest(speed_map) != speed_hash:
        raise ValueError("Game files differ from the selected release")
    prefix = f"mods/local/RAM-v{ram}/"
    output = dist / "windows-setup"
    output.mkdir(parents=True, exist_ok=True)
    target = output / f"CBA-RAM-{ram}-Speed-{speed}-No-EXE.zip"
    readme = (HERE / "copy-start.txt").read_text(encoding="utf-8").format(ram=ram, speed=speed)
    with TemporaryDirectory(dir=output) as tmp, ZipFile(ram_zip) as package:
        staged = Path(tmp) / target.name
        entries = package.namelist()
        if len({f.casefold() for f in entries}) != len(entries):
            raise ValueError("Duplicate Windows filename in RAM")
        for name in entries:
            validate_member(name)
        if not {"info.json", DATASET, SCENARIOS + ram_map.name} <= set(entries):
            raise ValueError("RAM package is incomplete")
        if package.read(SCENARIOS + ram_map.name) != ram_map.read_bytes():
            raise ValueError("The RAM scenario differs from its Data Mod")
        payload = {prefix + name: name for name in entries}
        expected = {}
        with ZipFile(staged, "x") as archive:
            def add(member, data):
                info = ZipInfo(member, (2020, 1, 1, 0, 0, 0))
                info.create_system = 0
                info.external_attr = 0x20
                archive.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=6)
                expected[member] = hashlib.sha256(data).digest()

            add("START-HERE.txt", readme.replace("\n", "\r\n").encode("utf-8"))
            for name, original in sorted(payload.items()):
                add(name, package.read(original))
            for path in (ram_map, speed_map):
                add(SCENARIOS + path.name, path.read_bytes())

        with ZipFile(staged) as archive:
            if archive.namelist() != list(expected):
                raise ValueError("Wrong ZIP layout")
            for info in archive.infolist():
                if hashlib.sha256(archive.read(info)).digest() != expected[info.filename]:
                    raise ValueError(f"File differs after packing {info.filename}")
        sidecar = staged.with_suffix(".zip.sha256")
        sidecar.write_text(f"{digest(staged)}  {target.name}\n", encoding="ascii", newline="\n")
        publish_copy(staged, target)
        publish_copy(sidecar, output / sidecar.name)
    return target


if __name__ == "__main__":
    bundle = build()
    print(f"{digest(bundle)}  {bundle}")
