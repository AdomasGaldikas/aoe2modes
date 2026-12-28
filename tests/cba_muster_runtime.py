"""Exercise the written Castle and hero birth code against controlled population readings."""

import re
from collections import defaultdict

from AoE2ScenarioParser.datasets.buildings import BuildingInfo

from ascendants_runtime import birth_runtime, xs_source

SPANISH_BUFFER = 70003


class Muster:
    """Run the real spawn and order functions. Mock the clock, room, map and references."""

    def __init__(self, scenario):
        self.castles = {
            i: [unit.reference_id for unit in units if unit.unit_const == BuildingInfo.CASTLE.ID]
            for i, units in enumerate(scenario.unit_manager.units) if i
        }
        assert len(self.castles) == 8 and all(len(refs) == 4 for refs in self.castles.values())
        tables = {}
        for key in ("Unit", "Cap", "Interval"):
            name = f"gCba{key}ByCiv"
            values = re.findall(rf"xsArraySetInt\({name}, (\d+), (\d+)\);", xs_source(scenario))
            tables[name] = {int(civ): int(value) for civ, value in values}
            assert set(tables[name]) == set(range(1, 63))
        self.tables = tables
        self.runtime = birth_runtime(
            scenario, **tables, cAttributeMilitaryPopulation=40,
            gCbaNextSpawnByColor=defaultdict(int), gCbaBirthOrderUnit={},
            xsArrayGetInt=lambda array, i: self.refs[i] if array == SPANISH_BUFFER else array[i],
            xsArraySetInt=lambda array, i, value: array.__setitem__(i, value),
            xsArrayGetSize=lambda array: len(self.refs) if array == SPANISH_BUFFER else len(array) + 1,
            gCbaArmyRefs=-1, xsArrayCreateInt=lambda *_args: SPANISH_BUFFER,
            xsGetPlayerUnitIds=self.unit_ids, xsGetUnitObjectId=lambda ref: self.objects[ref],
            xsGetGameTime=lambda: self.now,
            xsGetPlayerCivilization=lambda owner: self.civs[owner],
            xsGetPlayerInGame=lambda owner: owner in self.civs,
            # DE returned -1 even for the half-population Elite Karambit.
            xsGetObjectAttribute=lambda owner, unit, attr: -1,
            xsPlayerAttribute=self.attribute, xsCreateUnit=self.create,
            xsDoesUnitExist=lambda ref: ref in self.live or ref in self.objects,
            xsGetUnitHitpoints=lambda ref: 1000 if ref in self.live or ref in self.objects else 0,
            xsGetUnitOwner=lambda ref: self.owner, xsTriggerVariable=lambda i: self.vars[i],
            xsSetTriggerVariable=lambda i, value: self.vars.__setitem__(i, value),
            xsVectorSet=lambda *xyz: xyz, vector=lambda *xyz: xyz,
            xsTaskUnits=self.task,
        )

    def start(self, civ, color=1, castles=4, *, gathered=0, other=0, free=500, weighted=False,
              allies=(), foes=()):
        self.civ, self.color, self.owner = civ, color, 9 - color
        self.unit = self.tables["gCbaUnitByCiv"][civ]
        self.limit = self.tables["gCbaCapByCiv"][civ]
        self.interval = self.tables["gCbaIntervalByCiv"][civ]
        self.live = set(self.castles[color][:castles])
        self.objects = {-(i + 1): self.unit for i in range(gathered)}
        self.objects.update({100_000 + i: 731 for i in range(other)})
        self.births, self.orders, self.destinations, self.now = {}, [], {}, 0
        self.weighted = weighted
        self.free = free
        self.population, self.lobby = 0, 500
        self.military = 1 + other + gathered * (self.cost(self.unit) if weighted else 1)
        self.vars = defaultdict(int, {136 + color: 1000 + self.owner, 120 + color: 1, 112 + color: 1})
        self.civs = {self.owner: self.civ}
        friends = [c for c in range(1, 9) if c != color and (c <= 4) == (color <= 4)]
        enemies = [c for c in range(1, 9) if (c <= 4) != (color <= 4)]
        self.allies = friends[:len(allies)]
        for seat, pick in [*zip(friends, allies, strict=False), *zip(enemies, foes, strict=False)]:
            self.vars[136 + seat] = 1000 + 9 - seat
            self.vars[120 + seat] = 1
            self.civs[9 - seat] = pick
        self.runtime["gCbaNextSpawnByColor"].clear()
        self.runtime["cbaSpawnColor"](color)
        assert not self.births

    def unit_ids(self, owner, unit_id, array):
        assert self.civ == 14 and owner == self.owner and unit_id == -1
        assert array == SPANISH_BUFFER
        self.refs = list(self.objects)
        return array

    def attribute(self, owner, resource):
        assert owner == self.owner
        return {4: self.free, 11: self.population, 32: self.lobby, 40: self.military}[resource]

    def task(self, references, count, destination, *_args):
        ref = references[0]
        assert count == 1 and ref in self.births and ref not in self.destinations
        self.orders.append(ref)
        self.destinations[ref] = destination

    @staticmethod
    def cost(unit):
        return 0.5 if unit == 1125 else 1

    def create(self, unit, owner, *args):
        assert owner == self.owner and self.free >= self.cost(unit)
        ref = 1_000_000 + len(self.births)
        self.births[ref] = (self.now, unit)
        self.objects[ref] = unit
        self.free -= self.cost(unit)
        self.population += self.cost(unit)
        assert self.population <= self.lobby
        self.military += self.cost(unit) if self.weighted else 1
        return ref

    def tick(self, time, heroes=(), *, hero_first=True):
        self.now = time
        if not hero_first:
            self.runtime["cbaSpawnColor"](self.color)
        for unit in heroes:
            self.runtime["cbaCreateHeroBirth"](self.color, unit, 1, 1, False)
        if hero_first:
            self.runtime["cbaSpawnColor"](self.color)
        assert len(self.births) == len(self.orders)


def check_routes(match):
    """Each slider only changes later births. Home is Sheep 0 and Penguin 1."""
    for color in range(1, 9):
        for army in range(6):
            for hero in range(6):
                match.start(4, color)
                match.vars[88 + color], match.vars[112 + color] = 0, 3
                match.tick(match.interval, heroes=(731,))
                first_wave = match.destinations.copy()
                assert len(first_wave) == 5
                match.vars[88 + color], match.vars[112 + color] = army, hero
                match.tick(2 * match.interval, heroes=(731,))
                assert first_wave.items() <= match.destinations.items()
                assert len(match.births) == (10 if hero else 9)
                new_army = []
                for ref in match.orders:
                    x, y, z = match.destinations[ref]
                    assert z == -1
                    # Distance to the home edge is invariant across all eight orientations.
                    edge = min(x, 144 - x, y, 144 - y)
                    is_hero = match.births[ref][1] == 731
                    if ref in first_wave:
                        assert edge == (34.5 if is_hero else 21.5)
                    elif is_hero:
                        assert hero and edge == (None, 21.5, 30.5, 34.5, 38.5, 43.5)[hero]
                    else:
                        assert edge == (21.5, 25.5, 30.5, 34.5, 38.5, 43.5)[army]
                        new_army.append((x, y))
                assert len(new_army) == 4 and len(set(new_army)) == (4, 4, 4, 3, 2, 2)[army]


def check_castle_losses(match):
    """A destroyed Castle drops out before the next due wave even while a group is gathering."""
    for civ in range(1, 63):
        for color in range(1, 9):
            match.start(civ, color)
            # Remove the same four castles in a different order per seat.
            refs = match.castles[color]
            for wave, expected in enumerate((4, 7, 9, 10, 10), start=1):
                time = wave * match.interval
                match.tick(time - 1)
                if wave > 1:
                    match.live.remove(refs[(color + wave) % 4])
                match.tick(time)
                assert len(match.orders) == len(match.births) == expected
            assert not match.live
            match.tick(time + match.interval)
            assert len(match.births) == 10


def check_team_intervals(match):
    """Check both sides with reversed lobby IDs, identical opponents and a mixed home team."""
    for civ in range(1, 63):
        for color in range(1, 9):
            for copies in range(4):
                allies = [civ] * copies + [civ % 62 + 1] * (3 - copies)
                match.start(civ, color, allies=allies, foes=[civ] * 4)
                base = match.interval
                due = base + (0, 1, 3, 6)[copies]
                assert match.runtime["gCbaNextSpawnByColor"][color] == due
                assert match.runtime["cbaTeamInterval"](color, civ) == due
                match.tick(due - 1)
                assert not match.births
                if copies:
                    # An eliminated partner drops out at the next scheduling boundary.
                    match.vars[47 + match.allies[0]] = 1
                match.tick(due)
                assert len(match.births) == 4
                assert match.runtime["gCbaNextSpawnByColor"][color] == due + base + (0, 0, 1, 3)[copies]
            # A vacant color, missing mapping or departed player cannot slow its ally.
            a, b, c = match.allies
            match.vars[47 + a] = 0
            match.vars[120 + a] = 0
            match.vars[136 + b] = 0
            del match.civs[9 - c]
            assert match.runtime["cbaTeamInterval"](color, civ) == base
    match.start(3, other=1, allies=[3] * 3)
    assert (match.limit, match.interval) == (72, 10)
    for n in range(1, 22):
        match.tick(16 * n)
        assert len(match.births) == min(71, 4 * n)
    match.start(14, other=35, allies=[14] * 3)
    for n in range(1, 17):
        match.tick(17 * n)
        assert len(match.births) == min(60, 4 * n)


def check_muster(scenario):
    match = Muster(scenario)
    check_castle_losses(match)
    check_team_intervals(match)
    check_routes(match)
    for civ in range(1, 63):
        for cap in (25, 75, 200, 500):
            match.start(civ)
            match.lobby, match.population = cap, cap - 1.5
            match.tick(match.interval, heroes=(731, 731))
            assert [u for _, u in match.births.values()] == ([731, 1125] if civ == 29 else [731])
            assert match.free > 0
            match.tick(2 * match.interval, heroes=(731,))
            assert len(match.births) == (2 if civ == 29 else 1)
            match.population -= 1
            match.tick(3 * match.interval, heroes=(731, 731))
            assert len(match.births) == (3 if civ == 29 else 2)
        if civ == 14:
            check_spanish(match)
            continue
        for color in range(1, 9):
            for castles in range(1, 5):
                # The existing commander and support leave one partial wave.
                match.start(civ, color, castles)
                count = 2 * castles + 1
                match.military = 1 + match.limit - count
                for i in range(1, 5):
                    t = i * match.interval
                    match.tick(t - 1)
                    assert len(match.births) == min(count, (i - 1) * castles)
                    match.tick(t)
                    assert len(match.births) == min(count, i * castles)
                assert list(match.births) == match.orders
                assert {unit for time, unit in match.births.values()} == {match.unit}
                # An overdue wave resumes immediately. Only one free lobby slot remains.
                match.military -= 3
                match.free = match.cost(match.unit)
                match.tick(t + 1)
                assert len(match.births) == count + 1 and match.free == 0
                match.tick(t + 1 + match.interval, heroes=(731,))
                assert len(match.births) == count + 1
        match.start(civ, other=match.limit - 1)
        match.tick(match.interval, heroes=(731,))
        assert list(match.births.values()) == [(match.interval, 731)]
        match.start(civ, other=match.limit - 1)
        match.tick(match.interval, heroes=(731,), hero_first=False)
        assert [unit for _, unit in match.births.values()] == [match.unit, 731]
        match.start(civ, other=match.limit)
        match.vars[112 + match.color] = 0
        match.tick(match.interval, heroes=(731,))
        assert not match.births


def check_spanish(match):
    """Recheck the actual live Conquistador count after every birth, even mid-wave."""
    for color in range(1, 9):
        for castles in range(1, 5):
            match.start(14, color, castles, other=13)
            assert (match.unit, match.limit, match.interval) == (771, 60, 11)
            for wave in range(1, 60 // castles + 1):
                match.tick(wave * 11, heroes=(731,))
                assert sum(unit == 771 for _, unit in match.births.values()) == wave * castles
            full = wave * 11
            if castles == 4:
                assert full == 165
            match.tick(full + 11, heroes=(731,))
            assert sum(unit == 771 for _, unit in match.births.values()) == 60
            # Upgrading does not vacate a slot. A real loss does.
            refs = [r for r, unit in match.objects.items() if unit == 771]
            for ref in refs[:30]:
                match.objects[ref] = 773
            match.tick(full + 12)
            assert sum(unit in (771, 773) for unit in match.objects.values()) == 60
            del match.objects[refs[0]]
            match.military -= 1
            match.tick(full + 13)
            assert sum(unit in (771, 773) for unit in match.objects.values()) == 60
            assert sum(unit == 771 for _, unit in match.births.values()) == 61
            match.start(14, color, castles, gathered=59, other=31, free=1)
            match.tick(11)
            assert list(match.births.values()) == [(11, 771)]
            match.start(14, color, castles, gathered=59, other=31, free=1)
            match.tick(11, heroes=(731,))
            assert list(match.births.values()) == [(11, 731)]
            # A paused Penguin stops heroes only. Vacant or eliminated players
            # must not get Castle soldiers, even with empty Conquistador slots.
            match.start(14, color, castles, other=75)
            match.vars[112 + color] = 0
            match.tick(11, heroes=(731,))
            assert [u for _, u in match.births.values()] == [771] * castles
            for variable, value in ((47 + color, 1), (120 + color, 0)):
                match.start(14, color, castles)
                match.vars[variable] = value
                match.tick(11)
                assert not match.births
