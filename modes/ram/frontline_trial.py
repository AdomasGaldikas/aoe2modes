"""Build the pre-change RAM and Speed control pair without deploying either game."""

import argparse
import hashlib
import tempfile
from pathlib import Path

from aoe2modes import registry
from aoe2modes.builder import build_mode
from aoe2modes.lib.civilization_balance import control_spec
from aoe2modes.paths import paths

from .package import package_mod


def build_pair(game_dir: Path, output: Path):
    dataset = game_dir / "resources/_common/dat/empires2_x2_p1.dat"
    if not dataset.is_file():
        raise FileNotFoundError(dataset)
    specs = [control_spec(registry.get(mode)) for mode in ("ra_speed", "ram")]
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="cba-frontline-") as work:
        scenarios = []
        for spec in specs:
            result = build_mode(spec, out_dir=Path(work))
            target = output / spec.output_name
            data = result.output.read_bytes()
            if target.exists() and target.read_bytes() != data:
                raise FileExistsError(f"Different control already exists at {target}")
            scenarios.append((target, data))
            print(spec.id, result.triggers, "triggers", result.units, "objects", result.xs_lines, "XS lines")
        ram = specs[1]
        _, archive, manifest = package_mod(
            Path(work) / ram.output_name, dataset, output / "ram-mod", ram.directory, frontline_control=True,
        )
        for target, data in scenarios:
            if not target.exists():
                with target.open("xb") as stream:
                    stream.write(data)
            print(target, hashlib.sha256(data).hexdigest())
        print(archive, manifest["archive_sha256"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game-dir", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=paths().dist / "frontline-trial")
    args = parser.parse_args()
    build_pair(args.game_dir, args.out)


if __name__ == "__main__":
    main()
