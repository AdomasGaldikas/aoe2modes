# RAM and Speed Rush: units outside the Castle waves

The private beta of RAM v0.14.7 and Speed v0.3.6 shares the following ladder. Both modes announce each unlock privately with the next kill target. A large jump shows just the highest tier reached. Gather a few waves at home to reinforce an allied push. Kill thresholds belong to the individual player. Each timer is in game seconds and each hero birth needs a free population slot. The Penguin's OFF setting pauses production.

The five hero types have the same base stats across all 62 civilization tables in the stock DAT. The numbers below include the tier bonus for a new arrival before other upgrades or modifiers. Melee and pierce indicate which armour resists the hit. Charles and Harald deal melee damage from several tiles away.

| Kills | Unit and object ID | Seconds per birth | Balance decision |
|---:|---|---:|---|
| 0–199 | Starting commander | Once, at start | 300 HP, 25 pierce attack, 5 range. In Speed this is Genghis Khan 731. Only the starting commander gains 5 HP and 3 pierce attack every 8 game seconds while alive. |
| 200–399 | Robin Hood 200 | 5 | 110 HP, 11 pierce attack, 5 range. Let a teammate screen him while he picks targets. |
| 400–599 | Theodoric the Goth 168 | 5 | 450 HP, 10 melee attack, close combat. His high HP lets him cover an allied ranged army. Give him time to reach the fight. |
| 600–799 | Charles Martel 424 | 5 | 180 HP, 13 melee attack, 6 range. Keep him behind the frontline to reach units with weak melee armour. |
| 800–999 | Harald Hardrada 426 | 5 | 150 HP, 13 melee attack, 5 range. He moves faster than Charles, making it easier to follow an allied flank. |
| 1,000–1,499 | Genghis Khan 731 | 5 | 300 HP, 25 pierce attack, 5 range. Mobile support for a coordinated push. |
| 1,500–1,999 | Genghis Khan 731 | 3 | Same stats. Up to 20 arrivals per game minute. |
| 2,000–2,500 | Super Khan 731 | 5 | 480 HP, 40 pierce attack, 5 range. Each gets +180 HP and +15 attack. Protect this wave while the slower replacement timer runs. |
| 2,501–3,000 | Veteran Khan 731 | 4 | 510 HP, 50 pierce attack, 5 range. Each gets +210 HP and +25 attack. |
| 3,001–3,499 | Elite Khan 731 | 4 | 550 HP, 75 pierce attack, 8 range. Each gets +250 HP and +50 attack. Use the extra reach behind a teammate's screen. |
| 3,500–4,999 | Elite Khan 731 | 3 | Same Elite stats. A faster stream rewards control of your route home. |
| 5,000+ | Dual Elite Khans 731 | 4 and 6 | Same Elite stats on both pads. Two independent streams produce up to 25 new heroes per game minute. |

The earlier serialized boosted Khan effects addressed damage class 0 (Wonder). Both candidates now explicitly target class 3 (base pierce). Earlier nominal attack values do not describe field damage against ordinary troops. The tuning file is [cba-specialists.toml](../modes/cba-specialists.toml).

## What changes when you gather heroes

The [hero matchup table](cba-hero-hits.csv) compares all eleven kill tiers against each of the 62 Castle units. A group starts at its current tier with an empty pad, fresh timers and enough lobby room. Each new hero lands one primary hit using base attack plus its tier bonus against the selected unit’s opening armour. Civilization-specific attack effects and technologies on the hero can change the in-game result. The total assumes enough targets to absorb the damage. It excludes the starting commander, earlier heroes, blocked pads, movement, misses, reload time, excess damage on a dying target and later upgrades. Melee units still need to reach the fight.

The last three columns count the Castle targets for which the group's first hits are higher, equal or lower than at the previous tier. The HP column sums starting health for the newly gathered heroes only.

| Personal kills | Arrivals in 60s | Group HP | Higher | Equal | Lower |
|---:|---:|---:|---:|---:|---:|
| 200 | 12 | 1,320 | - | - | - |
| 400 | 12 | 5,400 | 19 | 5 | 38 |
| 600 | 12 | 2,160 | 62 | 0 | 0 |
| 800 | 12 | 1,800 | 0 | 62 | 0 |
| 1,000 | 12 | 3,600 | 62 | 0 | 0 |
| 1,500 | 20 | 6,000 | 62 | 0 | 0 |
| 2,000 | 12 | 5,760 | 34 | 0 | 28 |
| 2,501 | 15 | 7,650 | 62 | 0 | 0 |
| 3,001 | 15 | 8,250 | 62 | 0 | 0 |
| 3,500 | 20 | 11,000 | 62 | 0 | 0 |
| 5,000 | 25 | 13,750 | 62 | 0 | 0 |

**At 400**, Theodoric brings over four times as much new HP as Robin Hood. The first hit can fall against lightly armoured targets. Let these heroes cover a teammate's ranged army. **At 800**, Harald hits the same targets for the same damage as Charles. He trades 30 HP and one tile of range for greater movement speed and armour. Keep the existing Charles group behind him.

**At 2,000**, an individual Super Khan adds 180 HP and 15 pierce attack. In a full minute, you can receive twelve Super Khans at the new tier or twenty regular Khans at the previous one. Heroes already on the field stay as they were. Their combined first hits rise from 320 to 372 against Elite Huskarls and fall from 460 to 456 against Elite Longbowmen. With only 19 slots available specifically for new heroes, the Super Khans lead on all 62 targets. Both Khan types cost one lobby slot each. Fewer new heroes keep military and lobby space available for later Castle waves.

For mixed groups, start with a commander, four Castles, no support and no casualties. Compare the same civilization at the 1,500 and 2,000 tiers, counting all newly created Castle soldiers and heroes. The first-hit calculation uses all 62 attacking civilizations against all 62 Castle targets. Each run contains 3,844 pairs. The ranges span both same-tick birth orders and both Karambit military costs.

| Mode and gathering time | Armies fitting more Castle soldiers at 2,000 | Pairs with a higher first-hit total at 2,000 |
|---|---:|---:|
| Speed, 60s | 3 | 2,162 |
| RAM, 60s | 1 | 2,136 |
| Speed, 100s | 48–53 | 3,579–3,666 |
| RAM, 100s | 47–51 | 3,550–3,636 |

Keep the current 2,000 threshold and timer for the team playtest. The short comparison alone would miss the effect of military limits during longer build-ups. For a useful live comparison, record both troop counts and the departure time, then swap sides using the same allies. Try an open lane and a crowded gate. The [army guide](cba-armies.md#planning-a-mixed-army) describes the controls and assumptions.

## Starting commanders and rewards

RAM v0.14.7 carries forward the [commander changes](ram-commander-balance.md) from private v0.13.2. The published v0.13.0 Data Mod still has several differences between commanders, including an armour-bypass flag on the Armenian commander. The hero ladder is the same.

- **RAM commanders.** The 62 definitions in the [commander catalog](../modes/ram/assets/leaders/catalog.json) are civilization-specific appearances of object 2750. Each has the same starting 300 HP, 25 pierce attack, 5 range, 2/2 armour, 2-second reload, and 1.4 movement speed. The catalog contains 40 bow, 18 crossbow and four firearm assignments. The common counter profile and single projectile are deliberate. Keep an archer, gunner or mounted visual from granting an extra army-level bonus just by choosing a civilization.
- **Speed commander.** Each color starts with one Genghis Khan 731. In both modes, each surviving starting commander gains +5 HP and +3 pierce attack every eight game seconds. Growth continues past eight minutes. Newborn Khan armies receive only their current tier's bonuses.
- **Builders.** Each earned pair consists of one male and one female Villager. Both take a single step beside the rear flags. The white King gives your living builder count. Use Go to Idle Villager to cycle through idle workers. Gathering and working definitions represent the same workers. The first reward depends on your civilization. Every later razing earns another pair. If a birth fails, only the missing villager retries. Builders let an ally turn a screen or flank into a defendable position. Check Speed movement both before and after assigning a construction job.
- **Scorpion Backup.** Move the Backup King to the mark. Wait for the private prompt, then move that same King back to the snow within 12 game seconds. Staying on the mark lets the prompt expire. Return to snow to reset it. A failed landing or fewer than six free population slots leaves the call available for another attempt. Once all six can appear, each gets full-health protection and 32,000 pierce attack for 50 seconds. A successful hit can destroy even a Castle. A missed or blocked projectile still does no damage. Invincible targets remain protected. Only the six Backup units are affected. The timer and defeat cleanup remove the group by unit reference.
- **Rear shortcuts.** Allies can move troops and siege between any friendly bases. Neither a closed slot nor an eliminated teammate changes access. The opposite team loses objects in the rear passages on a one-second check, including invincible units and foundations.
- **Speed center Trebuchet.** The inherited center reward can deliver a packed Trebuchet after 1,800 qualifying timer seconds, with a +200 HP effect. Manual training of both forms stays blocked. In Rush the packed unit moves faster while the deployed unit keeps its original siege cadence. RAM's hill replaces this reward with civilization reinforcements.
- **Controls.** Sheep sets the Castle army destination. War Penguin controls the hero stream. The island Backup King (King Sancho for P1) handles confirmation. The white King reports kills and cannot trigger Backup. Both betas show Castle timing, military count and progress toward the next age and hero when you select your white King. Deselect for three seconds before requesting a fresh report. The placed Siege Ram at each rear display is a razing marker. RAM's separate central Gaia ram indicates hill control. None of these display or controller roles warrants a combat buff.

## Player-trained support roster

The support comparison includes the [Sicilian bonus damage reduction](https://www.ageofempires.com/news/age-of-empires-ii-definitive-edition-update-153015/). Applying 40% resistance to the bonus left after armour changed seven estimates against the Elite Serjeant. Base melee and pierce damage still use their own armour values. Both comparison tables use the [new melee armour](cba-frontline-trial.md) and the opening Blacksmith grants for Castle defenders. The Teutonic Knight HP change affects survival and leaves damage per hit unchanged.

The [support roster and matchup table](cba-support-roster.csv) covers 97 combat definitions. The first 80 appear in the installed game's 62 civilization tech trees or two future-unit catalogs and have a matching production location in the stock DAT. The other 17 have a Macedonian Command Post training location in the DAT. They need a live availability check. Age, technology, civilization, team composition and regional buildings can all affect access. Alternate Chronicles names sometimes share the same object ID.

Both written scenarios apply the same 165 unit, 19 building and one technology restrictions to each of eight colors. The starting Castles still exist even though players cannot build new ones. Both modes block hand-training of all 62 Castle wave units. The 97 support definitions meet RAM's military class filter for the hill. None receive Speed's attack-rate boost.

Each target column estimates damage from one landed primary hit, matching the attacker's base attack classes against the target's recorded armour. A Halberdier scores 64 against a Persian War Elephant and 1 against an Elite Teutonic Knight. A Battering Ram scores 142 against an unupgraded Castle. Ask an ally to clear the spear line before sending elephants in, or to escort rams through the melee. Training time, reload, range, movement, additional projectiles, charging, modifiers and active control all matter beyond the first hit. The three summary columns cover Castle armies only. They exclude the building.

| Producer and eligible definitions reviewed | Tactical use and decision |
|---|---|
| Barracks: Militia 74, Man-at-Arms 75, Long Swordsman 77, Two-Handed Swordsman 473, Champion 567 | Retain the advancing melee line for players who want a mixed frontline. The same IDs include the Chronicles Levy, Maceman, Swordsman and Paragon labels. |
| Spearman 93, Pikeman 358, Halberdier 359 | Keep the accessible anti-mounted screen. Pike and halberd can also appear as Guardsman and Elite Guardsman. The regional Settlement can offer this line and Skirmishers. |
| Eagle Scout 751, Champi Scout 2550, Runner 2588, Warrior 2552, Elite Warrior 2554 | Keep regional raiding units and their distinct availability. Eagle Warrior and Elite Eagle are in the scenario ban list. |
| Condottiero 882, Flemish Militia 1699, Legionary 1793, Jian Swordsman 1974 | Preserve team, tech and regional access. A player's earned builders can unlock a second role in the army. |
| Hoplite 2110, Elite Hoplite 2111, Phalangite 2384, Elite Phalangite 2385 | Preserve a heavy formation for a teammate's archers to fight behind. |
| Fire Lancer 1901, Elite Fire Lancer 1903, Varangian Guard 2703, Elite Varangian Guard 2704 | Retain native combat abilities. Compare their actual massed fighting behind Castle armies before editing the DAT. |
| Archery Range: Archer 4, Crossbowman 24, Arbalester 492 | Retain the standard ranged support progression. Bowman, Laminated Bowman and Recurve Bowman are alternate labels. |
| Skirmisher 7, Elite Skirmisher 6, Imperial Skirmisher 1155, Genitour 1010, Elite Genitour 1012 | Keep the anti-ranged counters and the incentive to make use of allied units. |
| Hand Cannoneer 5, Slinger 185, Xianbei Raider 1952 | Preserve specialized support for armies whose Castle unit struggles against their opponent's formation. Gastraphetes shares ID 5. |
| Cavalry Archer 39, Heavy Cavalry Archer 474, Elephant Archer 873, Elite Elephant Archer 875, Mounted Crossbowman 2700, Heavy Mounted Crossbowman 2701 | Keep the mobile and durable ranged options distinct. Check their support value behind a teammate's melee line. |
| Stable: Scout Cavalry 448, Light Cavalry 546, Hussar 441, Winged Hussar 1707 | Keep fast units for flanking a retreating army or supporting a weak allied lane. |
| Knight 38, Cavalier 283, Paladin 569, Savar 1813, Xolotl Warrior 1570, Hei Guang Cavalry 1944 and Elite 1946 | Retain frontline cavalry and regional replacements. Knight, Cavalier and Paladin also appear as Lancer, Shock Cavalry and Imperial Cavalry. Xolotl availability depends on access to the appropriate stable. |
| Camel Scout 1755, Camel Rider 329, Heavy Camel Rider 330, Imperial Camel Rider 207 | Retain anti-mounted reinforcements for a team whose Castle units have poor cavalry trades. |
| Steppe Lancer 1370 and Elite 1372, Shrivamsha Rider 1751 and Elite 1753 | Standoff distance and anti-projectile behavior respectively give these mobile units different jobs. Keep those native mechanics. |
| Battle Elephant 1132 and Elite 1134, Sannahya 2390 and Elite 2391 | Heavy groups need escorts. Avoid raising their replacement rate through the Castle wave settings. |
| Siege Workshop: Battering Ram 1258, Capped Ram 422, Siege Ram 548, Armored Elephant 1744, Siege Elephant 1746 | Escort these units to defended Castles. The old future-unit list calls 320 a Siege Onager. It is a projectile in the installed dataset. Both maps explicitly ban the current Siege Onager 588. |
| Existing Castle: Elite Kipchak 1260, Cao Cao 1954, Liu Bei 1966, Sun Jian 1978, Guecha Warrior 2562 and Elite 2564, Kona 2566 and Elite 2568, Blackwood Archer 2579 and Elite 2581 | These are conditional secondary, ally or hero entries in the game's catalog. Preserve their native availability rules. Test Castle buttons under the relevant civilization and allied tech before treating them as freely repeatable reinforcements. |
| Macedonian Command Post, IDs 2459–2475 | The seven catalog choices 2477–2483 have 1 HP and no attack. The 17 combat definitions include the Rhomphaia Warrior, Peltast, Ekdromos, Strategos, Slinger, Mercenary Archer, Axe Cavalry, Axeman, both Immortal forms, War Chariot, Skirmisher Cavalry, Heavy Cavalry, Sannahya, Longbowman, Eastern Archer and Sickle Warrior. Verify the available pairings in a match before planning on them. |

The ordinary Dock and Monastery were already prohibited. RAM and Speed now apply the same building restriction to the alternate Port (2172), Shipyard (2119) and Fortified Church (1806). This closes the catalog routes to transports, fleets and church-trained Monks on a land map with protected controller islands. It also keeps the rule consistent across colors and lobby civilization choices.

## Late-game team test

In the [60-minute Speed v0.2.3 recording](cba-armies.md#larger-armies-in-speed-rush), 194 of 245 build orders requested Bombard Towers. The first tower order came just after minute 30. The three support queue IDs were Battering Ram (143 orders), Elephant Archer (86) and Battle Elephant (38). The recording shows requested base types. It cannot establish completed counts, final upgrades, survival or the outcome of a siege.

Against a stock Bombard Tower, the primary-hit estimate is 150 for a Battering Ram, 17 for a Battle Elephant and 1 for an Elephant Archer. An Elephant Archer can instead cover the escort. These estimates exclude upgrades, secondary effects and the time it takes to reach the tower.

Keep one teammate on siege escort, have another screen the defenders' reinforcements, and compare a third player's flank with a direct push. Swap sides with the same armies. Record how many rams reach the first tower, the time to open a route, the next hero tier earned by each side and the Castle losses before reinforcements arrive. Check whether the smaller team can escort its regular-speed support during Rush. One match is too little evidence for a tower cap or a blanket support buff.

## Forms that change during a fight

Speed v0.2.4 covers both dismounted Konniks, 1252 and 1253. In the stock DAT the mounted forms 1225 and 1227 point to these infantry definitions on defeat. The infantry keep their own base movement and attack timing with the same temporary Rush multipliers. Krepost training stays blocked. Both weapon forms of the Ratha and Immortal already receive Rush. The packed reward Trebuchet gets movement alone.

The support table counts trainable definitions. It excludes the two Flemish Militia forms 1663 and 1697 produced by converting villagers with Flemish Revolution. They use infantry stats and fall outside the villager Rush group. The Barracks unit 1699 has its own row. Check the conversion in a match before counting on that technology.

## Reproduce the comparison

Install the project's `ram-data` extra. Supply the stock DAT beside its `CivTechTrees` folder and the two written scenarios. The script checks the DAT hash, army IDs, per-color restrictions and military classes, then compares each combat definition to all 62 Castle armies and the Castle building.

```sh
python modes/ram/support_review.py "<DE>/resources/_common/dat/empires2_x2_p1.dat" "dist/CBA Hero 4v4 RAM v0.14.7.aoe2scenario" "dist/CBA Hero 4v4 RA Speed v0.3.6.aoe2scenario" docs/cba-support-roster.csv
python releases/player-guide/hero_balance.py "<DE>/resources/_common/dat/empires2_x2_p1.dat"
```

The hero check reads the two scenarios named in the installer. It verifies every color and player assignment, reads the five hero types from all 62 stock civilizations and writes `dist/cba-hero-hits.csv`. Compare it with the [reviewed table](cba-hero-hits.csv) before changing any tier.

The [offline player guide](../releases/player-guide/README.md) uses the same data and the hero ladder verified against both written scenarios.

## Native playtest

Check one mixed team on each side, followed by the same teams with sides swapped. Record first hero timing and the number of soldiers and heroes actually leaving base. Check the original commander at 8:00 and 8:08, then save and reload to verify continued growth. At 2,000 and 3,001 kills, compare a fresh Khan's damage against an ordinary target with an older unmodified Khan. Verify backup expiry, a Speed reward Trebuchet during and after Rush, regional building restrictions, and save/load near each transition.
