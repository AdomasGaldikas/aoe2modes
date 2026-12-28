# CBA Hero 4v4 RA Speed v0.3.6

[Team balance across 62 civilizations](../../docs/cba-team-balance.md) · Goths now have a 72 military limit, ten-second waves and native Huskarl HP. On either team, two, three or four players choosing the same civilization add 1, 3 or 6 seconds to their own Castle intervals. The white King reports the adjusted time.

Spain can gather 60 Conquistadors, including Elites. The commander, heroes and support use only lobby space. The base interval is 11 seconds. Scorpion Backup calls six invincible Scorpions for 50 seconds. Their bolts can destroy a Castle in one hit.

- **Scorpion Backup** — Move the Backup King to the mark. Wait for your private prompt, then return that King to the snow within 12 game seconds. Let the prompt expire to cancel. A blocked landing or fewer than six free slots saves the call for a fresh attempt.
- **Builders** — Each new pair moves one tile to the two flags behind your Castles. Select your white King for the living builder count. Use Go to Idle Villager to cycle through available workers.
- **Rear passages** — Use the shortcuts between allied bases, even after a teammate falls. All troops can cross friendly Castle rows, including Trebuchets. The six shortcuts check for enemy intruders once a second and remove them. Attack through the arena.

The original commander gains 5 HP and 3 pierce attack every eight game seconds while alive. Later heroes keep their tier bonuses. Start a fresh match for this change.

Use the **Definitive Set** and v0.3.6 scenario with Full Tech Tree unchecked.
Choose the default AI for [computer players](../../docs/cba-computer-players.md).
They gather several waves, push towards enemy Castles, defend teammates
and build only at home. Rush shortens their wait before the next counterattack.

Select the white King labelled **P# Kills** near your base for a private
update. The first line shows HOLD or your route, surviving Castles, wave
interval, military count and the next wave or reason for a delay. The
second shows your kills, hero production and progress to the next age and hero.
Deselect for three seconds before checking again. Your Backup King remains separate.

If a wave is at least six game seconds overdue because the army or lobby
is full, a private reminder appears once per match. In Spain, the white King reports regular and Elite Conquistadors together.
For other civilizations, heroes and support share the military limit. Move the
Penguin onto snow to pause new heroes while gathering troops. Put it back
on the road to resume. See the [group planning examples](../../docs/cba-armies.md#planning-a-mixed-army).

When your kills unlock a hero tier, a private message shows its kill range,
hero, spawn interval, bonuses and next unlock. If one fight skips several
tiers you see only the highest one reached. If hero production is off, you
also get a reminder to move your Penguin.
The in-game **Hero Milestones** guide lists the [starting commander and all
eleven unlocks](../../docs/cba-specialists.md).
Bonuses apply to new heroes. Move your Penguin onto the road and leave room
under the population limit to receive them.

Double-click a male or female villager to select your villagers together on
screen. Idle villagers, builders, repairers and other working villagers share
one group. Military units and heroes still select by exact unit type.

The [offline guide](../../releases/player-guide/README.md) includes the
matching printable tier sheet. Share the same build with your team and
start a fresh match. [Subscribe to RA Speed v0.3.6](https://www.ageofempires.com/mods/details/605143/)
for the scenario. Choose **Definitive Set** in the lobby. The Scorpion Backup
horn and volley belong to RAM.

Castle armies begin on HOLD. The Penguin starts on road position 3. To gather
heroes with the troops by your Castles, move the Penguin to the first road
position and leave the Sheep on HOLD. The [slider guide](../../docs/cba-armies.md#gathering-heroes-with-castle-troops)
shows where each setting sends new arrivals. Your opening message shows
the wave interval and military threshold for your civilization.

After 15 game minutes, losing a teammate can give the remaining players five
game minutes of 2× movement and 1.8× attack rate to rebuild and counterattack.
Active Rush countdowns appear in Objectives. The map uses its own
[62-civilization Castle balance](../../docs/cba-armies.md)
and a revised [hero and support roster](../../docs/cba-specialists.md).

In v0.2.4, dismounted Konniks keep the Rush bonus on their own infantry stats.
The change covers both ordinary and Elite forms. Queued support keeps its
regular movement and attack timing. The [offline field guide](../../releases/player-guide/README.md)
lets you compare gathering times with up to three allies. Set a game clock,
route lengths and remaining Rush seconds to [arrive together](../../docs/cba-approaches.md).
Choose an enemy to compare volleys when standing still and moving back.

The [infantry comparison](../../docs/cba-frontline-trial.md) explains the
Malay armour and Teuton HP changes. Castle timers, hero tiers and Rush stay the same.
The [team comparison](../../docs/cba-team-comparison.md) covers all 62 armies.

The new Rush code saves attack delays and restores them after the boost.
It also checks heroes already on the field and new arrivals that have a
personal bonus. A refresh extends the timer without stacking bonuses.
See the [private runs](../../docs/cba-live-checks.md) for the checks on
boosted stats. Save and reload across the boundary still needs a check.

## RA Speed v0.1.5 playtest

The match announces when each team's Speed Rush starts, refreshes or ends.
The Objectives countdown gives the remaining game seconds. The existing
15-minute unlock, five-minute duration, and movement/attack bonuses are
the v0.1.4 balance baseline for playtesting.

The current hero ladder starts at 200 kills. Archer of the Eyes and Subotai are
removed; Harald Hardrada unlocks at 800 kills (every five seconds). Charles Martel
continues through 799 kills. Normal and Speed share this eleven-tier progression.

This candidate removes the startup/recurring Unit Limit zero-write after a
reported `33/0` population display. A fresh match must confirm the displayed
capacity and lobby-cap enforcement; this is a code correction, not engine proof.

Builder rewards now retain undelivered pairs after creation failure, retry only
the missing builder, and announce completion only after both births succeed.

In v0.1.5 and v0.2.0 exact-type selection also split villagers by sex and job.
Speed v0.2.1 restores shared villager selection.

The shared v0.1.4 source also removes the in-game population chooser island,
King, signs and script-selected limit. Population is chosen in the lobby for
all players. Native lobby-cap enforcement and spawning at different limits still
need a fresh DE test; the source does not overwrite free housing or zero the Unit Limit resource.

An independent Speed candidate built from the maintained normal RA
map and rules. It does not import Zalabatta's scenario or trigger graph. Normal RA
remains `evolution_alpha`; this mode is `ra_speed` with a separate filename/version.

In v0.1.5, after 15 minutes, losing a teammate who actually started the match gave the
survivors on that team 2x movement and 3x attack rate for five minutes. Speed v0.2.0
and later use 1.8x attack rate. Another
teammate loss refreshes the deadline, without stacking the bonuses. Early departures
are consumed during warm-up; they do not produce a delayed boost. Closed slots never
count as losses. Both teams have independent deadlines and compact HUD countdowns.

Castle armies, all shared RA Hero tiers, Scorpions and builder types are included.
The Rush boost leaves controllers, buildings, spawn timers, population rules,
hero thresholds, birth orders, route guards and backup timing alone. Reload time and attack delay are shortened together. Attribute changes
happen only on transitions, with reciprocal restoration on expiry. Player mutations
use RA's XS identity tokens, rather than native color selectors.

`build.py` calls the shared RA builder. Hero config comes from normal RA, so its
future roster fixes automatically reach both modes. Map/player config drift makes
the Speed build fail. The only extra trigger variables are the two countdowns;
the ordinary gameplay triggers and units are identical apart from mode-name text.

Tune the warm-up, duration and multipliers in `[speed_rush]` in `mode.toml`.

```bash
.venv/bin/python -m aoe2modes build evolution_alpha ra_speed
.venv/bin/python -m aoe2modes audit "dist/CBA Hero 4v4 RA Speed v0.1.4.aoe2scenario" --strict
.venv/bin/python -m pytest tests/test_ra_speed.py tests/test_evolution_alpha.py
```

The tests compile and execute the emitted XS state machine with independent
engine API stubs, including shuffled owners, closed slots, early and simultaneous
losses, independent teams, refreshes, expiry and repeated apply/remove cycles.
Serialized comparisons verify that normal RA geometry and gameplay are preserved.

Historical v0.1.0 validation on 2026-10-11: all 168 repository tests passed, including 10 Speed
checks; repository Ruff, embedded XS validation and strict serialized audits of
both candidates passed. Speed contains 4,445 triggers, 999 objects and 155 trigger
variables. Artifact SHA-256:
`670e127b426616964db34d8c72e98f9d3bcb4ca40ed2e1c4658af91f48e6808e`.

Live DE acceptance is pending: verify old and new armies/Heroes, individual Hero
modifications, upgrades during a rush, conversions, save/reload, full expiry and the
HUD countdowns in a fresh private match. Reciprocal factors preserve multiplicative
technology upgrades; additive changes during the window require an engine check.
The user requested keeping the current human match open, so it was not interrupted.
The user subsequently requested installing both candidates and delivering them
on GitHub. Those historical v0.1.0/v1.5 files are installed locally and available under
[`releases/ra-candidates`](../../releases/ra-candidates/). No Steam/AoE mod listing
was updated, and the fresh-game checks above remain pending.
