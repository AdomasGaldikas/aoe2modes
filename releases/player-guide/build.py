"""Package an offline player guide from the written RAM and Speed scenarios."""

import argparse
import csv
import hashlib
import json
import math
import re
import sys
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from AoE2ScenarioParser.scenarios.aoe2_de_scenario import AoE2DEScenario

from aoe2modes import toolchain
from aoe2modes.lib.civilization_balance import opening_defenders

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DIST = ROOT / "dist"

sys.path.insert(0, str(ROOT / "modes/ram"))
from approach_review import LANES, PAUSE, opening, rush_settings  # noqa: E402
from army_balance import _numeric_keys, hit_damage, team_with_attacks, volley_damage  # noqa: E402
from castle_review import CASTLE, castle_hits  # noqa: E402

# Audited against all 62 stock civilization tables. See docs/cba-specialists.md.
# Early heroes have no entry bonus. The later Khan values come from the scenario.
BASE_HEROES = {
    "Robin Hood": (110, 11, "pierce", 5),
    "Theodoric the Goth": (450, 10, "melee", 0),
    "Charles Martel": (180, 13, "melee", 6),
    "Harald Hardrada": (150, 13, "melee", 5),
    "Genghis Khan": (300, 25, "pierce", 5),
}


def arrival_stats(name, bonus):
    base = "Genghis Khan" if name == "Starting commander" or "Khan" in name else name
    hp, attack, kind, reach = BASE_HEROES[base]
    if bonus:
        match = re.fullmatch(r"\+(\d+) HP, \+(\d+) pierce attack(?:, (\d+) range)?", bonus)
        if not match or base != "Genghis Khan":
            raise ValueError(f"Check the new arrival stats for {name} ({bonus})")
        hp += int(match[1])
        attack += int(match[2])
        if match[3]:
            reach = int(match[3])
    distance = f"{reach} range" if reach else "close combat"
    return f"{hp} HP · {attack} {kind} · {distance}"


def check_payload(key, path):
    installer = (HERE.parent / "windows-setup/Installer.cs").read_text(encoding="utf-8")
    expected, = re.findall(rf'const string {key}Hash = "([0-9a-f]{{64}})";', installer)
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"Installer checksum mismatch for {path.name}")


def load_mode(mode):
    # Use the actual installer pair even while a newer RAM Data Mod is in private testing.
    installer = (HERE.parent / "windows-setup/Installer.cs").read_text(encoding="utf-8")
    key = {"ram": "Ram", "ra_speed": "Speed"}[mode]
    (filename, version), = re.findall(
        rf'const string {key}Scenario = "(CBA Hero 4v4 [A-Za-z ]+ v(\d+\.\d+\.\d+)\.aoe2scenario)";',
        installer,
    )
    if key == "Speed":
        check_payload(key, DIST / filename)
    scenario = AoE2DEScenario.from_file(str(DIST / filename))
    runtime, = (t.effects[0].message for t in scenario.trigger_manager.triggers if t.name == "XS SCRIPT")
    return version, runtime, scenario.message_manager.instructions


def hero_tiers(guide):
    start = "0-199 | Starting commander only"
    end = "\r\rYour starting commander"
    ladder = guide[guide.index(start):guide.index(end, guide.index(start))]
    result = []
    next_kills = 0
    for line in ladder.splitlines():
        band, hero, *extra = line.split(" | ")
        bounds = band.replace(",", "").rstrip("+").split("-")
        lower = int(bounds[0])
        if lower != next_kills:
            raise ValueError(f"Gap or overlap in the written hero ladder at {lower}")
        next_kills = int(bounds[1]) + 1 if len(bounds) == 2 else None
        if " every " in hero:
            name, timer = hero.rsplit(" every ", 1)
        else:
            name, timer = (hero, extra.pop(0)) if lower else ("Starting commander", "")
        seconds = [int(s) for s in re.findall(r"(\d+)s", timer)]
        if len(extra) > 1 or (lower > 0 and not seconds):
            raise ValueError(f"Unrecognized hero details in {line}")
        bonus = extra[0] if extra else ""
        result.append(dict(kills=lower, band=band.replace("-", "–"), name=name, seconds=seconds,
                           bonus=bonus, stats=arrival_stats(name, bonus)))
    if len(result) != 12 or next_kills is not None:
        raise ValueError("Expected a starting commander and eleven unlocks")
    return result


def tables(runtime):
    values = {}
    for field in ("Unit", "Cap", "Interval", "BuilderThreshold", "Name"):
        entries = re.findall(rf'xsArraySet(?:Int|String)\(gCba{field}ByCiv, (\d+), (.+?)\);', runtime)
        table = {int(civ): json.loads(value) for civ, value in entries}
        if len(entries) != 62 or set(table) != set(range(1, 63)):
            raise ValueError(f"Incomplete or duplicate {field} data")
        values[field] = table
    for age in ("Castle", "Imperial"):
        body = runtime.split(f"int cba{age}Kills(", 1)[1].split("}", 1)[0]
        entries = [(int(civ), int(kills))
                   for condition, kills in re.findall(r"if \(([^)]*)\) return\((\d+)\);", body)
                   for civ in re.findall(r"civ == (\d+)", condition)]
        if len(entries) != 62 or set(dict(entries)) != set(range(1, 63)):
            raise ValueError(f"Incomplete or duplicate {age} Age thresholds")
        values[age] = dict(entries)
    smith = runtime.split("bool cbaSecondSmith(", 1)[1].split("}", 1)[0]
    if re.findall(r"civ == (\d+)", smith) != ["11", "25", "29"]:
        raise ValueError("Refresh the starting Castle ranges for the changed Blacksmith grants")
    return values


def army_rows(ram, speed, guide):
    names = {}
    for text in guide.splitlines():
        match = re.match(r"^\| [^|]+ \| (.+?) \((\d+)\) \| ([^|]+) \| ([^|]+) \|", text)
        if match:
            names[int(match[2])] = (match[1], *[list(map(int, row.split("/"))) for row in match.groups()[2:]])
    versions = (tables(ram), tables(speed))
    for field in ("Unit", "BuilderThreshold", "Name", "Castle", "Imperial"):
        if versions[0][field] != versions[1][field]:
            raise ValueError(f"Separate {field} data by mode before updating the guide")
    notes = json.loads((HERE / "tactics.json").read_text(encoding="utf-8"))
    if set(names) != set(versions[0]["Unit"].values()) or set(notes) != set(versions[0]["Name"].values()):
        raise ValueError("Review the player guide for the changed civilization roster")
    result = []
    for civ, name in versions[0]["Name"].items():
        uid = versions[0]["Unit"][civ]
        unit, *stats = names[uid]
        for table, runtime, row in zip(versions, (ram, speed), stats, strict=True):
            hp = re.findall(rf"cAddAttribute, {uid}, 0, (\d+), worldPlayer\);", runtime)
            if len(hp) > 1 or [table["Cap"][civ], table["Interval"][civ], int(hp[0]) if hp else 0] != row:
                raise ValueError(f"Castle guide disagrees with scenario for {name}")
        # Same starting armour. The Byzantines have extra HP and the second
        # Blacksmith grant increases Castle range after the first eight seconds.
        result.append(dict(civ=name, unit=unit, id=uid, ram=stats[0], speed=stats[1],
                           razes=versions[0]["BuilderThreshold"][civ], note=notes[name],
                           castleKills=versions[0]["Castle"][civ], imperialKills=versions[0]["Imperial"][civ],
                           castleHP=round(CASTLE["hp"] * (1.2 if civ == 7 else 1)),
                           castleRange=CASTLE["range"] + 1 + (civ in (11, 25, 29))))
    return sorted(result, key=lambda row: row["civ"])


def read_support(armies):
    targets = {army["id"]: army["unit"] for army in armies} | {82: "Castle"}
    with (ROOT / "docs/cba-support-roster.csv").open(encoding="utf-8", newline="") as stream:
        return [{
            "unit": row["Unit"], "producer": row["Producer"], "id": int(row["Unit ID"]),
            "conditional": row["Evidence"] == "DAT only",
            "time": int(row["Base training seconds"]), "hp": int(row["Base HP"]),
            "range": float(row["Range"]), "reload": float(row["Reload seconds"]),
            "hits": {uid: float(row[f"Hit vs {name}"]) for uid, name in targets.items()},
        } for row in csv.DictReader(stream)]


def check_rush(runtime, armies):
    """Match the actual Speed payload to every travel and opening estimate."""
    config = rush_settings()
    body = runtime.split("void cbaSpeedSetOwner(", 1)[1].split("void cbaSpeedTick(", 1)[0]
    (movement, reload), = re.findall(
        r"if \(enabled\) \{\s*movement = ([\d.]+);\s*reload = ([\d.]+);", body)
    duration, = re.findall(r"int deadline = now \+ (\d+);", runtime)
    delay, = re.findall(r"if \(now >= (\d+) && bothTeamsAlive\)", runtime)
    if (int(duration) != config["duration_seconds"] or int(delay) != config["delay_seconds"]
            or float(movement) != config["movement_multiplier"]
            or not math.isclose(float(reload), 1 / config["fire_rate_multiplier"])):
        raise ValueError("Rush tuning differs from the installer scenario")
    for army in armies:
        uid = army["id"]
        if (body.count(f"cMulAttribute, {uid}, cMovementSpeed, movement, owner") != 1
                or body.count(f"cMulAttribute, {uid}, cAttackReloadTime, reload, owner") != 1
                or len(re.findall(rf"cbaSpeedFrameDelay\(owner, {uid}, \d+, enabled, reload\)", body)) != 1):
            raise ValueError(f"Review Rush coverage for {army['civ']}")
    return config


def lane_rows(unit, units, rush):
    """Start at maximum range. Count opportunities for a single opening volley at a time."""
    if unit["range"] <= 1:
        return {}
    result = {}
    for uid, opponent in units.items():
        if opponent["range"] > 1:
            continue
        counts = []
        # The first bit boosts the shooter, the second the melee pursuer.
        for state in range(4):
            args = dict(firing=rush if state & 1 else None, chasing=rush if state & 2 else None)
            pair = []
            for room in (0, 12):
                early = (opening(unit, opponent, room, round_frames=math.floor, **args).arrivals
                         if args["firing"] else None)
                late = opening(unit, opponent, room, **args).arrivals
                pair.append(str(late) if early in (None, late) else f"{late}–{early}")
            counts.append(pair)
        result[uid] = counts
    return result


def matchup_rows(armies, tiers, ram, speed):
    """Keep the landed damage totals independent of the straight-lane comparisons."""
    rush = rush_settings()
    if PAUSE != 0.25 or 12 not in LANES:
        raise ValueError("Review the in-guide lane assumptions")
    inputs = json.loads((ROOT / "modes/ram/assets/balance/screen-inputs.json").read_text(encoding="utf-8"))
    units = {u["unit_id"]: _numeric_keys(u) for u in inputs["units"].values()}
    units = opening_defenders(units, ram, speed)
    with (ROOT / "docs/cba-hero-hits.csv").open(encoding="utf-8", newline="") as stream:
        hits = {int(row["Unit ID"]): row for row in csv.DictReader(stream)}
    if len(units) != 62 or units.keys() != hits.keys() or units.keys() != {army["id"] for army in armies}:
        raise ValueError("Castle roster and matchup tables must cover the same 62 units")
    providers = [u for u in units.values() if u["team_attacks"]]
    buildings = dict(castle_hits(units))
    result = {}
    for army in armies:
        uid = army["id"]
        unit = units[uid]
        row = hits[uid]
        # Written scenario names use Incas and Mayans. The roster uses Inca and Maya.
        display = {"Inca": "Incas", "Maya": "Mayans"}.get(row["Civilization"], row["Civilization"])
        if (display, row["Castle target"]) != (army["civ"], army["unit"]):
            raise ValueError(f"Review the matchup labels for {uid}")
        hero_hits = {}
        for tier in tiers[1:]:
            kills, name = tier["kills"], tier["name"]
            hit = float(row[f"{kills} {name} per hit"])
            count = sum(60 // seconds for seconds in tier["seconds"])
            if abs(float(row[f"{kills} group after 60s"]) - hit * count) > 1e-5:
                raise ValueError(f"Check {name} timing at {kills} kills")
            hero_hits[kills] = hit
        # Keep actual damage changes, including the one-damage minimum.
        # Apply the provider in isolation so changing or duplicating an ally
        # in the guide cannot silently stack a bonus.
        buffs = {}
        for provider in providers:
            recipient = dict(unit, team_attacks=[])
            boosted = team_with_attacks([recipient, provider])[0]
            if boosted["attack"] == unit["attack"]:
                continue
            for key, target in units.items():
                change = round(hit_damage(boosted, target) - hit_damage(unit, target), 6)
                if change:
                    if unit["projectiles"] > 1:
                        raise ValueError(f"Review secondary attack bonuses for {uid}")
                    if key in buffs:
                        raise ValueError(f"Review multiple team bonuses on {uid} against {key}")
                    buffs[key] = [provider["unit_id"], change]
        result[uid] = dict(
            pace=round(unit["speed"], 6), lanes=lane_rows(unit, units, rush),
            castle=buildings[uid],
            estimated=bool((unit.get("secondary_profile") or {}).get("estimated")),
            hp=unit["hp"], melee=unit["armour"][4], pierce=unit["armour"][3],
            resistance=round(unit["bonus_damage_resistance"] * 100), shots=max(1, int(unit["projectiles"])),
            through=bool(unit["projectile_profile"] and unit["projectile_profile"]["hit_mode"] == 1
                         and unit["projectile_profile"]["vanish_mode"] == 1),
            hits={key: hit_damage(unit, target) for key, target in units.items()},
            volleys={key: round(volley_damage(unit, target, all_landed=True), 6)
                     for key, target in units.items()} if unit["projectiles"] > 1 else {},
            bonuses=buffs, heroes=hero_hits,
        )
    return result


def add_counter_examples(armies):
    """Match tactical examples to real unit IDs. Use the same names as the planner menus."""
    with (ROOT / "docs/cba-counter-teams.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    counters = {int(r["Unit ID"]): r for r in rows}
    names = {r["Enemy"]: uid for uid, r in counters.items()}
    labels = {a["id"]: a["civ"] for a in armies}
    if len(names) != len(rows) or labels.keys() != counters.keys():
        raise ValueError("Counter examples must cover each Castle army once")
    with (ROOT / "docs/cba-full-armies.csv").open(encoding="utf-8", newline="") as f:
        full = list(csv.DictReader(f))
    responses = {row["Opponent"]: row for row in full}
    if len(full) != len(names) or responses.keys() != names.keys():
        raise ValueError("Expected a full-army response for every civilization")
    for army in armies:
        row = responses[counters[army["id"]]["Enemy"]]
        team = [names[n] for n in row["Four allies"].split(", ")]
        margin = min(float(row[key]) for key in ("Lowest timed margin", "Lowest full margin"))
        if len(team) != 4 or len(set(team)) != 4 or army["id"] in team or margin <= 0:
            raise ValueError(f"Check the response to {army['civ']}")
        army["counter"] = [labels[i] for i in team]


def build():
    toolchain.configure()
    ram_version, ram, ram_instructions = load_mode("ram")
    speed_version, speed, instructions = load_mode("ra_speed")
    guide = (ROOT / "docs/cba-armies.md").read_text(encoding="utf-8")
    armies = army_rows(ram, speed, guide)
    add_counter_examples(armies)
    tiers = hero_tiers(instructions)
    if tiers != hero_tiers(ram_instructions):
        raise ValueError("Review the differences between the two hero ladders")
    return dict(ram=ram_version, speed=speed_version, tiers=tiers, armies=armies,
                support=read_support(armies), matchups=matchup_rows(armies, tiers, ram, speed),
                rush=check_rush(speed, armies))


def render(data):
    template = (HERE / "guide.html").read_text(encoding="utf-8")
    if template.count("__CBA_DATA__") != 1:
        raise ValueError("Expected one inline guide data insertion point")
    content = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return template.replace("__CBA_DATA__", content)


def friends_bundle(data, guide):
    from hero_sheet import draw, read_guide

    name = f"CBA-RAM-{data['ram']}-and-RA-Speed-{data['speed']}"
    setup = DIST / "windows-setup" / f"{name}-Setup.exe"
    ram_archive = DIST / "ram-mod" / f"RAM-v{data['ram']}-mixed-content.zip"
    check_payload("RamZip", ram_archive)
    with ZipFile(ram_archive) as package:
        scenario, = (f for f in package.namelist() if f.endswith(".aoe2scenario"))
        if package.read(scenario) != (DIST / Path(scenario).name).read_bytes():
            raise ValueError("RAM scenario differs from the multiplayer bundle")
    destination = setup.with_name(f"{name}-Friends-Guide-9.zip")
    speed, tiers = read_guide(guide)
    if (speed, tiers) != (data["speed"], data["tiers"]):
        raise ValueError("Print the tiers from the matching guide")
    sheet = BytesIO()
    draw(sheet, speed, tiers)
    sheet_name = f"CBA-Speed-Rush-Hero-Tiers-v{speed}.pdf"
    start = (HERE / "start-here.txt").read_text(encoding="utf-8").format(
        setup=setup.name, guide=guide.name, sheet=sheet_name, ram=data["ram"], speed=data["speed"],
    )
    with setup.open("rb") as stream:
        setup_hash = hashlib.file_digest(stream, "sha256").hexdigest()
    hashes = f"{setup_hash}  {setup.name}\n{hashlib.sha256(guide.read_bytes()).hexdigest()}  {guide.name}\n"
    hashes += f"{hashlib.sha256(sheet.getvalue()).hexdigest()}  {sheet_name}\n"
    with ZipFile(destination, "x", ZIP_DEFLATED, compresslevel=1) as bundle:
        bundle.writestr("START-HERE.txt", start.replace("\n", "\r\n"))
        bundle.write(guide, guide.name)
        bundle.writestr(sheet_name, sheet.getvalue())
        bundle.write(setup, setup.name)
        bundle.writestr("SHA256SUMS.txt", hashes)
    with ZipFile(destination) as bundle:
        if bundle.testzip() is not None:
            raise ValueError("Friend bundle failed verification")
    print(f"Wrote {destination}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DIST / "CBA-Player-Guide.html")
    parser.add_argument("--bundle", action="store_true", help="Include the matching Windows installer")
    args = parser.parse_args()
    data = build()
    args.output.write_text(render(data), encoding="utf-8")
    print(f"RAM {data['ram']}, Speed {data['speed']}. Wrote {args.output}")
    if args.bundle:
        friends_bundle(data, args.output)


if __name__ == "__main__":
    main()
