"""Private hero unlock messages generated from the final RAM and Speed trigger graph."""

import tomllib

from aoe2modes.lib.cba_hero_tiers import hero_tiers, next_reward


def _messages(triggers):
    tiers = list(hero_tiers(triggers))
    for index, tier in enumerate(tiers):
        following = tiers[index + 1] if index + 1 < len(tiers) else None
        timers = [f"every {timer}s" for timer in tier.seconds]
        lower, name, bonus = tier.kills, tier.name, tier.bonus
        band = f"{lower:,}-{following.kills - 1:,}" if following else f"{lower:,}+"
        parts = [f"{name} {timers[0]}"] if len(timers) == 1 else [name, "One " + " and one ".join(timers)]
        if bonus:
            parts.append(bonus)
        guide = f"{band} | " + " | ".join(parts)
        if following:
            parts.append(f"{next_reward(tier, following)} at {following.kills:,}")
        yield lower, f"<YELLOW>{band} kills | " + " | ".join(parts), guide


def configure_hero_notices(ctx, *, ready, hero_base, occupied_base, eliminated_base):
    with (ctx.mode_dir / "mode.toml").open("rb") as stream:
        if not tomllib.load(stream)["specialist_balance"]["enabled"]:
            return
    messages = list(_messages(ctx.tm.triggers))
    tiers = "\n".join(f"    if (kills >= {tier}) return({tier});" for tier, _, _ in reversed(messages))
    notices = "\n".join(f'    if (tier == {tier}) xsChatData("{text}");' for tier, text, _ in messages)
    ctx.add_xs(f"""// CBA_HERO_NOTICES_BEGIN
int gCbaHeroAnnounced = -1;

int cbaHeroTier(float kills = 0.0) {{
{tiers}
    return(0);
}}

void cbaHeroMessage(int tier = 0) {{
{notices}
}}

void cbaHeroNotices() {{
    if (xsTriggerVariable({ready}) != 1) return;
    if (gCbaHeroAnnounced < 0) {{
        gCbaHeroAnnounced = xsArrayCreateInt(9, 0, "cbaHeroAnnounced");
    }}
    for (color = 1; <= 8) {{
        if (xsTriggerVariable({occupied_base} + color - 1) != 1) continue;
        if (xsTriggerVariable({eliminated_base} + color - 1) == 1) continue;
        int owner = cbaWorldPlayerForColor(color);
        if (owner < 1 || xsGetPlayerInGame(owner) == false) continue;
        int tier = cbaHeroTier(xsPlayerAttribute(owner, cAttributeKills));
        if (tier <= xsArrayGetInt(gCbaHeroAnnounced, color)) continue;
        // Every client records the same high-water mark, even for a multi-tier jump.
        // Only the final chat output depends on the local player.
        xsArraySetInt(gCbaHeroAnnounced, color, tier);
        if (owner == xsUnsyncGetLocalPlayerId()) {{
            cbaHeroMessage(tier);
            if (xsTriggerVariable({hero_base} + color - 1) == 0) {{
                xsChatData("<YELLOW>Heroes paused. Move your Penguin onto the road to resume.");
            }}
        }}
    }}
}}

rule cbaHeroUpdates
    active
    minInterval 1
{{
    cbaHeroNotices();
}}
// CBA_HERO_NOTICES_END
""", label="CBA personal hero milestones")
    # Replace the inherited name-only ladder in place. Keep the commander rules
    # separate from bonuses applied to newly produced heroes.
    before, marker, rest = ctx.message_manager.instructions.partition("HERO MILESTONES\r")
    _, commander, after = rest.partition("Your starting commander")
    if not marker or not commander:
        raise ValueError("Expected the shared hero ladder and starting commander instructions")
    guide = "\r".join(line for _, _, line in messages)
    ctx.message_manager.instructions = (
        before + marker + "Your kills unlock new heroes. Bonuses apply to new arrivals only. "
        "Keep the Penguin on the road and leave population space.\r"
        "0-199 | Starting commander only\r" + guide + "\r\r" + commander + after
    )
