# RAM starting commanders

**RAM v0.14.1 is the current private beta.** Its Data Mod carries the commander changes tested in v0.13.2. Use the matching scenario and local Data Mod in Friends Guide 4. The earlier public RAM v0.13.0 and Friends Guide 3 use the previous commander definitions. Speed uses standard game data and its own starting Genghis Khan.

The [62-commander comparison](ram-commander-comparison.csv) lists each civilization's old and new values. The goal is to let players choose a civilization for its Castle army and team role. Picking an appearance should not grant a scouting or damage advantage.

## What changes at the start

| Property | Published v0.13.0 | Private v0.13.2 |
|---|---|---|
| First shot release | From 0 to 0.997 seconds, median 0.500 | From 0.483 to 0.520 seconds, median 0.497 |
| Sight | 52 commanders see 7 tiles, four see 8 and six see 9 | All see 7 |
| Target search radius | 4 to 9 tiles | 6 tiles |
| Ground collision radius | 31 use 0.20, 30 use 0.25 and Korea uses 0.45 | All use 0.25 |
| Combat ability flags | 13 commanders inherit nonzero flags | All cleared |
| Terrain access, garrison contribution and attack interruption | Vary by the model used | Taken from the original Khan |

The Armenian Bow Prince inherited the Composite Bowman's armour bypass. The game defines flag 1 as ignoring base melee and pierce armour in [Update 61321](https://www.ageofempires.com/news/age-of-empires-ii-definitive-edition-update-61321/). Nine other commanders carried flag 16, two carried 32 and one carried 96. Clearing those flags prevents unintended inheritance. Their effects on a single-shot commander have not been demonstrated in a live match.

Mongols and Tatars had a zero-frame release. Koreans and Lithuanians waited nearly a second. The new target is the previous median of half a second. The build chooses the nearest whole frame of each original attack animation, changing 54 of the 62 release frames. The table estimates release time from the [frame delay](https://ugc.aoe2.rocks/general/attributes/attributes/#41-frame-delay) multiplied by that animation's frame duration.

The release time ends when the projectile leaves. The original projectile graphics and travel speeds of 6, 7 or 7.5 tiles per second remain intact. At five tiles, a straight-line estimate including travel ranges from 1.16 to 1.33 seconds, down from 0.71 to 1.83. Movement, elevation and the game's simulation can affect contact time.

## What stays the same

Each starting commander has 300 HP, 25 pierce attack, 2 melee and 2 pierce armour, 5 range, 1.4 movement speed and a 2-second reload. Names, voices, animations and projectile IDs are preserved. The placed commander still gains 5 HP and 3 pierce attack every eight game seconds through 8:00. The [later hero tiers](cba-specialists.md) use different units and do not inherit that growth.

The v0.13.0 and v0.13.1 packages passed file-by-file checks against their 910-entry manifests. After removing custom object 2750 from each civilization and Gaia, the decoded datasets were byte-identical. The scenario bodies also matched after replacing the 11 version strings. The [Castle armies](cba-armies.md), hill rewards, rally controls and hero thresholds are unchanged. The written v0.13.1 scenario passed its strict audit with 6,557 triggers, 1,061 units, 233 variables and no errors or warnings.

The private v0.13.2 package keeps all 908 shared files from v0.13.1, including the commander DAT. Only info.json and the versioned scenario changed. The scenario adds a [private army report](../modes/ram/README.md) with 128 selection and release triggers. It passed strict audit with 6,685 triggers, 1,061 units and 233 variables. All 323,434 existing fields matched after accounting for the report and version.

## Reproduce the comparison

Install the project's `ram-data` extra. Run this from the project root with both local release archives. The check reads the packaged DAT files, verifies their reported hashes, checks the nine allowed changes in each commander definition and compares the remaining game data before writing the CSV.

```sh
python modes/ram/commander_review.py dist/ram-mod/RAM-v0.13.0-mixed-content.zip dist/ram-mod/RAM-v0.13.2-mixed-content.zip dist/verified-commander-comparison.csv
```

## Private match checks

1. Compare the Armenian Bow Prince and Robin Hood against equivalent armoured targets on level ground. Use equal growth ticks and upgrades. Record HP before and after a landed shot.
2. Compare Mongol, Tatar, Korean and Lithuanian commanders from rest and while moving. Look for premature releases, a projectile appearing after the animation ends, or an order that cancels an already launched shot. Check a firearm appearance as well.
3. Check first sight and first automatic engagement on an unobstructed approach. Move mixed groups through a gate, across each terrain transition and into a garrison. Listen for the correct selection voice.
4. Keep the original commander alive through 8:00 and check a save on either side of that time. Verify that later Khans keep their own tier bonuses. Swap sides with the same allies and repeat before drawing balance conclusions.
