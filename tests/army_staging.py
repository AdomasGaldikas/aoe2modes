from AoE2ScenarioParser.datasets.conditions import ConditionId
from AoE2ScenarioParser.datasets.effects import EffectId
from AoE2ScenarioParser.datasets.trigger_lists import Operation
from AoE2ScenarioParser.datasets.units import UnitInfo


def assert_staged_opening(scenario):
    graph = {t.name: t for t in scenario.trigger_manager.triggers}
    for color in range(1, 9):
        for family, level, unit in (("Army", 0, UnitInfo.SHEEP), ("Hero", 3, UnitInfo.WAR_PENGUIN)):
            selector = graph[f"{family} Range Select L{level} P{color}"]
            zone, = (c for c in selector.conditions if c.condition_type == ConditionId.BRING_OBJECT_TO_AREA)
            mover, = (u for u in scenario.unit_manager.units[color] if u.reference_id == zone.unit_object)
            assert mover.unit_const == unit.ID
            assert zone.area_x1 <= int(mover.x) <= zone.area_x2
            assert zone.area_y1 <= int(mover.y) <= zone.area_y2
            variable = (88 if family == "Army" else 112) + color
            for owner in range(1, 9):
                detector = graph[f"Color Owner Detect S{color} W{owner}"]
                write, = (e for e in detector.effects
                          if e.effect_type == EffectId.CHANGE_VARIABLE and e.variable == variable)
                assert write.operation == Operation.SET and write.quantity == level
    assert "Assemble several waves" in scenario.message_manager.instructions
