"""Measure army selections and queue decisions from a finished local RA Speed recording."""

import argparse
import json
import math
import re
import struct
import zlib
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

ATTACK_ORDERS = {"PATROL", "DE_ATTACK_MOVE"}
FORMATIONS = {2: "line", 4: "box", 7: "staggered", 8: "flank"}


def starting_sides(header):
    """Read a complete 8-player DE 68.9 setup, skipping every string and profile.

    mgz 1.8.51 stops after the first player on this format. An additional
    length-prefixed field follows each slot. Reject unfamiliar layouts and
    keep the command-only report usable for other builds and partial lobbies.
    """
    expected = struct.pack("<7sxfI", b"VER 9.4", -1.0, 0x44E666)  # 68.9 in fixed point
    if not header.startswith(expected):
        return {}
    if not re.search(rb"int cbaSpeedTeam\(int color = 0\) \{\s*if \(color <= 4\) return\(1\);", header):
        return {}
    try:
        dlc_count, = struct.unpack_from("<I", header, 36)
        if dlc_count > 128:
            return {}
        offset = 40 + 4 * dlc_count
        # DE setup after the DLC list. Check the actual arena and lobby size.
        size, players = struct.unpack_from("<4xI52xI", header, offset)
        if size != 144 or players != 8:
            return {}
        offset += 106

        def skip_text():
            nonlocal offset
            tag, length = struct.unpack_from("<2sH", header, offset)
            if tag != b"\x60\x0a" or offset + 4 + length > len(header):
                raise ValueError("Unexpected DE string field")
            offset += 4 + length

        slots = {}
        colors = set()
        for _ in range(8):
            color, civ, choices = struct.unpack_from("<4xi12xII", header, offset)
            if color not in range(8) or color in colors or not 1 <= civ <= 62 or choices > 62:
                return {}
            colors.add(color)
            offset += 28 + 4 * choices
            skip_text()
            offset += 1
            for _field in range(3):
                skip_text()
            player, = struct.unpack_from("<i", header, offset + 12)
            if player not in range(1, 9) or player in slots:
                return {}
            slots[player] = (1 if color < 4 else 2, civ)
            offset += 30
            skip_text()
        return slots
    except (struct.error, ValueError):
        return {}


def shared_targets(orders):
    """Count each order once, even when several teammates chose a nearby point."""
    result = {}
    for window in (4, 8, 12):
        paired = set()
        for i, (time, player, side, x, y) in enumerate(orders):
            for j in range(i - 1, -1, -1):
                before, other, team, a, b = orders[j]
                if time - before > window:
                    break
                if player != other and team == side and math.hypot(x - a, y - b) <= 8:
                    paired.update((i, j))
        result[window] = len(paired)
    return {"orders_above_four": len(orders), "allied_order_within_8_tiles_by_seconds": result}


def scenario(header):
    versions = set(re.findall(rb"CBA Hero 4v4 RA Speed v(\d+\.\d+\.\d+)", header))
    if len(versions) != 1:
        raise ValueError("Expected one RA Speed scenario version")
    # Replays can embed the script more than once. Count distinct definitions.
    return {
        "version": versions.pop().decode("ascii"),
        "worker_group_ids": len(set(re.findall(
            rb"xsEffectAmount\(cSetAttribute, (\d+), 140, 1, worldPlayer\);", header,
        ))),
        "hero_notices": len(set(re.findall(
            rb'xsChatData\("<YELLOW>([0-9,+\-]+) kills \| ', header,
        ))),
        "rush_delay_ids": len(set(re.findall(rb"cbaSpeedFrameDelay\(owner, (\d+),", header))),
    }


def sizes(values):
    counts = list(values)
    return {"orders": len(counts), "above_four": sum(n > 4 for n in counts),
            "median": median(counts) if counts else None}


def summarize(actions, slots=None):
    """Count decisions without exporting player names, unit references or private messages."""
    attacks = defaultdict(list)
    periods = defaultdict(list)
    groups = defaultdict(set)
    builds = Counter()
    builders = []
    queues = Counter()
    formations = Counter()
    targets = []
    for seconds, command, action in actions:
        if command == "FORMATION":
            formations[FORMATIONS.get(action["formation_id"], "other")] += 1
        elif command == "DE_QUEUE":
            queues[action["unit_id"]] += 1
        elif command == "BUILD":
            builds[action["building_id"]] += 1
            if action.get("object_ids"):
                builders.append(len(action["object_ids"]))
        elif command in ATTACK_ORDERS and action.get("object_ids"):
            selection = frozenset(action["object_ids"])
            groups[action["player_id"]].add(selection)
            attacks[command].append(len(selection))
            periods[int(seconds // 900) * 15].append(len(selection))
            player = action["player_id"]
            if slots and player in slots and len(selection) > 4:
                x, y = action["x"], action["y"]
                if 0 <= x < 144 and 0 <= y < 144:
                    targets.append((seconds, player, slots[player][0], x, y))
    return {
        "formation_orders": dict(sorted(formations.items())),
        "starting_civilizations_by_side": {
            side: sorted(civ for team, civ in slots.values() if team == side) for side in (1, 2)
        } if slots else None,
        "shared_targets": shared_targets(targets) if slots else None,
        "combat": sizes(n for values in attacks.values() for n in values),
        "by_order": {cmd: sizes(attacks[cmd]) for cmd in sorted(ATTACK_ORDERS)},
        "by_15_minute_start": {start: sizes(values) for start, values in sorted(periods.items())},
        "distinct_selections": sizes(len(s) for sets in groups.values() for s in sets),
        "players_with_orders": len(groups),
        "players_above_four_median": sum(median(map(len, sets)) > 4 for sets in groups.values()),
        "build_orders": dict(sorted(builds.items())),
        "multiple_builder_orders": sum(n > 1 for n in builders),
        "unit_queue_orders": dict(sorted(queues.items())),
    }


def review(recording):
    from mgz import fast

    with recording.open("rb") as stream:
        recording_size = recording.stat().st_size
        size = int.from_bytes(stream.read(4), "little")
        stream.read(4)  # DE chapter offset
        if not 8 < size < recording_size:
            raise ValueError("Invalid recording header")
        header = zlib.decompress(stream.read(size - 8), wbits=-15)
        result = scenario(header)
        slots = starting_sides(header)
        del header
        fast.meta(stream)

        def orders():
            elapsed = 0
            while stream.tell() < recording_size:
                operation, data = fast.operation(stream)
                if operation == fast.Operation.SYNC:
                    elapsed += data[0]
                elif operation == fast.Operation.ACTION:
                    command, action = data[:2]
                    if command.name in ATTACK_ORDERS or command.name in {"BUILD", "DE_QUEUE", "FORMATION"}:
                        yield elapsed / 1000, command.name, action
                elif operation == fast.Operation.POSTGAME:
                    if data["world_time"] != elapsed:
                        raise ValueError("Replay clock disagrees with postgame duration")
                    result["seconds"] = elapsed / 1000
                    return
            raise ValueError("Use a completed replay with a postgame record")

        result.update(summarize(orders(), slots))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("completed_replay", type=Path)
    args = parser.parse_args()
    try:
        result = review(args.completed_replay)
    except ImportError as error:
        parser.error(f"Install mgz==1.8.51 in this environment to read recordings. {error}")
    except (OSError, ValueError, EOFError, struct.error, zlib.error) as error:
        parser.error(f"Cannot read the completed replay. {error}")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
