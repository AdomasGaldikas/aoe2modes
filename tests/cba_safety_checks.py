"""Check the written map, independently of the builder's rectangle and placement tables."""

from collections import defaultdict, deque

from AoE2ScenarioParser.datasets.conditions import ConditionId
from AoE2ScenarioParser.datasets.effects import EffectId
from AoE2ScenarioParser.datasets.heroes import HeroInfo
from AoE2ScenarioParser.datasets.terrains import TerrainId
from AoE2ScenarioParser.datasets.trigger_lists import Comparison, ObjectClass
from AoE2ScenarioParser.datasets.units import UnitInfo

from aoe2modes.lib import mapview
from ascendants_runtime import birth_runtime, xs_source

COLORS = range(1, 9)


def cell(color, x, y):
    if color in (1, 2, 7, 8):
        x, y = y, x
    return (143 - x if color % 2 == 0 else x, 143 - y if color > 4 else y)


def _tiles(obj):
    return {(x, y) for y in range(obj.area_y1, obj.area_y2 + 1)
            for x in range(obj.area_x1, obj.area_x2 + 1)}


def _north(x, y):
    u = min(x, 143 - x)
    return ((8 <= u <= 43 and 8 <= y <= 43 and (min(u, y) <= 24 or max(u, y) <= 26))
            or (66 <= x <= 77 and 14 <= y <= 29) or (65 <= x <= 78 and 20 <= y <= 23))


def _exposure(land, guards, start, end):
    # Cheapest diagonal route, counting only guarded cells. Ignore every
    # object, as if the gates, walls and buildings have all been demolished.
    assert {start, end} <= land
    queue = deque([start])
    cost = {start: 0}
    while queue:
        x, y = queue.popleft()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                point = x + dx, y + dy
                value = cost[x, y] + (point in guards)
                if point in land and value < cost.get(point, 10000):
                    cost[point] = value
                    (queue.append if point in guards else queue.appendleft)(point)
    return cost[end]


def _check_passages(mm, masks):
    for c in (3, 4, 5, 6):
        def dry(x, y, color=c):
            a, b = cell(color, x, y)
            return mm.get_tile(x=a, y=b).terrain_id not in mapview.WATER_TERRAINS

        # The four elbows and two short bridges each have a working path.
        # Reopen the old one-tile bypass to prove that this test detects it.
        corner = {cell(c, x, y) for x in range(7, 45) for y in range(7, 45) if dry(x, y)}
        ends = cell(c, 22, 44), cell(c, 44, 22)
        allies, enemies = masks[c <= 4], masks[c > 4]
        assert _exposure(corner, allies, *ends) == 0
        assert _exposure(corner, enemies, *ends) >= 32
        old = {cell(c, x, y) for x in range(8, 44) for y in range(8, 44) if min(x, y) < 24}
        assert _exposure(corner, old, *ends) == 0
        if c in (3, 5):
            bridge = {cell(c, x, y) for x in range(64, 80) for y in range(13, 31) if dry(x, y)}
            ends = cell(c, 64, 22), cell(c, 79, 22)
            assert _exposure(bridge, allies, *ends) == 0
            assert _exposure(bridge, enemies, *ends) == 14


def _check_guards(graph, source):
    north = {(x, y) for x in range(144) for y in range(144) if _north(x, y)}
    south = {(x, 143 - y) for x, y in north}
    assert not north & south
    # True means the traveller's home is in the north.
    masks = {True: south, False: north}
    assert not any(name.startswith("No trebs in p") for name in graph)
    assert sum(name.startswith("Allied Route Guard ") for name in graph) == 64
    for c in COLORS:
        assert f"bool cbaRearOwnerP{c}() {{ return(cbaValidRearOwner({c})); }}" in source
        for owner in COLORS:
            guard = graph[f"Allied Route Guard P{c} W{owner}"]
            assert guard.enabled and guard.looping and guard.condition_order == list(range(5))
            timer, ready, active, player, script = guard.conditions
            assert timer.condition_type == ConditionId.TIMER and timer.timer == 1
            for cond, key, value in [(ready, 56, 1), (active, 31 + c, 1), (player, 39 + c, owner)]:
                assert cond.condition_type == ConditionId.VARIABLE_VALUE
                assert cond.comparison == Comparison.EQUAL and not cond.inverted
                assert (cond.variable, cond.quantity) == (key, value)
            assert script.condition_type == ConditionId.SCRIPT_CALL
            assert script.xs_function == f"cbaRearOwnerP{c}"
            assert guard.effect_order == list(range(9)) and len(guard.effects) == 9
            actual = set()
            for e in guard.effects:
                assert e.effect_type == EffectId.REMOVE_OBJECT and e.source_player == owner
                assert e.object_list_unit_id == e.object_type == e.object_group == -1
                assert e.object_state == e.max_units_affected == -1 and not e.selected_object_ids
                area = _tiles(e)
                assert area and not actual & area
                actual.update(area)
            assert actual == masks[c <= 4]
    # No other geographic removal or kill rules for troops. Building limits
    # affect only walls over the cap, TCs and restricted Barracks.
    for name, t in graph.items():
        if name.startswith("Allied Route Guard "):
            continue
        for e in t.effects:
            if e.effect_type not in (EffectId.KILL_OBJECT, EffectId.REMOVE_OBJECT) or e.area_x1 < 0:
                continue
            if name.startswith("Wall Cap Wipe "):
                assert e.object_group == ObjectClass.WALL and not t.enabled and not t.looping
                continue
            assert (e.area_x1, e.area_y1, e.area_x2, e.area_y2) == (0, 0, 143, 143), name
            assert ((name.startswith("Goth Barracks Restriction ") and e.object_list_unit_id == 12)
                    or (name.startswith("tc (p") and e.object_list_unit_id == 109)), name
    return masks


def _check_returns(sc, graph, source):
    snow = set()
    for c in COLORS:
        king_id = HeroInfo.KING_SANCHO.ID if c == 1 else UnitInfo.KING.ID
        king, = [u for u in sc.unit_manager.units[c] if u.unit_const == king_id
                 and (int(u.x), int(u.y)) == cell(c, 0, 39)]
        steps = (("Assemble", "Prepare", "Mark", 2), ("Confirm", "Confirm", "Confirm", 0))
        for step, script, action, start in steps:
            t = graph[f"{step} Scorpion Backup P{c}"]
            assert t.enabled and t.looping and t.condition_order == list(range(5))
            timer, check, *filters = t.conditions
            assert timer.condition_type == ConditionId.TIMER and timer.timer == 1
            assert check.condition_type == ConditionId.BRING_OBJECT_TO_AREA
            assert check.unit_object == king.reference_id
            assert _tiles(check) == {cell(c, x, y) for x in (start, start + 1) for y in range(38, 41)}
            assert [(a.variable, a.quantity) for a in filters] == [(31 + c, 1), (144 + c, 1), (47 + c, 0)]
            if not start:
                snow.update(_tiles(check))
            effect, = t.effects
            assert effect.effect_type == EffectId.SCRIPT_CALL and effect.message == f"cba{script}BackupP{c}"
            assert f"void {effect.message}() {{ cba{action}Backup({c}, {king.reference_id}); }}" in source
    assert len(snow) == 48
    assert all(sc.map_manager.get_tile(x=x, y=y).terrain_id == TerrainId.SNOW for x, y in snow)


def _check_yards(sc, masks):
    # Keep all 24 battlefield gates shut. Open only the eight flag-yard
    # gates, the eight corner gates and the four bridge gates.
    placed = mapview._placements(sc)
    gates = [p for p in placed if p.const in mapview.GATE_IDS]
    front = [p for p in gates if min(p.x, p.y, 144 - p.x, 144 - p.y) == 39.5]
    assert len(front) == 24 and len(gates) == 44
    keep = [p for p in placed if p.const not in mapview.GATE_IDS] + front
    blocked = mapview._blocked(144, keep, gates_block=True)
    walk = mapview._walkable(144, [t.terrain_id for t in sc.map_manager.terrain], blocked)
    for c in COLORS:
        reachable = mapview._bfs(144, walk, cell(c, 11, 53)).keys()
        assert len(reachable) == 3231
        assert not reachable & masks[c <= 4]
        assert (72, 72) not in reachable
        for other in COLORS:
            for row in (53, 55):
                assert (cell(other, 11, row) in reachable) == ((c <= 4) == (other <= 4))


def _check_builder_orders(sc, graph, source, masks):
    blocked = mapview._blocked(144, mapview._placements(sc), gates_block=False)
    walk = mapview._walkable(144, [t.terrain_id for t in sc.map_manager.terrain], blocked)
    variables, selected, orders = defaultdict(int), {}, []
    api = birth_runtime(
        sc, xsTriggerVariable=lambda var: variables[var],
        xsPlayerAttribute=lambda player, attr: 200 if attr in (4, 32) else 1,
        xsCreateUnit=lambda *args: 91234, xsDoesUnitExist=lambda ref: ref == 91234,
        xsArraySetInt=lambda array, index, ref: selected.update({index: ref}),
        xsTaskUnits=lambda *args: orders.append(args),
        xsVectorSet=lambda x, y, z: (x, y), vector=lambda x, y, z: (x, y),
    )
    for c in COLORS:
        variables[136 + c], variables[120 + c] = 1000 + (9 - c), 1
        for unit, col, row in ((83, 10, 53), (293, 11, 55)):
            sx, sy = cell(c, col, 54)
            x, y = cell(c, 11, row)
            assert f"cbaDeliverBuilderBirth({c}, {unit}, {sx}, {sy}, true);" in source
            assert (x, y) not in masks[c <= 4] and walk[y][x] and walk[sy][sx]
            assert mapview._bfs(144, walk, (sx, sy))[x, y] == 1
            selected.clear()
            orders.clear()
            assert api["cbaCreateBuilderBirth"](c, unit, sx, sy, False) == 91234
            assert selected == {0: 91234}
            assert orders == [(70000, 1, (x + 0.5, y + 0.5), -1, False, False, False, -1)]
        for owner in COLORS:
            t = graph[f"Builder Move S{c} W{owner}"]
            chat, = [e for e in t.effects if e.effect_type == EffectId.SEND_CHAT]
            assert chat.source_player == owner and "rear flags" in chat.message
            assert "Idle Villager" in chat.message and "double-click" in chat.message


def check_safety(sc):
    graph = {t.name: t for t in sc.trigger_manager.triggers}
    source = xs_source(sc)
    masks = _check_guards(graph, source)
    _check_passages(sc.map_manager, masks)
    _check_yards(sc, masks)
    _check_returns(sc, graph, source)
    _check_builder_orders(sc, graph, source, masks)
