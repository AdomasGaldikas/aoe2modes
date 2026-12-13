"""A bounded, refreshable comeback boost; no imported Adrenaline trigger graph."""

import math
import re
import tomllib

from AoE2ScenarioParser.datasets.players import PlayerId
from AoE2ScenarioParser.datasets.trigger_lists import Comparison
from AoE2ScenarioParser.datasets.units import UnitInfo


def load_settings(directory):
    with (directory / "mode.toml").open("rb") as handle:
        values = tomllib.load(handle)["speed_rush"]
    for name in ("delay_seconds", "duration_seconds"):
        if type(values[name]) is not int or values[name] < (0 if name == "delay_seconds" else 1):
            raise ValueError(f"speed_rush.{name} must be a valid integer duration")
    for name in ("movement_multiplier", "fire_rate_multiplier"):
        value = values[name]
        if isinstance(value, bool) or not isinstance(value, (float, int)):
            raise ValueError(f"speed_rush.{name} must be numeric")
        if not math.isfinite(value) or not 1 < value <= 4:
            raise ValueError(f"speed_rush.{name} must be finite and in (1, 4]")
    return values


def render_runtime(unit_ids, settings, *, occupied_base, eliminated_base, countdown_base):
    speed = float(settings["movement_multiplier"])
    fire_rate = float(settings["fire_rate_multiplier"])
    announcement = f"{speed:g}x movement, {fire_rate:g}x attack rate for {settings['duration_seconds']}s."
    effects = []
    roster = sorted(set(unit_ids))
    for slot, unit_id in enumerate(roster):
        for attribute, factor in (("cMovementSpeed", "movement"), ("cAttackReloadTime", "reload")):
            effects.append(f"    xsEffectAmount(cMulAttribute, {unit_id}, {attribute}, {factor}, owner);")
        effects.append(f"    cbaSpeedFrameDelay(owner, {unit_id}, {slot}, enabled, reload);")
    # An earned packed trebuchet can travel with the regrouping army. Keep its
    # native siege rate to preserve the defending army's window to respond.
    packed_trebuchet = UnitInfo.TREBUCHET_PACKED.ID
    if packed_trebuchet not in unit_ids:
        effects.append(
            f"    xsEffectAmount(cMulAttribute, {packed_trebuchet}, cMovementSpeed, movement, owner);"
        )
    return f"""// RA Speed Rush: state transitions only, never a per-tick stat multiplier.
int gRaSpeedSeenLoss = -1;
int gRaSpeedUntil = -1;
int gRaSpeedApplied = -1;
int gRaSpeedDelays = -1;
int gRaSpeedRefs = -1;

void cbaSpeedInitialize() {{
    if (gRaSpeedSeenLoss >= 0) return;
    gRaSpeedSeenLoss = xsArrayCreateInt(9, 0, "raSpeedSeenLoss");
    gRaSpeedUntil = xsArrayCreateInt(3, 0, "raSpeedUntil");
    gRaSpeedApplied = xsArrayCreateInt(9, 0, "raSpeedApplied");
    gRaSpeedDelays = xsArrayCreateFloat({8 * len(roster) * 2}, -1.0, "raSpeedDelays");
}}

int cbaSpeedTeam(int color = 0) {{
    if (color <= 4) return(1);
    return(2);
}}

string cbaSpeedTeamName(int team = 0) {{
    if (team == 1) return("[RA Speed] Team 1");
    return("[RA Speed] Team 2");
}}

bool cbaSpeedColorAlive(int color = 0) {{
    if (xsTriggerVariable({occupied_base} + color - 1) != 1) return(false);
    if (xsTriggerVariable({eliminated_base} + color - 1) == 1) return(false);
    return(true);
}}

bool cbaSpeedTeamHasSurvivor(int team = 0) {{
    for (color = 1; <= 8) {{
        if (cbaSpeedTeam(color) == team && cbaSpeedColorAlive(color)) return(true);
    }}
    return(false);
}}

// Frame delay can be stored in whole frames. Multiplying back by the inverse
// cannot recover a rounded value. Save the actual before/after pair per owner
// and unit type, once per Rush, never on a refresh.
void cbaSpeedFrameDelay(int owner = 0, int unit = -1, int slot = 0,
                        bool enabled = false, float factor = 1.0) {{
    if (gRaSpeedDelays < 0) return;
    int index = 2 * ((owner - 1) * {len(roster)} + slot);
    float current = xsGetObjectAttribute(owner, unit, cAttackDelay);
    if (enabled) {{
        xsArraySetFloat(gRaSpeedDelays, index, current);
        if (current <= 0.0) return;
        // DE converts the multiplier to an integer *before* multiplying
        // frame delays. A fractional multiplier erased the entire wind-up.
        // Round a positive whole-frame wind-up up to preserve its cue.
        float adjusted = current * factor;
        if (current >= 1.0) adjusted = xsCeilToInt(adjusted);
        xsEffectAmount(cSetAttribute, unit, cAttackDelay, adjusted, owner);
        xsArraySetFloat(gRaSpeedDelays, index + 1, xsGetObjectAttribute(owner, unit, cAttackDelay));
        return;
    }}
    float original = xsArrayGetFloat(gRaSpeedDelays, index);
    if (original <= 0.0 || current < 0.0) return;
    float boosted = xsArrayGetFloat(gRaSpeedDelays, index + 1);
    // Preserve an intervening multiplier. A delay rounded down to zero has
    // no ratio, so restore its saved value directly.
    if (boosted > 0.0 && current != boosted) original = original * (current / boosted);
    xsEffectAmount(cSetAttribute, unit, cAttackDelay, original, owner);
}}

// DE gives individually upgraded units a private copy of their attributes.
// Mirror only the Rush fields. Existing HP, attack, range and wounds belong
// to that specific hero. Re-scan on expiry to include births during Rush.
void cbaSpeedCopyField(int owner = 0, int ref = -1, int unit = -1, int attr = 0) {{
    float target = xsGetObjectAttribute(owner, unit, attr);
    if (target < 0.0) return;
    if (xsGetUnitAttribute(ref, attr, -1) == target) return;
    xsEffectAmount(cSetUnitAttribute, ref, attr, target, owner);
}}

void cbaSpeedSyncIndividuals(int owner = 0) {{
    if (gRaSpeedRefs < 0) gRaSpeedRefs = xsArrayCreateInt(0, -1, "raSpeedRefs");
    gRaSpeedRefs = xsGetPlayerUnitIds(owner, -1, gRaSpeedRefs);
    for (cursor = 0; < xsArrayGetSize(gRaSpeedRefs)) {{
        int ref = xsArrayGetInt(gRaSpeedRefs, cursor);
        if (xsDoesUnitExist(ref) == false) continue;
        if (xsGetUnitOwner(ref) != owner || xsGetUnitHitpoints(ref) <= 0) continue;
        int unit = xsGetUnitObjectId(ref);
        if (unit != 731 && unit != 279 && unit != 542) continue;
        cbaSpeedCopyField(owner, ref, unit, cMovementSpeed);
        cbaSpeedCopyField(owner, ref, unit, cAttackReloadTime);
        cbaSpeedCopyField(owner, ref, unit, cAttackDelay);
    }}
}}

void cbaSpeedSetOwner(int owner = 0, bool enabled = false) {{
    float movement = {1.0 / speed:.12g};
    float reload = {fire_rate:.12g};
    if (enabled) {{
        movement = {speed:.12g};
        reload = {1.0 / fire_rate:.12g};
    }}
{chr(10).join(effects)}
    cbaSpeedSyncIndividuals(owner);
}}

void cbaSpeedTick() {{
    if (gRaSpeedSeenLoss < 0) return;
    int now = xsGetGameTime();
    bool bothTeamsAlive = cbaSpeedTeamHasSurvivor(1) && cbaSpeedTeamHasSurvivor(2);
    // Observe losses throughout warm-up so early departures never pay out later.
    // Closed slots never entered persistent occupancy and cannot start a rush.
    for (color = 1; <= 8) {{
        if (xsTriggerVariable({occupied_base} + color - 1) == 1 &&
            xsTriggerVariable({eliminated_base} + color - 1) == 1 &&
            xsArrayGetInt(gRaSpeedSeenLoss, color) == 0) {{
            xsArraySetInt(gRaSpeedSeenLoss, color, 1);
            int team = cbaSpeedTeam(color);
            if (now >= {settings['delay_seconds']} && bothTeamsAlive) {{
                // Extend the deadline only: another loss does not reapply the bonus.
                int deadline = now + {settings['duration_seconds']};
                int previousDeadline = xsArrayGetInt(gRaSpeedUntil, team);
                if (previousDeadline != deadline) {{
                    xsArraySetInt(gRaSpeedUntil, team, deadline);
                    string status = " rush started: ";
                    if (previousDeadline > now) status = " rush refreshed: ";
                    xsChatData(cbaSpeedTeamName(team) + status + "{announcement}");
                }}
            }}
        }}
    }}
    for (team = 1; <= 2) {{
        int teamDeadline = xsArrayGetInt(gRaSpeedUntil, team);
        if (bothTeamsAlive == false) {{
            teamDeadline = 0;
        }} else if (teamDeadline > 0 && now >= teamDeadline) {{
            xsChatData(cbaSpeedTeamName(team) + " rush ended.");
            teamDeadline = 0;
        }}
        xsArraySetInt(gRaSpeedUntil, team, teamDeadline);
        int remaining = teamDeadline - now;
        if (remaining < 0) remaining = 0;
        xsSetTriggerVariable({countdown_base} + team - 1, remaining);
    }}
    // Resolve colors through RA's XS identity tokens. Never pass native selectors
    // to xsEffectAmount, and mutate each resolved owner at most once per transition.
    for (owner = 1; <= 8) {{
        bool wanted = false;
        for (color = 1; <= 8) {{
            if (cbaSpeedColorAlive(color) && cbaWorldPlayerForColor(color) == owner &&
                now < xsArrayGetInt(gRaSpeedUntil, cbaSpeedTeam(color))) wanted = true;
        }}
        int applied = xsArrayGetInt(gRaSpeedApplied, owner);
        int target = 0;
        if (wanted) target = 1;
        if (target != applied && xsGetPlayerInGame(owner)) {{
            cbaSpeedSetOwner(owner, wanted);
            xsArraySetInt(gRaSpeedApplied, owner, target);
        }}
    }}
}}
"""


def configure_speed_rush(ctx, unit_ids, shared):
    settings = load_settings(ctx.mode_dir)
    matches = [(index, source) for index, (label, source) in enumerate(ctx.xs_chunks)
               if label == "color-aware army spawning"]
    index, source = matches[0] if len(matches) == 1 else (-1, "")
    if index < 0 or source.count("void main() {") != 1:
        raise RuntimeError("Speed expects RA's single maintained XS runtime")
    for _label, chunk in ctx.xs_chunks:
        unit_ids.update(int(value) for value in re.findall(r"cbaCreateHeroBirth\(\d+, (\d+),", chunk))
    # Castle training bans cover the mounted line. A defeated Konnik continues
    # fighting as infantry (the DAT blood_unit_id), outside that trainable family.
    for rider, infantry in (
        (UnitInfo.KONNIK, UnitInfo.KONNIK_DISMOUNTED),
        (UnitInfo.ELITE_KONNIK, UnitInfo.ELITE_KONNIK_DISMOUNTED),
    ):
        if rider.ID in unit_ids:
            unit_ids.add(infantry.ID)
    unit_ids.update((UnitInfo.SCORPION.ID, UnitInfo.HEAVY_SCORPION.ID))
    unit_ids.update(unit.ID for unit in UnitInfo.vils())
    if UnitInfo.WAR_PENGUIN.ID in unit_ids or UnitInfo.SHEEP.ID in unit_ids or UnitInfo.KING.ID in unit_ids:
        raise RuntimeError("Speed roster must not include controllers")
    countdown_base = len(ctx.tm.variables)
    for team in (1, 2):
        ctx.tm.add_variable(f"speed_t{team}seconds", variable_id=countdown_base + team - 1)
        row = ctx.tm.add_trigger(
            f"Speed Rush HUD Team {team}", enabled=0, display_on_screen=1,
            description_order=9 - team, header=0, mute_objectives=1,
            description_stid=0, short_description_stid=0,
            short_description=f"Team {team} Rush  ·  <speed_t{team}seconds>s left",
        )
        row.new_condition.player_defeated(source_player=PlayerId.GAIA)
        show = ctx.tm.add_trigger(f"Show Speed Rush HUD Team {team}")
        hide = ctx.tm.add_trigger(f"Hide Speed Rush HUD Team {team}", enabled=0)
        for gate, other, active in ((show, hide, True), (hide, show, False)):
            gate.new_condition.variable_value(
                variable=countdown_base + team - 1, quantity=int(active),
                comparison=Comparison.LARGER_OR_EQUAL if active else Comparison.EQUAL,
            )
            if active:
                gate.new_effect.activate_trigger(trigger_id=row.trigger_id)
            else:
                gate.new_effect.deactivate_trigger(trigger_id=row.trigger_id)
            gate.new_effect.activate_trigger(trigger_id=other.trigger_id)
    shared._assert_variable_ids_are_contiguous(ctx)
    runtime = render_runtime(unit_ids, settings, occupied_base=shared.COLOR_OCCUPIED_VARIABLE_BASE,
                             eliminated_base=shared.COLOR_ELIMINATED_VARIABLE_BASE,
                             countdown_base=countdown_base)
    # Define helpers after RA's resolver and before main; allocate arrays in main.
    if source.count("void cbaCreateWave(") != 1:
        raise RuntimeError("Speed expects exactly one shared RA wave helper")
    source = source.replace("void cbaCreateWave(", runtime + "\nvoid cbaCreateWave(", 1)
    source = source.replace("void main() {", "void main() {\n    cbaSpeedInitialize();", 1)
    source += "\nrule cbaSpeedRush\n    active\n    minInterval 1\n{\n    cbaSpeedTick();\n}\n"
    ctx.xs_chunks[index] = ("color-aware army spawning", source)
    ctx.scenario.message_manager.instructions += (
        f"\r\rSPEED RUSH\rAfter {settings['delay_seconds']} seconds, "
        "losing a started teammate gives survivors "
        f"{settings['movement_multiplier']:g}x movement and "
        f"{settings['fire_rate_multiplier']:g}x attack rate "
        f"for {settings['duration_seconds']} seconds. Another loss refreshes the "
        "time without stacking. Closed slots and earlier departures give no rush. "
        "Rush boosts Castle armies (including dismounted Konniks), heroes, Scorpions and villagers "
        "in every work role. Manually trained support keeps its normal stats. "
        "Packed reward Trebuchets move faster. Their deployed siege rate stays at its usual pace. "
        "The countdown appears while a team has an active Rush."
    )
    ctx.log(f"Speed Rush roster: {len(unit_ids)} unit types; normal RA geometry/rules preserved")
