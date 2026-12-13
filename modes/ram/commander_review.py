"""Compare starting commanders in two RAM packages without installing either one."""

import argparse
import csv
import hashlib
import json
import math
import zlib
from dataclasses import asdict
from pathlib import Path
from zipfile import ZipFile

# These are the only donor properties intentionally corrected in v0.13.1.
CHANGES = (
    "collision_size_x", "collision_size_y", "terrain_restriction", "line_of_sight",
    "bird.search_radius", "type_50.break_off_combat", "type_50.frame_delay",
    "type_50.garrison_firepower", "type_50.interrupt_frame",
)


def unchanged_fields(unit):
    """Keep the appearance, native projectile, voices, stats, tasks and population data."""
    values = asdict(unit)
    for field in CHANGES:
        prefix, _, key = field.rpartition(".")
        (values[prefix] if prefix else values).pop(key)
    return values


def read_package(archive):
    from genieutils.common import ByteHandler
    from genieutils.datfile import DatFile

    with ZipFile(archive) as package:
        report = json.loads(package.read("RAM_CIVILIZATION_LEADERS.json"))
        payload = package.read("resources/_common/dat/empires2_x2_p1.dat")
    if hashlib.sha256(payload).hexdigest() != report["output_sha256"] or report["unit_id"] != 2750:
        raise ValueError(f"Unrecognized commander dataset in {archive}")
    raw = zlib.decompress(payload, wbits=-15)
    data = DatFile.from_bytes(ByteHandler(memoryview(raw)))
    if data.to_bytes() != raw or len(data.civs) != 63:
        raise ValueError(f"Unexpected DAT layout in {archive}")
    actors = []
    for index, (civ, row) in enumerate(zip(data.civs, report["civilizations"], strict=True)):
        if len(civ.units) != 2751 or civ.units[-1].id != 2750 or row["civilization"] != index:
            raise ValueError(f"Unexpected commander for civilization {index} in {archive}")
        actor = civ.units.pop()
        animation = data.graphics[actor.type_50.attack_graphic]
        projectile = civ.units[actor.type_50.projectile_unit_id]
        actors.append((row.get("display_civilization"), row["leader_name"], actor,
                       animation.frame_duration, animation.frame_count, projectile.speed))
    # Hash the entire uncompressed data after stripping the appended actors, including Gaia.
    return hashlib.sha256(data.to_bytes()).digest(), actors


def comparison(previous, candidate):
    old_hash, old = read_package(previous)
    new_hash, new = read_package(candidate)
    if new_hash != old_hash:
        raise ValueError("Game data outside the commander records changed")
    for index, (before, after) in enumerate(zip(old, new, strict=True)):
        civ, name, actor, duration, count, speed = after
        original = before[2]
        if before[:2] != after[:2] or unchanged_fields(original) != unchanged_fields(actor):
            raise ValueError(f"Unexpected commander change for {name}")
        a, b = original.type_50, actor.type_50
        if (not 0 < b.frame_delay < count or not math.isfinite(duration) or duration <= 0
                or abs(b.frame_delay * duration - 0.5) > duration / 2 + 1e-7
                or b.break_off_combat != 0 or actor.line_of_sight != 7 or actor.bird.search_radius != 6
                or actor.collision_size_x != 0.25 or actor.collision_size_y != 0.25
                or actor.terrain_restriction != 28 or b.garrison_firepower != 1 or b.interrupt_frame != -1):
            raise ValueError(f"Unexpected starting profile for {name}")
        if index == 0:
            continue
        yield {
            "Civilization": civ, "Commander": name,
            "Old release (s)": round(a.frame_delay * duration, 4),
            "New release (s)": round(b.frame_delay * duration, 4), "Frame duration (s)": round(duration, 5),
            "Old release frame": a.frame_delay, "New release frame": b.frame_delay,
            "Old sight": original.line_of_sight, "New sight": actor.line_of_sight,
            "Old search": original.bird.search_radius, "New search": actor.bird.search_radius,
            "Old collision radius": round(original.collision_size_x, 2),
            "New collision radius": round(actor.collision_size_x, 2),
            "Old ability flags": a.break_off_combat, "New ability flags": b.break_off_combat,
            "Projectile speed": speed,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("previous", "candidate", "output"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    if args.output.suffix.lower() != ".csv":
        parser.error("Choose a CSV file for the comparison")
    rows = list(comparison(args.previous, args.candidate))
    if len({r["Civilization"] for r in rows if r["Civilization"]}) != 62:
        raise ValueError("Expected 62 distinct civilization labels")
    with args.output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} commander comparisons to {args.output}")


if __name__ == "__main__":
    main()
