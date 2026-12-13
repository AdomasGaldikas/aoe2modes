"""Shared double-click behavior for CBA villagers."""

from AoE2ScenarioParser.datasets.trigger_lists import ObjectAttribute
from AoE2ScenarioParser.datasets.units import UnitInfo


def render_villager_selection(group: int) -> str:
    """Override the exact-ID default once per owner, including future worker births."""
    lines = ["        // Male/female villagers and all their jobs share one selection group."]
    for unit in sorted(UnitInfo.vils(), key=lambda unit: unit.ID):
        lines.append(
            f"        if (objectCount > {unit.ID}) xsEffectAmount(cSetAttribute, {unit.ID}, "
            f"{int(ObjectAttribute.RUN_PATTERN)}, {group}, worldPlayer);"
        )
    return "\n".join(lines) + "\n"
