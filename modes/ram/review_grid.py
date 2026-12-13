"""Reproduce the paired team and Rush comparisons, keeping completed cases resumable."""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

RAM = Path(__file__).resolve().parent
ROOT = RAM.parents[1]


def inputs_hash():
    source = hashlib.sha256()
    for path in (RAM / "muster_review.py", RAM / "army_balance.py", RAM / "assets/balance/screen-inputs.json",
                 RAM / "mode.toml", RAM.parent / "ra_speed/mode.toml", Path(__file__)):
        source.update(path.read_bytes().replace(b"\r\n", b"\n"))
    return source.hexdigest()


def cases():
    # Body count is the observed rule. Keep a separate population sensitivity
    # for comparison with older reviews and a possible future rule change.
    for seconds, contact, seed, formation in (
        (100, "frontal", 1212, "mixed"),
        (100, "frontal", 1212, "loose"),
        (100, "frontal", 1212, "packed"),
        (100, "frontal", 816, "mixed"),
        (100, "wide", 1212, "mixed"),
        (60, "frontal", 1212, "mixed"),
        (180, "frontal", 1212, "mixed"),
    ):
        variants = [("bodies", "bodies")]
        if seed == 1212 and contact == "frontal" and formation == "mixed" and seconds >= 100:
            variants.append(("width", "bodies"))
            if seconds == 180:
                variants.extend([("bodies", "population"), ("width", "population")])
        for frontage, cap in variants:
            suffix = "" if (frontage, cap) == variants[0] else f"-{frontage}-{cap}"
            yield f"slot-{seconds}-{contact}-{seed}-{formation}{suffix}", [
                "--muster", seconds, "--castles", 4, "--rounds", 1, "--seed", seed, "--fixed-slot", contact,
                "--formation", formation, "--frontage-basis", frontage, "--cap-basis", cap,
            ]
    for castles, seconds, rounds, seed in (
        (4, 60, 4, 816), (2, 60, 4, 816), (4, 100, 4, 816), (4, 60, 20, 1212), (4, 100, 20, 1212),
    ):
        rates = [1.5, 1.65, 2, 3] if seed == 816 and seconds == 60 else [2]
        yield f"sample-{castles}-{seconds}-{rounds}-{seed}", [
            "--muster", seconds, "--castles", castles, "--rounds", rounds, "--seed", seed,
            "--fire-rates", *rates,
        ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist/cba-teams")
    args = parser.parse_args()
    args.output.mkdir(exist_ok=True, parents=True)
    digest = inputs_hash()
    print("Roster and model", digest, flush=True)
    for name, options in cases():
        output = args.output / f"{name}.json"
        if output.exists() and json.loads(output.read_text(encoding="utf8")).get("source_hash") == digest:
            continue
        report = json.loads(subprocess.check_output(
            [sys.executable, "-X", "utf8", str(RAM / "muster_review.py"), *map(str, options)],
        ))
        if inputs_hash() != digest:
            raise RuntimeError("Inputs changed during comparison. Rerun with the new files.")
        report["source_hash"] = digest
        temporary = output.with_suffix(".json.tmp")
        temporary.write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
        temporary.replace(output)
        print(name, flush=True)


if __name__ == "__main__":
    main()
