# RA logic and design audit

Started 2026-10-11 from GitHub main `c1aaba3` (RA v1.1).

Goal: audit the maintained RA source and serialized scenario, fix confirmed logic
and map-design defects, validate the changes, and push a reproducible candidate.
Automated checks cannot certify DE pathfinding or multiplayer scheduling.

## 2026-12-28 AoE Mods

Both existing Wiorius listings were updated in place. The Age of Empires
search returned these two results. The service labels both uploads version 1.2.
Players should match the scenario version in the title.

| Public listing | Uploaded archive | Bytes | Size on AoE | Contents |
| --- | --- | ---: | ---: | --- |
| [RAM v0.14.7](https://www.ageofempires.com/mods/details/605347/) | RAM-v0.14.7-mixed-content.zip | 117,051,333 | 111.63 MB | Scenario, Data Mod, sounds and speech |
| [RA Speed v0.3.6](https://www.ageofempires.com/mods/details/605143/) | RA-Speed-v0.3.6-scenario.zip | 131,129 | 128.06 KB | Scenario |

Keep [archive 551448](../modes/ram/publication.json) unlisted. It belongs to RAM
v0.13.0. Its subscribers need to opt into the current RAM listing separately.

[GitHub release](https://github.com/AdomasGaldikas/aoe2modes/releases/tag/ram-v0.14.7-speed-v0.3.6) · [SHA-256 checksums](https://github.com/AdomasGaldikas/aoe2modes/releases/download/ram-v0.14.7-speed-v0.3.6/SHA256SUMS)

The two local upload archives matched the release checksums. All ten GitHub
downloads were verified without signing in. The Windows copy test matched 912
game files. The offline suite passed 194 tests and skipped the symbolic link
test because the Windows account could not create links. A second PC still
needs to confirm the subscription download and in-game audio.

## 2026-12-28 RAM v0.14.7 Scorpion Backup audio

The eight v4 WAV files combine the original Piper player announcements with
a ducked horn and a staggered volley recorded for RAM using OpenAI Sound.
The generator reads the v3 dry masters. Run `python modes/ram/backup_mix.py`
to reproduce the deployed clips and their manifest without a speech model.
Only the completed v4 calls and byte-identical WEM aliases enter the mod.
All 64 successful owner mappings use the existing voice queue. Cooldowns
are based on each recording's duration. The Data Mod dataset matches v0.14.6.

The written map passed a strict audit with 1,061 objects and 5,490 triggers.
Original and decoded files were reviewed offline. A fresh match is still needed
to confirm in-game volume and playback on a second PC. Check two simultaneous
calls after a successful landing and ensure that a cancelled request stays quiet.

## 2026-12-28 Rear routes, builders and Scorpion Backup in RAM v0.14.6 and Speed v0.3.6

Removed 64 legacy Trebuchet kills around Castle rows. The guard now checks
the attacking color and its native selector against the independent XS owner
token. The protected endpoint can be closed or defeated. Only hostile objects
in the other side's three passages are removed on each one-second check.
Allegiance follows the map's fixed sides, P1–P4 and P5–P8.

The [serialized checks](../tests/cba_safety_checks.py) cover every tile of all
64 guard variants. With every gate, wall and building ignored, the cheapest
eight-direction route crosses 36 guarded tiles at each corner and 14 on each
bridge. Allies cross zero. The old row and column 24 gap scores zero in the
same check. With the 24 front gates shut and the 20 internal and side gates
open, each team has a separate 3,231-tile region. Both builder positions in
all four bases are connected without touching any friendly removal zone.
The compiled owner guard covers 512 color, native selector and XS player
combinations in each saved map. This tests terrain and trigger coverage. Native movement
and actual engine scheduling still need a fresh game.

Check that the Backup King can stand on the mark without firing. Walk back
to snow within 12 game seconds of the prompt, then check six arrivals and
50-second cleanup. Test a full population, a blocked pad and a late return.
Look for both new villagers beside the rear flags and try Go to Idle Villager.
The private report uses the [DE XS unit API](https://www.forgottenempires.net/age-of-empires-ii-definitive-edition/xs-scripting-in-age-of-empires-ii-definitive-edition)
to count living, owner-matched villagers including working roles. Confirm
the report and controls with shuffled slots, a vacant ally, an eliminated ally
and Rush active. Check AI retreats as enemies cross a gate.

## 2026-12-28 Team picks in RAM v0.14.5 and RA Speed v0.3.5

The [team comparison](cba-team-balance.md) covers 62 civilizations, 27 revised
profiles and the original 35. The field limit for Goths goes from 84 to 72,
the base interval from nine to ten seconds, and the four extra HP are removed.
Only players with an identical active ally receive extra time between Castle
waves. Two, three and four matching picks add one, three and six seconds.
Vacancies, opposite colors and eliminated allies do not contribute.

Offline checks exercise both sides, all colors, remapped owners, mixed teams,
blocked births, a teammate falling mid-wave and refresh of the King report.
Check actual player micro, pathfinding, native special attacks and the 3v4
comeback in fresh multiplayer matches when the game is available. The
simulation is especially sensitive to formation, cavalry flanks and kiting.

## 2026-12-27 Scorpion Backup and Spanish waves in RAM v0.14.4 and RA Speed v0.3.4

Spain now checks its own living Conquistadors (771) and Elite Conquistadors
(773) before each birth. They share 60 places. Commanders, heroes, support
and allies leave those places free. The lobby population limit still applies.
Four working Castles fill the group in 15 waves of 11 game seconds each.
The King report, wave hints and offline calculator use the same rule.

Only the six Scorpion Backup units get the [full-health floor](https://www.ageofempires.com/news/a-sneak-peek-at-new-content-coming-to-age-of-empires-ii-definitive-edition/)
and 32,000 pierce attack. The [packed attack value](https://ugc.aoe2.rocks/general/xs/tricks/)
uses an existing damage class, raised to 125 and doubled eight times. This
keeps the amount in each operation within one byte. A blocked pad preserves
the charge. The 50-second timer and elimination remove only the six saved IDs.

Both 144 by 144 maps passed the strict offline audit without errors or warnings.
RAM has 5,546 triggers and 1,061 placed objects. Speed has 3,829 triggers and
994 placed objects. Checks covered all eight seats, a full Spanish group,
mixed regular and Elite replacement, the lobby limit, Scorpion claims,
expiration, elimination and unaffected ordinary Scorpions. The portable
guide matched 12,096 simulations. RAM's DAT and 893 sound files match v0.14.3.
Damage tests use simulated engine calls. Live DE combat, pathfinding and
multiplayer timing remain unverified.

## 2026-12-26 Spanish reinforcements in RAM v0.14.3 and RA Speed v0.3.3

Spanish Castle waves now arrive every 11 game seconds, down from 12. The
military threshold rises from 52 to 56 in RAM and from 48 to 52 in Speed.
With four Castles, enough space and heroes paused, that gives 20 troops
at 60 seconds and 36 at 100 seconds, up from 32 at 100 seconds.
Twenty-four troops take 66 seconds instead of 72. Damage and HP are unchanged.

- [x] Build with embedded XS validation and audit both saved files in strict mode.
  RAM has 5,546 triggers and 1,061 objects. Speed has 3,829 triggers and 994
  objects. Both audits passed without errors or warnings.
- [x] Compare the decompressed files with the December 18 release. Only the
  version labels and two Spanish numbers changed. The RAM archive matches
  the previous 908 non-scenario, non-metadata files, including the DAT.
- [x] Inspect both 144 by 144 maps. All eight bases have 285 home tiles
  and open-gate routes to every opponent. Center distances are 44 or 45
  grid steps to the single center tile. These are grid estimates.
- [x] Exercise the serialized Spanish wave code at every second through 200,
  in all eight colors with one through four Castles. Check the military limit,
  insufficient population room and the loss of all original Castles.
- [x] Compare 12,096 spawn cases with the offline guide and check the
  [248 gathering plans](cba-gathering.csv). Only the four Spanish rows changed.
  The [Castle attack table](cba-castle-attacks.csv) changes for Spain alone.
- [ ] Live game checks were deferred. In fresh games verify movement through
  gates, regrouping with heroes, reinforcement after losses and a Speed Rush
  against a coordinated opponent.

## 2026-12-18 RAM v0.14.2 and RA Speed v0.3.2 commander growth

The old rule stopped growth at 480 game seconds. The original eight commanders
now keep their native eight-second timer for the whole game. A later Khan
does not inherit a dead commander's bonuses. Start a fresh match.

- [x] Build with embedded XS validation and run strict audits of both written scenarios. Both passed with zero warnings and zero errors.
- [x] Read back the native growth effects for each original unit. Each gets one HP and one base pierce addition. No trigger deactivates the loop. The expected unmodified values at 20:00 are 1,050 HP and 475 attack.
- [x] Check both installer payloads, all 910 RAM files and the two standalone scenarios. Only the scenario and metadata changed inside the RAM package. Verify the three payload checksums in Friends Guide 5.
- [ ] In a fresh match of each mode, compare maximum HP and pierce attack at 8:00 and 8:08. Expect 600 to 605 HP and 205 to 208 attack before upgrades. Check a later reinforcement separately.
- [ ] Save and reload after minute eight. Confirm growth continues and check long-match balance in multiplayer.

## 2026-12-13 RAM v0.14.1 and RA Speed v0.3.1 private beta

Use the new [installer](../releases/windows-setup/README.md) and the [computer player guide](cba-computer-players.md). This section supersedes the older test plans below. The multiplayer listings and the previous Friends Guide 3 ZIP have separate versions.

| Written scenario | Triggers | Units | Variables | SHA-256 |
|---|---:|---:|---:|---|
| RA Speed v0.3.1 | 3,829 | 994 | 155 | `d1b24e446e40cab26e931494576792e5ddba83d876d865b02ec3a5fd8fa06a5c` |
| RAM v0.14.1 | 5,546 | 1,061 | 233 | `5fa14d8a372086715f755b6628d4297bf0ecae68980b0c674112414ace9c2d40` |

- [x] Build both with embedded XS checks and read them back in strict mode. Both had zero errors and warnings. The full suite rebuilt both byte for byte. The eight default personalities and one set of tactics are embedded in each file. The regular maps have no private recording or injected milestone code.
- [x] Run the saved tactics with simulated game calls for all 256 human and computer seat combinations, reversed engine identities, and builders placed on allied land. Check ownership, lost Castles, group size, defence, Backup, assist requests, a second gate, commander retreat, construction, recruitment and research. Production drops from four to three to two to one to zero as original Castles fall.
- [x] Run the [whole roster](cba-team-comparison.md), [infantry](cba-frontline-trial.md) and [approach](cba-approaches.md) comparisons. The two changes use the observed opening upgrades. The private control pair is Speed v0.3.0 and RAM v0.14.0.
- [x] Verify all 910 files against the RAM mixed-content archive. Its SHA-256 is `a9a345754066b57b202ef13dc449b725502bcec1d2507af29a5e1d86a6edc6b8`. The DAT and 907 other files match private v0.13.2. The installed game dataset stays untouched.
- [x] Verify the [friends ZIP](../releases/player-guide/README.md) and its three payload hashes. The archive SHA-256 is `ef22734c807dcd00fb233c153f2b7c54102a77cb41f006b6af26990202833bfa`. Installing over the previous pair in a temporary profile retained all old files. A repeat install preserved all 1,825 files, including one unrelated scenario. The installer test also covered individual modes, cached metadata and conflicting files.
- [x] Check the bundled HTML offline. It matched 12,096 birth cases, 23,064 arrival plans, 62 defender and age profiles, all 12 hero bands, 682 hero comparisons, 3,844 Castle army matchups, 496 gathering examples and 6,111 support hits. Test 30 layouts and keep the printable tier sheet on one page.

A preflight build failed in DE at `tacPlan` when a boolean initializer included inline subtraction. The offline XS checker had accepted it. The corrected maps calculate the group size first and use separate conditions for regrouping. Both passed strict readback, the eight-seat runtime cases, and the installer check. Use the hashes above to identify the corrected copies.

The clean rebuild passed 362 tests with three skips. Two optional g++ checks for Naval and Royale also passed separately with Zig C++. This Windows account could not create the symbolic link needed for the remaining RAM packaging test. Ruff and the whitespace check passed. After both skirmishes we verified both installed scenarios and all 910 RAM files again, allowing the game's documented metadata update. SHA-256 for the unsigned Windows installer is `5e97f93e9bbef49af49023153b289040206d5b628e60531321bfc8f11adff34b`. See the [GitHub prerelease](https://github.com/AdomasGaldikas/aoe2modes/releases/tag/ram-v0.14.1-speed-v0.3.1) for downloads.

### One combined private session

The [earlier DE runs](cba-live-checks.md) cover hero and age jumps, mixed villager selection, Rush restoration, the 200 cap, gate parity, Backup, soldiers responding to human signals and home construction. We used the [two distributed scenarios](cba-live-checks.md#private-beta-session-on-the-distributed-maps) with the default AI and Full Tech Tree off. Both were fresh single-player skirmishes without test injections.

- [x] Speed loaded with the Definitive Set. A fresh Malay soldier had 48 HP and 4 melee armour. The white King reported the cap and next milestone. Two groups of 60 left home. Orange built all four production buildings inside its own base. The human exit started the first Rush. Purple kept fighting until its last Castle reached zero HP, starting the other team's Rush. Both timers remained legible until the first expired.
- [x] RAM loaded with the local v0.14.1 Data Mod. An Elite Teutonic Knight had 114 HP. The Teutonic Crossbow Captain, centre rewards and three signal prompts worked. P2 retained Backup while attacking with P4. P2 completed a Barracks and Siege Workshop and began an Archery Range in its own courtyard. The allied computers finished off a damaged Castle after P1's Knights died. The human ended the test before a last-Castle loss.
- [ ] Still open for a future session are save and reload across age and Rush boundaries, two-client checks for messages, audio and synchronisation, and paired human matches with the same rosters and sides swapped. The beta stays separate from the public versions.

## 2026-12-12 Private Speed v0.2.6 and RAM v0.13.3 infantry comparison

- [x] Keep both [trial builds](cba-frontline-trial.md) separate from normal
  RA, the installed scenarios and the friends installer. Check embedded XS
  and audit both saved scenarios in strict mode. Both had zero errors and
  warnings. Trigger, unit and variable counts match the controls below.
- [x] Compare the saved scenario headers and decompressed contents with
  Speed v0.2.5 and RAM v0.13.2. The only differences were the version labels,
  the XS string length, the Teuton HP grant and the Malay melee armour grant.
- [x] Build the trial RAM package again in a separate folder. The original
  external manifest described the control stats. Correct its generator,
  check the Teuton and Malay rows and verify that all other rows stayed
  unchanged. Both ZIPs were byte-identical. All 910 entries match their
  on-disk files and hashes. The 908 shared files from v0.13.2 include
  the Data Mod. Verify the Speed trial ZIP contains its exact scenario
  and info.json. Neither trial was installed or published.
- [x] Check the [Castle comparison](cba-team-comparison.md) in 11 sets of
  fixed lineups and five additional [gathering tests](cba-armies.md).
  Reproduce the same averages for 7,440 individual infantry trials and
  720 substitutions using the starting lineup of a completed Speed recording.
- [x] Compare the two edits together in 4,800 additional fights with
  allies and enemies held fixed. Exercise 4v4 in both modes and Speed
  3v4 before and during Rush. Include a living commander at home and both
  military costs at 180 seconds. See [the results](cba-frontline-trial.md#playing-together-and-facing-each-other).
- [x] Compare all 232 Castle and hero order destinations in the two Speed
  builds and the three RAM builds. Exercise every Sheep and Penguin pair
  for all colors in the saved scripts with simulated game calls. Check
  that changes affect only new arrivals and that Penguin 1 shares the
  [HOLD line](cba-armies.md#gathering-heroes-with-castle-troops).
- [x] Open the updated offline guide in an isolated browser. Check 12,096
  spawning cases, 12 hero bands, 682 hero matchups, 3,844 Castle matchups,
  496 wave plans, the team bonus cases, 6,111 support hits and 30 layouts.
  Verify the Guide 2 ZIP uses the same installer as the previous bundle.
  Upgrade a temporary profile and run again. All 912 prior files were
  preserved, only Speed v0.2.5 was added and all 910 RAM v0.13.0 files matched.
- [x] The repository and installer suite passed 347 tests with three
  skips. The two optional C++ tests that require g++ passed separately
  with Zig using the same freshly built scenarios. The Windows account
  lacks permission to create the symlink needed for the remaining case.
  The added paired-lineup test passed separately. Both ordinary control
  scenarios rebuilt byte for byte. Ruff and the whitespace check passed.
- [ ] Start fresh private games when available. Check each owner's first
  and subsequent births across colors, including duplicate picks and a
  save and reload. Expect 114 HP for Teutonic Knights, 48 HP and 2 melee
  armour for Karambits. Check later ages for a repeated bonus.
- [ ] Gather 24 and 40 on HOLD with the same allies, then swap sides.
  Compare a gate fight and moving archers on open ground. Check both
  military costs for Karambits and record the first enemy hero. Check
  for clumping at road positions 4 and 5 and hold a previous wave back.
  Confirm manual orders survive later births. Compare
  the same lineups before, during and after a three-player Speed Rush.
  Repeat the villager, white King, Penguin, hero and commander checks below.
  Keep the comparison private until the live checks pass.

## 2026-12-12 Speed v0.2.5 and private RAM v0.13.2

- [x] Build both maps with embedded XS checked. Strict audit found zero
  errors and warnings. Speed has 4,456 triggers, 994 units and 155 variables.
  RAM has 6,685 triggers, 1,061 units and 233 variables.
- [x] Compare with Speed v0.2.4 and RAM v0.13.1. After removing just the
  new report code, instructions, 128 native selection and release triggers
  and version changes, all 243,732 Speed and 323,434 RAM fields matched.
  All 910 RAM package entries matched their manifests. Its 908 unchanged
  files include the commander DAT. Recheck every commander against v0.13.0.
- [x] Execute the embedded white King code with reverse player identities
  and every color as the local player. Check an observer, a dead player,
  no surviving Castles, partial room, HOLD, routed troops, the Penguin,
  all eleven hero transitions, and two simultaneous six-second delays.
  Check that clients record identical state and show a single private hint.
- [x] Exercise each Castle group for all 62 civilizations, all colors and
  one to four living Castles. Verify the last partial wave, the first
  available slot after a stall and simultaneous hero and army births.
  Compare all 12,096 [guide cases](../releases/player-guide/README.md)
  and the 1,240 [army counts](cba-gathering.csv) with separate simulations.
  Compare both RAM versions across the same 3,024 timed formations.
- [x] Run the guide offline. Verify 12 hero rows with HP, damage and range,
  496 basic gathering times, room and timing warnings, the optional smaller
  team plan, 6,111 support estimates and 30 layouts from 320 to 1,440 pixels.
- [x] Extract the Windows friend ZIP, install over the previous friend
  bundle in a test profile and repeat. The first upgrade preserved 912 files
  and added only Speed. The second made no changes. Verify all 910 RAM
  v0.13.0 files. Add only Speed v0.2.5 to the closed game profile. Check
  the SHA-256 and all 1,838 earlier files for content and timestamp changes.
- [x] Verify all 3,072 hero triggers across the archived Speed v0.2.0,
  installed Speed v0.2.5, RAM v0.13.0 and private RAM v0.13.2. All four
  agree on bands, timers, spawn units and new hero stats. Check the
  two final pads are distinct for each owner and color. Confirm the
  earlier Speed file has neither the private messages nor the shared
  villager group. Check all 12 A4 rows against the guide in the ZIP.
- [x] Check all 682 [hero matchups](cba-hero-hits.csv) and their 60-second
  group totals independently. Test 60 and 100 seconds at the 2,000-kill
  transition, including both orders of simultaneous arrivals and both
  Karambit weights. Record the [results and limitations](cba-specialists.md#what-changes-when-you-gather-heroes).
- [x] A shared-library check caught unresolved template parameters under
  xs/lib. Move the CBA-only report template beside the mode settings,
  retaining the original check. Rebuild both scenarios from clean output
  directories and verify exact bytes against both ZIPs. The complete
  repository and installer rerun passed 332 checks, with three skips and
  no failures. The two optional g++ harnesses ran separately with Zig C++
  and passed. The Windows account could not create the symbolic link for
  the remaining package test. Ruff and the diff whitespace check passed.
- [ ] In a fresh private game, test full and sparse lobbies. Select your
  own white King, hold selection, then deselect and repeat. Select an ally's
  and an opponent's King. Check the two private lines, no leaks to other
  players and no Scorpion, Sheep, Penguin or team signal side effects.
- [ ] Compare the displayed interval, next wave, route and army count
  before and after losing a Castle. Fill military space and lobby space in
  separate matches. Verify one reminder at six seconds overdue, prompt
  recovery, no repeated alert and no desync across save/load. Check whether
  the military count charges a full or half point for each Karambit.
- [ ] Verify Rush worker grouping from both sexes and working roles,
  dismounted Konniks, changes at exact hero boundaries, bonus totals for
  new arrivals, the last two pads, RAM commander animations and team timing
  in the private builds. Keep the public RAM pair together until acceptance.

## 2026-12-12 RAM v0.13.1 private commander check

- [x] Compare all 62 [starting commanders](ram-commander-balance.md) and
  Gaia against the packaged v0.13.0 data. Verify the original DAT records
  and the scenario gameplay are unchanged. Check all 910 package entries,
  embedded XS and the written scenario. Keep the friends installer paired
  with the published v0.13.0 Data Mod.
- [ ] In a fresh private match with the matching v0.13.1 Data Mod, compare
  the Armenian commander's damage, release timing across animations, sight,
  targeting, formation movement, garrison behavior and selection audio.
  Check save and load across 8:00 and verify later Khans independently.

## 2026-12-12 RA Speed v0.2.4 dismounted Konniks and support coverage

- [x] Check the stock DAT links from 1225 to 1252 and from 1227 to 1253.
  Verify every written Castle wave ID against both scenarios and the current
  62-civilization data. Check both weapon forms of Ratha and Immortal, both
  Konnik lives and the exclusion of Krepost production and manual support.
- [x] Run the emitted Rush state machine with 164 attack-rate definitions
  per owner, including rounding, refresh, restoration and repeated bonuses.
  Embedded XS and the written strict audit passed. All 51 focused gameplay
  checks, 3 support tests and the temporary-profile installer test passed.
- [x] Verify the field guide offline across the eleven unlocks, 496 army
  timing cases, team composition changes, 6,111 hit estimates and 30 layouts.
- [x] Compare v0.2.4 against v0.2.3. All 243,732 fields matched after
  accounting for the version, Rush guide paragraph, two infantry effects
  and their extra frame-delay storage. Install from the friends ZIP over
  v0.2.3. All 912 prior files kept their original contents and timestamps.
- [x] Check a completed v0.2.3 recording offline. Its embedded script has
  27 shared worker definitions, eleven different tier messages and 162
  attack-delay entries. There were 238 multi-worker build orders out of
  245. A replay cannot identify the mouse gesture or the local chat display.
- [x] Verify the five hero types against all 62 base civilization tables.
  Charles and Harald deal melee-class damage at range. The [hero list](cba-specialists.md)
  gives the base stats and applies only the bonus for each new arrival.
- [x] Run the complete repository and installer checks (323 passed) and
  the five new offline report tests (five passed). Two optional Naval and
  Royale checks needed g++ and one Windows symlink test lacked permission.
  Ruff and the diff whitespace check passed. Both written scenarios passed
  strict audit with zero errors or warnings.
- [x] With the game closed, install only Speed v0.2.4 beside the older
  scenarios. Verify its hash and check 1,837 prior files for changes in
  content or timestamps. Keep RAM v0.13.0 and the mod settings intact.
- [ ] In a fresh private Speed game, dismount a Bulgarian Konnik during
  Rush. Compare movement and attack timing with another dismounted unit
  before Rush and after expiry. Repeat across a save and load.
- [ ] In both modes, confirm which regional support queues actually appear,
  including the Command Post. Check the pending villager, tier, countdown,
  population and save checks below against the newest build.

## 2026-12-12 RA Speed v0.2.3 attack timing

- [x] Check all 162 affected types in each of the 62 playable stock DAT
  tables. There are 67 nonzero frame delays. The old reciprocal calculation
  turned 10 into 5 and then 9 with a truncating attribute stub. This
  demonstrates a rounding risk, not which rounding rule live DE uses.
- [x] Execute the embedded code with fractional, truncating and nearest-frame
  storage. Check every owner, repeated windows, intervening changes and a
  refresh. The written scenario passed the strict audit. Check both installer
  paths, preserving the previous release.
- [ ] In DE, compare the same ranged type before Rush, while active, after
  expiry, and after reloading an active Rush save. Include a teammate loss
  that extends the timer and an owner with an intervening upgrade.

## 2026-12-12 RA Speed v0.2.2 personal hero notices

- [x] Derive a private announcement and an in-game reference for each of the
  eleven tiers from the final spawn rules. Validate the guide against all
  768 hero producers, including both pads at 5,000 kills.
- [x] Exercise every boundary, jumps, repeated checks, a paused Penguin,
  remapped owners, closed slots, defeated players and the observer path.
  All 17 Speed tests and the Windows upgrade test passed. Embedded XS and
  the strict audit passed. Excluding the guide, notice code and version,
  all 243,732 fields matched v0.2.1.
- [ ] Confirm in a fresh private game that the message is visible only to its
  recipient, that the long Elite line fits, and that a save and reload at
  2,500 kills gives a single Veteran message at 2,501. Check the full table
  in the game instructions and the paused reminder with the Penguin on snow.

## 2026-12-12 RA Speed v0.2.1 villager selection

- [x] Confirm the v0.2.0 replay initializes every unit type with exact-ID
  selection. Apply RAM's shared group to all 27 villager definitions in Speed
  after that initialization, including villagers earned later.
- [x] Execute the written initialization for all eight players. The strict audit
  passed, and all 243,732 compared fields matched v0.2.0 after accounting for
  version text and the new villager assignments. A scan of all 4,328 installed
  triggers found no later selection overrides in XS or native effects.
- [x] Verify the Windows upgrade from the v0.2.0 bundle in an isolated profile.
  It added only Speed v0.2.1, preserved RAM's game-generated `info.json` and
  stopped safely on changed files. The RAM v0.13.0 rebuild was byte-identical.
- [ ] In a fresh Speed v0.2.1 game, earn a builder pair. Double-click each
  villager in turn with both on screen. Repeat while one builds and the other
  repairs, then after another pair arrives. Check that nearby army units and
  heroes stay out of the group. Repeat during and after Speed Rush.

## 2026-10-26 RAM v0.11.2 audit and playtest release

The user asked to install and publish the audited candidate for their own test.
The earlier instruction to wait for native acceptance before publication is
superseded by that request; native acceptance remains open.

- [x] Correct Inca, Muisca and Mapuche special-leader population storage and
  verify the original Khan values across all 63 serialized player tables.
- [x] Reject stale or changed package output and check all 910 packaged files;
  retain the existing 893 sound files byte-for-byte.
- [x] 111 RAM tests, Ruff, embedded XS and strict written audit passed.
- [x] Install and enable the matching v0.11.2 Data Mod and scenario; preserve the
  previous subscribed folder and mod-status settings in a separate backup.
- [x] Publish v0.11.2 to the existing unlisted listing for user playtesting.
- [ ] User fresh-match acceptance of leader attack growth, voices and center
  rewards; multiplayer distribution and balance remain unverified.

## 2026-10-26 RAM v0.11.1 starting-leader attack growth

The user reports that v0.11.0 leaders still do not gain attack over time. The
previous simulated XS callbacks did not establish native behavior. This patch
restores native exact-reference Change Object Attack effects and explicitly
selects base pierce class 3 for all eight normalized ranged starting leaders.
The eight-second timer and eight +5 HP effects are preserved exactly.

- [x] Remove custom attack mutation callbacks and their simulated engine model.
- [x] Require eight native ADD +3 effects, explicit pierce class and the original
  starting references; retain separate selection and national names.
- [x] Finish tests, Ruff, embedded XS, strict artifact audit and package hashes:
  96 passed, strict audit 0/0, all 910 files verified; DAT and 893 audio files
  match v0.11.0.
- [ ] Fresh native match: displayed total attack increases at 8/16/24 game seconds
  while later spawned heroes remain unaffected. Observe multiple ranged actors.
- [x] Install the new v0.11.1 scenario while the game remains open at the user
  explicit request. Keep the loaded v0.11.0 Data Mod: its DAT is byte-identical.
- [ ] Update the existing unlisted listing after user native acceptance.

The user explicitly chose manual testing without closing the game. The new
scenario is installed atomically under its versioned name; no game input or
Data Mod reload is performed. The native-failure acceptance check remains open
until the user tests a fresh v0.11.1 match.

## 2026-10-24 RAM v0.11.0 whole-roster balance candidate

The user rejected limiting the balance pass to the reported problem civilizations.
The new candidate reviews team roles across all 62 and changes 57, including
modest new health increases for 26 ordinary armies and the retained Lithuanian
bonus. Native attack/armour classes,
weapons, movement, abilities, kill progression, center mechanics and growing
ranged starting leaders remain intact. Theoretical global four-Castle birth
frequency remains 95.25% of v0.10.0; health delivery proxy remains 97.68%.

- [x] Correct the comparison's missing Armenian pierce-armour bypass and retain
  explicit inventories of native auras, slows, damage/attack-speed growth and
  melee-blocking armour. Avoid interpreting encoded charge fields as raw DPS.
- [x] Give every civilization equal paired-lineup exposure, report separate
  1v1/2v2/4v4 results and health/kill-feed metrics, and exercise eight cap/contact/
  starting-field sensitivities. Keep mixed/unfavorable proxy results visible.
- [x] Preserve native population admission; resource40 military-cap weighting
  remains unverified, with body/population interpretations compared separately.
- [x] Complete tests, Ruff, embedded XS validation, strict written audit and
  full-package hash checks for the new version: 96 passed, strict audit 0/0,
  all 910 payload files verified; all 893 audio files and DAT match v0.10.0.
- [x] Inventory written-file native/class-wide stat scopes and all embedded XS
  stat writes: no native wave stat overwrite, exactly 27 guarded additive HP
  mutations, no wave HP SET/multiply overrides.
- [ ] User fresh-match balance/voice/leader acceptance, including early armies,
  later researched armies, hero transitions, center fights and mixed teams.

The user initially requested leaving the test package ready, then explicitly
requested a full update and closed DE. Version 0.11.0 is now installed as the
subscribed RAM entry (online ID 551448 preserved) with its matching scenario, and
published to the same unlisted listing at service revision 1.8. The existing
preview is retained; old installed files are backed up outside the mod scan.
Native gameplay acceptance remains open. The full target table and screening
limits are in `docs/ram-balance-v0.11.0.md`.

## 2026-10-24 RAM v0.10.0 candidate after live v0.9.0 feedback

The user reported missing Lithuanian speech, weak Lithuanian armies, and dominant
Spanish/Saracen armies. RAM v0.10.0 is a local test candidate; the user opted to
perform fresh-match testing. The existing public human lobby is left untouched.

- [x] Trace actual Lithuanian Castle births to Elite Leitis 1236 and inspect its
  installed selection Sound group; the unit ID was correctly bound in v0.9.0.
- [x] Cover selection and both legacy command-response slots, preserving Wwise
  fallbacks, weapon/death audio, original voice bytes and old resource aliases.
- [x] Require voice coverage of all 62 actual civilization Castle-wave IDs;
  retain explicit native-language fallbacks where no accepted custom voice exists.
- [x] Review all 62 civilization pacing decisions, with bounded changes and
  explicit user-reported Lithuanian/Spanish/Saracen corrections.
- [x] Use native bow/crossbow/firearm starting commanders for every civilization,
  with common starting combat profiles and separate double-click selection.
- [x] Preserve the original exact-reference eight-second +5 HP / +3 attack growth.
- [x] Run candidate tests, Ruff, embedded XS validation and written-file strict audit.
  89 distinct current cases covered (87 full-suite cases plus the final 20-case
  audio subset, including two newly added crew cases); strict audit 0/0.
- [ ] Fresh-match Lithuanian selection and command-response playback.
- [ ] Fresh-match all-leader ranged attacks, growth, selection, save/load and
  native animation, plus representative mixed-team balance tests.
- [ ] Second-client audio delivery and playback after the candidate is accepted.

Short extensionless filenames are a compatibility adjustment, not a proven cause
of the reported silence. Static Sound assignments and DAT readback do not prove
native playback or fair win rates. Publish only after the reported native failure
has been resolved by the user's fresh-match test.

## 2026-10-12 simplified hero ladder

RA v1.9 and Speed v0.1.4 remove the 100-kill Archer of the Eyes and 700-kill
Harald tiers. Charles Martel now covers 600–799 kills. Harald Hardrada replaces
Subotai at 800–999 kills, retaining the existing five-second interval. The first
Hero remains Robin Hood at 200 kills; all later Genghis tiers retain their
thresholds, buffs and spawn intervals. Both variants use the same eleven tiers.

The saved-file comparison removes exactly 128 owner/color tier triggers and
changes the 64 Charles upper bounds, 64 Harald births and embedded XS bundle.
Map/terrain, objects, players, options and variable IDs are preserved. Both XS
bundles validate, both strict audits have zero errors/warnings, and all embedded
calls resolve. Native identity exposure remains in ASC-053: this roster change
removes 256 native kill conditions without widening the identity sweep.

- RA v1.9 SHA-256: `d8c2e9df493985f2ce27cf68ce808d919da758e745bf077fe02ed2a53b404d26`.
- Speed v0.1.4 SHA-256: `9fb2bde591e966e860db961b02ea3ea7e7b519130697d08bdc2cec442926542e`.

Validation: 116 passed in 153.47s (0:02:33). Repository Ruff and `git diff --check`
passed. Both candidates were atomically copied into the game scenario folder and
the installed SHA-256 hashes match the audited files. Source is merged to main
and delivered to GitHub; no game UI actions are performed.

Fresh-match acceptance remains open: no Hero before 200 kills, Charles continues
through 799, Harald appears at 800, and neither retired Hero is created. The
human lobby stays open; public mod-listing updates still wait for outstanding
engine checks, including population and native owner selectors.

## 2026-10-12 reported zero population capacity

The user clarified the RA v1.6 HUD reads `33/0`. This reports nonzero used
population and zero displayed capacity. Inspection of the v1.6 written file
confirms all eight stored fallback caps are 200; its eight inherited startup
housing effects grant +195 free housing. The remaining XS writer is
`xsSetPlayerAttribute(worldPlayer, cAttributeUnitLimit, 0)` in combat refresh,
called from main and every two seconds. v1.7 preserved this code.

Resource 32 is documented as bonus population, so code evidence does not prove
this write causes the zero denominator. It is nevertheless an unwanted remaining
population override after the user's lobby-only requirement. RA v1.8 and Speed
v0.1.3 remove it and introduce no replacement fixed limit. The emitted scoring
body is executed three times for each runtime owner, preserving resources
4/11/32/62 while still producing correct combat scores. Remaining game acceptance
includes the displayed capacity, actual lobby cap, all-player/civilization parity
and automatic births. The current lobby is preserved and no UI test is run.

Validation: all 114 normal/Speed tests passed in 179.52 seconds; repository
Ruff and `git diff --check` passed. Both builds validated embedded XS and both
readback audits report zero errors/warnings. Compared with v1.7/v0.1.2, only
XS SCRIPT differs; all native triggers, map/terrain, objects, players, options,
variables and unrelated effect execution orders are preserved. Every script
call resolves. Both files were atomically installed and their hashes checked;
source is delivered on GitHub main. The public mod listing remains unchanged.

- RA v1.8 SHA-256: `020c80806b62becbffbb97ad56d64cc2799602f14077f4ea87c5543906d7009a`.
- Speed v0.1.3 SHA-256: `49804c7ae17da9f42cd72ab0812cbe2747a7f78410d790710999731d4e589bad`.

No claim is made that this proves the reported zero display is fixed in DE.
Existing matches/saves keep their embedded scripts; a new file must be selected
for a fresh match to exercise this correction.

## 2026-10-12 code-only full audit

The user requested preserving the four-human lobby and auditing code only.
No game input or live acceptance test is part of this audit. The source review
covers owner identity, start/closed-slot resolution, Castle spawning and defeat,
hero bands and buffs, builder entitlement, population admission, backup lifetime,
route guards, vote-kicks, selection initialization, and Speed activation/expiry.

Confirmed correction: serialized builder rewards consumed a pending pair and
announced creation unconditionally, even when one or both XS creates returned -1.
Normal v1.7 and Speed v0.1.2 track delivered halves per color, retain entitlement
until both births succeed, and retry only the missing half. Population admission
uses the cost of the undelivered half on a retry. The existing owner-resolved
builder acknowledgement emits the completion notice. No new trigger variables
or map objects are needed; the state arrays are initialized by embedded XS main.

The suspected extra-Hero pad mismatch was ruled out: unbuffed milestone templates
have no pad buff and allow shared births, while boosted Genghis tiers already
guard their own type. Their triggers are preserved. Owner-wide backup cleanup,
native owner selectors outside ASC-053's declared sweep, and lobby-cap enforcement
still have the engine limits described below; this audit does not certify them.

Plan:

1. Review shared normal/Speed code and replay serialized failure paths.
2. Correct confirmed builder entitlement loss and partial-delivery duplication.
3. Run all repository tests, embedded XS validation, strict artifact audits,
   callable binding checks, and full terrain/object/player preservation comparison.
4. Push source and install the tested candidates without interacting with the game.
5. Keep public listing updates gated on the outstanding fresh-engine acceptance.

Artifact validation passed: embedded XS validation on both builds; strict
readback audits with zero errors/warnings; every embedded callable resolved;
129 changed triggers per mode (64 builder rewards, 64 builder acknowledgements
and XS SCRIPT). Terrain, units, players, options, variables, display order and
unrelated effect execution orders exactly match v1.6/v0.1.1. Normal has 22,827
conditions and 15,563 effects; Speed has 22,829 conditions and 15,563 effects.

Candidate files:

- `dist/CBA Hero 4v4 RA v1.7.aoe2scenario` —
  `1161eb5bff67136386d13d022361b0bbfa2454980329242e4f31d8969ee8caa1`.
- `dist/CBA Hero 4v4 RA Speed v0.1.2.aoe2scenario` —
  `9d4bd7cfb5590c5393651060f98a785b00255400680a3d1c771c8f942ef33950`.

All 177 repository tests passed in 440.86 seconds, including the three new
serialized builder failure cases. Repository Ruff and `git diff --check` passed.
Both files were atomically installed into the verified active DE profile's
scenario directory and their SHA-256 values above rechecked after installation.
Older scenario files were preserved. No game input was sent and the human lobby
was kept open. The currently selected lobby scenario is not switched by copying
new files; select the new version for the next fresh lobby/match.

The correction and audit evidence are delivered as source on GitHub main.
The earlier downloadable candidate directory and public mod listing remain
unchanged pending the fresh-engine acceptance items below.

## Current to-do list

- [x] Apply exact-type double-click selection (Run Pattern 140 = 255) in the
  shared normal/Speed initialization, covering each runtime player's complete
  engine object table, including new and upgraded types.
- [ ] Check double-click selection in a fresh DE match with different Hero/army
  types mixed together and with renamed controllers nearby. Drag-box and explicit
  mixed control groups retain their standard engine behavior.

- [x] Use lowercase `p# | k | d | r | b` HUD headings at the same text size as
  player rows, instead of the large bold objective-header style. Numeric and active
  rows now explicitly disable header styling and use matching lowercase `p#` tags.
- [ ] Check heading and player-row column alignment in a fresh DE match, including
  multi-digit kills/deaths/razings and backup states `1`, `A`, and `0`. The native
  objectives font has proportional widths; lowercase text alone does not guarantee
  fixed-width columns.
- [x] Remove the north-island population chooser, King, four signs, labels,
  ownership transfer and 60-second lock/default from both modes. Remove the
  script-selected limit and repeated free-housing rewrites. Use the stock 200
  fallback, retain native free-housing admission and clear civilization bonuses.
- [ ] In fresh normal and Speed matches, choose different population limits in
  the lobby (including 25 and 500). Verify every player has the same effective
  maximum and automatic births stop there, resume after losses and retain full
  builder/backup batch admission. Resource 4 is free housing, not the lobby cap;
  XS creation bypass behavior and lobby override still need engine evidence.
- [ ] Resolve the reported load/startup and missing-spawn failures in a fresh
  match; verify occupied-player HUD rows appear as well as the headings.
- [x] Validate the v1.6 / Speed v0.1.1 source candidates with all 110 focused
  tests, Ruff, embedded XS validation and strict audits of both written files.
- [ ] Complete fresh-game acceptance for lobby population and the reported
  load/spawn/UI problems before publishing new scenario files. An active match
  with human players must not be interrupted for testing.

The completed v1.2 audit below is historical evidence, not acceptance of the
current candidate. Current engine checks remain open until actually observed.

2026-10-11 candidate checks: all 168 repository tests passed in 492.89 seconds,
including 98 normal RA checks and 10 Speed checks. Repository Ruff and
`git diff --check` passed. Both builds validated their embedded XS, and both
written files passed strict audit with zero errors/warnings. The Speed tests
execute the emitted state machine and compare the serialized normal/Speed map,
units, players and ordinary gameplay triggers. These results do not establish
live DE acceptance. The active human match was preserved.

Candidate files and SHA-256:

- `dist/CBA Hero 4v4 RA v1.5.aoe2scenario` —
  `c2f44b1d2b327f5f230afc02489d50eb910e74353d553a5999c15c9234f1024a`.
- `dist/CBA Hero 4v4 RA Speed v0.1.0.aoe2scenario` —
  `670e127b426616964db34d8c72e98f9d3bcb4ca40ed2e1c4658af91f48e6808e`.

On 2026-10-11 the user explicitly requested installing both candidates and
pushing both to GitHub. Both exact files were installed in the active DE profile's
scenario folder and their hashes verified. Downloadable copies and `SHA256SUMS`
are tracked under `releases/ra-candidates`; the source and files are delivered on
GitHub main. The open human match was preserved. No Steam/AoE mod listing was
updated. The lobby-population replacement and fresh-game acceptance items above
remain open; installation and GitHub delivery do not establish live acceptance.

## 2026-10-12 selector removal and unit selection source checks

Normal RA v1.6 and Speed v0.1.1 remove the in-game population island, King,
four signs, labels, ownership transfer, script-selected cap and timed lock.
Both also initialize exact-type double-click selection without changing unit
classes or military/civilian interface roles.

All 110 focused tests passed (98 normal and 12 Speed). Repository Ruff and
`git diff --check` passed. Both written scenarios validated embedded XS and
passed strict audits with zero errors/warnings. Normal has 4,442 triggers,
994 objects and 153 variables; Speed has 4,444 triggers, 994 objects and
155 variables. Comparison with the delivered v1.5 file confirms exactly
48 changed terrain tiles and five removed objects; all other terrain and
object values remain unchanged.

Local build files and SHA-256:

- `dist/CBA Hero 4v4 RA v1.6.aoe2scenario` —
  `9451991fc1fee7e5ee97af5d4e0a4c277fc4003adf5878aa42b7a774ffca2f70`.
- `dist/CBA Hero 4v4 RA Speed v0.1.1.aoe2scenario` —
  `e023dcc73552a601433fb1c1d49638413e759f77640ac5ed60c000d5214de4ee`.

At source delivery these files had not been installed or added to the downloadable
candidate directory or mod listing. On the later explicit quick-install request,
both exact v1.6/v0.1.1 files above were installed and their hashes verified.
The downloadable directory and public mod listing remained unchanged. The existing
human match was left open. Fresh DE acceptance of lobby cap override, XS birth
hard-cap enforcement, loading/spawning, double-click selection and the HUD
remains required. In particular, resource 4 is free housing; mocked headroom
tests do not prove consumption of the lobby maximum. The only unused diagnostic
scenario created for this check was removed from the game folder.

## Separate Speed candidate

- [x] Add `ra_speed` (CBA Hero 4v4: RA Speed v0.1.0) using the maintained normal
  RA builder, map and hero roster; keep the normal artifact independent.
- [x] Implement a 900-second warm-up and 300-second teammate-loss rush: 2x
  movement and 3x fire rate, with independent teams, refresh without stacking,
  no closed-slot/early-loss payout, and visible remaining seconds.
- [x] Finish automated parity/runtime tests, XS build and strict audit.
- [ ] Complete fresh DE acceptance before public publishing; the user's current
  human match remains open as requested. See `modes/ra_speed/README.md` for coverage.

## Plan and completion

1. **Done — identity and match resolution.** Reviewed the 145-variable allocation,
   Castle-owner detection, resource-10 XS ownership bridge, closed-slot admission,
   persistent occupancy, elimination, owner-only cleanup and victory gating.
2. **Done — production and progression.** Reviewed all 59 civilization tables,
   bound Castle references, wave timers and caps, Hero kill bands/OFF/caps/buffs,
   queued builder pairs, movement, center rewards, costs and training restrictions.
3. **Done — map and destructive safety.** Reviewed six allied links, enemy guard
   rectangles, permanent/deletable gate roles, wall-breach masks, wall caps,
   anti-Trebuchet zones, spawn footprints, isolated controllers and vote eligibility.
4. **Done — confirmed corrections and regressions.** Replaced area capture with
   exact-reference birth orders, suppressed empty/failed-wave pulses, corrected
   switch labels, and made the release audit strict. See the evidence below.
5. **Done — validation and delivery.** Build/XS lint, 150 repository tests,
   strict audit and map report passed. Clean v1.1 readback comparison passed.
   Source commit `c44e026` was pushed to GitHub main. The local game candidate
   was installed with its hash verified, and both checkouts were synchronized.

## Confirmed findings and fixes

| Finding | Before | Correction and evidence |
| --- | --- | --- |
| ASC-037: returning-pad order collision | 1,984 native area-based task effects could include an older army/Hero/builder when a new birth armed the pulse. A one-shot timer did not identify a newborn. | `birth_orders.py` uses the reference returned by `xsCreateUnit` with `xsTaskUnits`. All 704 Hero/builder create effects call embedded zero-argument wrappers; Castle waves use the same helper. Serialized runtime tests execute 5,632 wrapper/XS-owner combinations, with an old pad occupant present, and check only the newly returned reference is ordered. Old movement triggers retain bookkeeping resets but no task effects. |
| ASC-054: side-wall switches mislabeled | v1.1 named all twelve access gates as generic allied routes, including the eight Delete switches controlling wall breaches. | Four permanent gates retain the route label; eight switches say `Side-wall switch - DELETE opens walls`. The regression independently derives those eight references from the serialized breach conditions. |
| ASC-055: false wave movement pulse | `cbaCreateWave` armed movement even with no eligible Castle or when all creates failed. | A pulse requires at least one nonnegative creation reference. All eight colors, all sixteen survival masks and three invalid-Castle states are executed, including all-create-failure cases and exact ordered references. |
| ASC-056: release audit accepted warnings | `make check-ascendants` audited without `--strict`, despite the documented warning-free requirement. | The target now rejects warnings. The candidate independently passes a strict audit with zero errors/warnings. |

Hero/builder creators additionally wait for token 1001–1008 before calling the new
XS path. This prevents a delayed ownership bridge from consuming a reward while
its creation helper cannot resolve an owner. The old native kill/cap/age/pad/vote
conditions and native buff effects remain. Emitted dynamic coordinates use float-first
arithmetic (`0.5 + x`), and wrapper definitions follow their helpers in XS.

## Validation and preservation

- 150 repository tests passed; 90 RA tests cover the serialized scenario.
- XS lint and repository Ruff passed. The validator's new-API stub is not embedded.
- Strict audit: 3,968 triggers, 3,508 enabled, 3,959 conservatively reachable;
  18,978 conditions, 13,922 effects, 956 objects, 145 variables; zero errors/warnings.
- A clean build of GitHub v1.1 was compared field by field with v1.2. Terrain,
  map size, players, restrictions, options, objects, display order and variables
  match. All 1,410 changed triggers belong to the declared birth/movement/label/XS
  scope; unrelated effect execution orders match.
- Map report and PNG inspected: 10,776 land / 9,960 water tiles, flat elevation,
  103 regions with gates shut / 81 open. The 72 mirror-x terrain differences are
  unchanged entrance accents. Existing eight-orientation geometry regressions pass.
- Artifact: `dist/CBA Hero 4v4 RA v1.2.aoe2scenario`.
  SHA-256: `77699334ee3b2eb517ace105726531d92891a3ba0c4f8f8722250be79279ca0c`.

## Remaining engine acceptance and design choices

The new exact-reference API comes from
[DE update 185872](https://www.ageofempires.com/news/age-of-empires-ii-definitive-edition-update-185872/).
A new DE match must confirm immediate creation references, `xsTaskUnits` array
consumption, all newborn routes, native Hero buffs, both builder sexes, and manual
orders on returned pad occupants. No live gameplay test was run in this audit.

ASC-053 remains open: 3,499 player-scoped conditions still use native selectors.
The previous live match showed working tiers/upgrades and no spurious votes, so
widening that XS sweep without a diagnostic probe would be an unsupported change.
This audit preserves its declared inventory and the existing cleanup/victory model.

A resignation before the three-second owner latch needs a startup probe: current
liveness tests assume starting owners are observed before departure. Distinguishing
an already-departed participant from a closed slot whose Castles remain requires
engine evidence; treating every owned closed-slot Castle as a participant would
break the existing closed-slot contract. This is an acceptance gap, not a claim
that the timing has been reproduced in DE.

Population tables remain wave-admission thresholds, checked before a wave, rather
than per-unit hard ceilings. A final four-Castle batch can exceed that threshold.
Changing batch size or civilization balance is outside these confirmed corrections.
The terrain and reward timings are preserved.

The source delivery is [commit c44e026](https://github.com/AdomasGaldikas/aoe2modes/commit/c44e026).
The audit goal is complete within the source/automated-validation scope above;
the explicitly listed engine checks remain unverified.
