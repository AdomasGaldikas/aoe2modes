"""RA's maintained map/rules with an isolated teammate-loss Speed Rush layer."""

from dataclasses import replace

from aoe2modes import registry
from aoe2modes.builder import _load_build_module
from aoe2modes.lib.cba_ai import configure_ai
from aoe2modes.lib.cba_army_report import configure_army_report
from aoe2modes.lib.cba_hero_notices import configure_hero_notices
from aoe2modes.lib.cba_progression import configure_progression
from aoe2modes.lib.cba_specialists import configure_specialists
from aoe2modes.lib.civilization_balance import balanced_spawn_rules, render_civilization_balance

from .rush import configure_speed_rush


def build(ctx):
    base = registry.get("evolution_alpha", ctx.repo)
    if ctx.spec.map != base.map or ctx.spec.players != base.players:
        raise ValueError("Speed must use the normal RA map and player settings")
    shared = _load_build_module(base)
    # Read the shared hero roster from RA's config, keeping Speed's own name/version.
    # The managers, XS chunks and substitution dict remain the same shared objects.
    shared.build(
        replace(ctx, spec=replace(ctx.spec, directory=base.directory)),
        army_roster=balanced_spawn_rules(ctx, shared.CIV_SPAWN_RULES),
        army_hp_xs=render_civilization_balance(ctx, shared.CIV_SPAWN_RULES),
    )
    configure_specialists(ctx, shared.v2_cell_for_player)
    configure_progression(ctx, roster=shared.CIV_SPAWN_RULES, active_base=shared.COLOR_ACTIVE_VARIABLE_BASE,
                          world_base=shared.COLOR_WORLD_VARIABLE_BASE, ready=shared.MATCH_READY_VARIABLE_ID)
    units = {unit for row in shared.CIV_SPAWN_RULES.values()
             for unit in shared._unit_family(row[0])}
    configure_speed_rush(ctx, units, shared)
    configure_hero_notices(ctx, ready=shared.MATCH_READY_VARIABLE_ID,
                           hero_base=shared.HERO_RANGE_VARIABLE_BASE,
                           occupied_base=shared.COLOR_OCCUPIED_VARIABLE_BASE,
                           eliminated_base=shared.COLOR_ELIMINATED_VARIABLE_BASE)
    configure_army_report(ctx, active_base=shared.COLOR_ACTIVE_VARIABLE_BASE,
                          world_base=shared.COLOR_WORLD_VARIABLE_BASE, ready=shared.MATCH_READY_VARIABLE_ID,
                          army_base=shared.ARMY_RANGE_VARIABLE_BASE,
                          hero_base=shared.HERO_RANGE_VARIABLE_BASE)
    configure_ai(ctx)
