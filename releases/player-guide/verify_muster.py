"""Build deterministic tests for the guide from the scenarios bundled with Setup.

Run this script at the repository root and pass its output to test_guide.cjs.
The engine readings are modeled. Timing, guards and birth functions come from
the written scenarios. All attempts use healthy Castles and no combat losses.
"""

import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

from AoE2ScenarioParser.datasets.conditions import ConditionId
from AoE2ScenarioParser.datasets.effects import EffectId
from AoE2ScenarioParser.datasets.trigger_lists import Attribute
from AoE2ScenarioParser.scenarios.aoe2_de_scenario import AoE2DEScenario

from aoe2modes import toolchain
from aoe2modes.lib.cba_hero_tiers import hero_tiers

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests"))
from ascendants_runtime import xs_source  # noqa: E402
from cba_muster_runtime import Muster  # noqa: E402


def streams(scenario):
    # The guide and XS report use one representative slot. Check every native
    # trigger pair independently, including separate final-tier spawn pads.
    source = xs_source(scenario)
    births = {name: tuple(map(int, (color, uid, x, y))) for name, color, uid, x, y in re.findall(
        r"void (cbaBirthHero\d+)\(\) \{ cbaCreateHeroBirth\((\d+), (\d+), (\d+), (\d+), \w+\); \}", source,
    )}
    assert len(births) == 8 * 8 * 12
    tiers = list(hero_tiers(scenario.trigger_manager.triggers))
    ends = {t.kills: [tiers[i + 1].kills] if i + 1 < len(tiers) else [] for i, t in enumerate(tiers)}
    expected = {t.kills: sorted((seconds, {200: 200, 400: 168, 600: 424, 800: 426}.get(t.kills, 731))
                                for seconds in t.seconds) for t in tiers}
    result = defaultdict(lambda: defaultdict(list))
    pads = defaultdict(set)
    for t in scenario.trigger_manager.triggers:
        key = re.fullmatch(r"Hero (?:Milestone|Boost K\d+[AB]?) S([1-8]) W([1-8])(?: K\d+)?", t.name)
        if not key:
            continue
        color, owner = map(int, key.groups())
        assert t.enabled and t.looping
        kills = [c for c in t.conditions if c.condition_type == ConditionId.ACCUMULATE_ATTRIBUTE
                 and c.attribute == Attribute.UNITS_KILLED]
        assert all(c.source_player == owner for c in kills)
        lo, = (c.quantity for c in kills if not c.inverted)
        assert [c.quantity for c in kills if c.inverted] == ends[lo]
        seconds, = (c.timer for c in t.conditions if c.condition_type == ConditionId.TIMER)
        name, = (e.message for e in t.effects if e.effect_type == EffectId.SCRIPT_CALL)
        seat, uid, x, y = births.pop(name)
        assert seat == color
        if lo == 5000:
            pads[color, owner].add((x, y))
        result[color, owner][lo].append((seconds, uid))
        for e in t.effects:
            if e.effect_type in (EffectId.CHANGE_OBJECT_ATTACK, EffectId.CHANGE_OBJECT_HP,
                                 EffectId.CHANGE_OBJECT_RANGE):
                assert (e.source_player, e.object_list_unit_id) == (owner, uid)
                assert (e.area_x1, e.area_y1, e.area_x2, e.area_y2) == (x, y, x, y)
    assert not births
    for color in range(1, 9):
        for owner in range(1, 9):
            actual = result[color, owner]
            assert {k: sorted(v) for k, v in actual.items()} == expected
            assert len(pads[color, owner]) == 2
    return {0: [], **expected}


def run(match, civ, castles, target, gathered, other, free, pads, first, weighted):
    match.start(civ, castles=castles, gathered=gathered, other=other, free=free, weighted=weighted)
    if gathered >= target:
        return 0, gathered
    assert all(hero != match.unit for _, hero in pads)
    horizon = ((target - gathered + castles - 1) // castles) * match.interval
    # Free space only decreases. A stalled wave cannot restart during these cases.
    attempts = set(range(match.interval, horizon + 1, match.interval))
    for timer, _hero in pads:
        attempts.update(range(timer, horizon + 1, timer))
    for time in sorted(attempts):
        match.tick(time, [hero for timer, hero in pads if time % timer == 0], hero_first=first)
        if time % match.interval:
            continue
        added = sum(t == time and uid == match.unit for t, uid in match.births.values())
        gathered += added
        if gathered >= target:
            return time, gathered
        if added < castles:
            break
    return None, gathered


def comparisons(scenario, mode):
    match = Muster(scenario)
    tiers = streams(scenario)
    for civ, unit in match.tables["gCbaUnitByCiv"].items():
        for kills, pads in sorted(tiers.items()):
            for castles in range(1, 5):
                for weighted in ([False, True] if unit == 1125 else [False]):
                    for first in (False, True):
                        # Complete teams from home, depleted Castles, nearly-full lobby
                        # and a group that is already ready to march.
                        target, gathered, other, free = {
                            4: (24, 0, 1, 500), 3: (40, 11, 4, 500),
                            2: (18, 5, 2, 12.5), 1: (8, 8 if kills == 0 else 2, 1, 8),
                        }[castles]
                        if unit == 771 and castles == 4:
                            target, gathered, other = 60, 0, 17
                        expected = run(match, civ, castles, target, gathered, other, free, pads,
                                       first, weighted)
                        yield [mode, unit, castles, target, gathered, other, free, kills, first, weighted,
                               *expected]


def review(scenario, mode):
    """Castle troops available at 100 seconds, with and without six support units."""
    match = Muster(scenario)
    roster = (ROOT / "docs/cba-armies.md").read_text(encoding="utf-8")
    units = {int(uid): (civ, unit) for civ, unit, uid in
             re.findall(r"^\| ([^|]+) \| ([^|]+?) \((\d+)\) \|", roster, re.MULTILINE)}
    tiers = streams(scenario)
    for civ, uid in sorted(match.tables["gCbaUnitByCiv"].items()):
        interval = match.tables["gCbaIntervalByCiv"][civ]
        limit = match.tables["gCbaCapByCiv"][civ]
        for support in (0, 6):
            army = {
                "Mode": mode, "Civilization": units[uid][0], "Castle unit": units[uid][1],
                "ID": uid, "Limit": limit, "Wave seconds": interval, "Support": support,
            }
            groups = {}
            for kills, pads in sorted(tiers.items()):
                rates = sorted(rate for rate, _unit in pads)
                label = " + ".join(f"{rate}s" for rate in rates) or "Paused"
                values = {
                    run(match, civ, 4, 4 * (100 // interval), 0, 1 + support, 500, pads, first, weighted)[1]
                    for first in (False, True)
                    for weighted in ([False, True] if uid == 1125 else [False])
                }
                if label in groups:
                    assert groups[label] == values, (mode, civ, kills)
                groups[label] = values
            for label in ("Paused", "5s", "4s", "3s", "4s + 6s"):
                values = groups[label]
                army[label] = min(values) if len(values) == 1 else f"{min(values)} to {max(values)}"
            yield army


def main():
    toolchain.configure()
    installer = (ROOT / "releases/windows-setup/Installer.cs").read_text(encoding="utf-8")
    cases = []
    groups = []
    for mode in ("Speed", "Ram"):
        name, = re.findall(rf'const string {mode}Scenario = "([^"]+)";', installer)
        scenario = AoE2DEScenario.from_file(str(ROOT / "dist" / name))
        cases.extend(comparisons(scenario, mode.lower()))
        groups.extend(review(scenario, "RAM" if mode == "Ram" else mode))
    assert len(cases) == 2 * 63 * 12 * 4 * 2
    path = ROOT / "dist" / "guide-muster-checks.json"
    path.write_text(json.dumps(cases, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {len(cases):,} cases to {path}")
    assert len(groups) == 2 * 62 * 2
    report = ROOT / "dist" / "cba-gathering.csv"
    with report.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=groups[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(groups)
    print(f"Wrote {len(groups)} army plans to {report}")


if __name__ == "__main__":
    main()
