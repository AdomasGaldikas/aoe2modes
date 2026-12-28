"""Make the one-use Scorpion group atomic, with instance-specific rewards and expiry."""

from copy import deepcopy

from AoE2ScenarioParser.datasets.conditions import ConditionId
from AoE2ScenarioParser.datasets.effects import EffectId
from AoE2ScenarioParser.datasets.units import UnitInfo

from aoe2modes.lib.cba_safety import backup_return, protect_rear_routes


def configure_scorpion_group(ctx, transform):
    by_name = {t.name: t for t in ctx.tm.triggers}
    wrappers = []
    coordinates = []
    for color in range(1, 9):
        model = by_name[f"King Island S{color} W1"]
        original_pads = [(e.location_x, e.location_y) for e in model.effects
                         if e.effect_type == EffectId.CREATE_OBJECT
                         and e.object_list_unit_id == UnitInfo.SCORPION.ID]
        if len(set(original_pads)) != 6 or len(original_pads) != 6:
            raise ValueError(f"Expected six distinct backup pads for P{color}")
        for slot, (x, y) in enumerate(original_pads):
            coordinates.append(f"    xsArraySetVector(gBackupPads, {6 * (color - 1) + slot}, "
                               f"vector({x + .5}, {y + .5}, -1));")
        try_name = f"cbaPrepareBackupP{color}"
        ready_name = f"cbaHasBackupP{color}"
        release_name = f"cbaReleaseBackupP{color}"
        prep = ctx.tm.add_trigger(f"Assemble Scorpion Backup P{color}", looping=1)
        prep.new_condition.timer(timer=1)
        for condition in model.conditions:
            # The physical king is stable across lobby owner remapping. XS resolves
            # the player from the initialized identity token before creating units.
            if condition.condition_type == ConditionId.BRING_OBJECT_TO_AREA or (
                condition.condition_type == ConditionId.VARIABLE_VALUE and condition.variable != 39 + color
            ):
                prep.conditions.append(deepcopy(condition))
        prep.condition_order = list(range(len(prep.conditions)))
        prep.new_effect.script_call(message=try_name)
        ref = backup_return(ctx, prep, color, transform)
        wrappers.extend((
            f"void {try_name}() {{ cbaMarkBackup({color}, {ref}); }}",
            f"void cbaConfirmBackupP{color}() {{ cbaConfirmBackup({color}, {ref}); }}",
            f"bool {ready_name}() {{ return(cbaHasBackup({color})); }}",
            f"void {release_name}() {{ cbaReleaseBackup({color}); }}",
        ))
        for owner in range(1, 9):
            claim = by_name[f"King Island S{color} W{owner}"]
            pads = [(e.location_x, e.location_y) for e in claim.effects
                    if e.effect_type == EffectId.CREATE_OBJECT]
            if pads != original_pads:
                raise ValueError(f"Backup pads depend on runtime owner in {claim.name}")
            # A full batch has already occupied six slots. Checking free room
            # a second time would stall this player's clock, HUD and announcer.
            claim.conditions = [c for c in claim.conditions
                                if c.condition_type == ConditionId.VARIABLE_VALUE]
            claim.condition_order = list(range(len(claim.conditions)))
            claim.new_condition.script_call(xs_function=ready_name)
            claim.effects = [e for e in claim.effects if e.effect_type not in (
                EffectId.CREATE_OBJECT, EffectId.CHANGE_OBJECT_HP, EffectId.CHANGE_OBJECT_ATTACK)]
            claim.effect_order = list(range(len(claim.effects)))
            expired = by_name[f"King Island Cleanup S{color} W{owner}"]
            expired.effects = [e for e in expired.effects if e.effect_type != EffectId.REMOVE_OBJECT]
            expired.effect_order = list(range(len(expired.effects)))
            expired.new_effect.script_call(message=release_name)
            # Also clear a pending delivered batch if its owner is eliminated
            # before the native claim and its expiry timer run.
            elimination = by_name[f"Color Elimination Cleanup S{color} W{owner}"]
            elimination.new_effect.script_call(message=release_name)

    source = (ctx.repo.shared_xs / "lib/cba-scorpion-backup.xs").read_text(encoding="utf-8")
    protect_rear_routes(ctx, transform)
    source += "\n" + (ctx.repo.shared_xs / "lib/cba-confirm-backup.xs").read_text(encoding="utf-8")
    ctx.add_xs(source.replace("/* PADS */", "\n".join(coordinates)) + "\n" + "\n".join(wrappers),
               label="six exact-reference backup Scorpions")
    ctx.message_manager.instructions += (
        "\rBackup needs six clear pads and six free population slots. A failed call is saved. "
        "For 50 seconds the six Scorpions are invincible and kill ordinary units and buildings in one hit."
        "\rSpanish Castles support 60 Conquistadors, including Elites. "
        "Heroes and support only use lobby space."
    )
