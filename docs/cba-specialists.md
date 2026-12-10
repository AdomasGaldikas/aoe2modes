# RAM and Speed Rush: units outside the Castle waves

RAM 0.13.0 and Speed 0.2.0 share the following hero ladder. A player can assemble a few hero waves at home to reinforce an allied push. Kill thresholds belong to the individual player. Each timer is in game seconds and each hero birth needs a free population slot. The Penguin's OFF setting pauses production.

| Kills | Unit and object ID | Seconds per birth | Balance decision |
|---:|---|---:|---|
| 200 | Robin Hood 200 | 5 | First ranged support. Let a teammate screen him while he picks targets. |
| 400 | Theodoric the Goth 168 | 5 | Mobile melee follow-up. Keep his arrival rate equal to Robin's so the transition changes how the player fights. |
| 600 | Charles Martel 424 | 5 | Melee frontline for ranged allies. Keep the entire 600–799 band available. |
| 800 | Harald Hardrada 426 | 5 | Another melee reinforcement for the approach to a Castle. Keep his slot before the first Khan. |
| 1,000 | Genghis Khan 731 | 5 | Mobile bow support. Separately placed starting commanders keep their own instance growth. |
| 1,500 | Genghis Khan 731 | 3 | Improve replacement speed for the same unit. |
| 2,000 | Super Khan 731 | 5 | Each newborn gets +15 base pierce attack and +180 HP. A surviving hero wave is worth screening. |
| 2,501 | Veteran Khan 731 | 4 | +25 base pierce attack and +210 HP. Four per 16 seconds gives time to contest a rebuilding army. |
| 3,001 | Elite Khan 731 | 4 | +50 base pierce attack, +250 HP and 8 range. Ranged mass needs space and a screen. |
| 3,500 | Elite Khan 731 | 3 | Same stats, with a faster reinforcement stream. |
| 5,000 | Elite Khan 731 | 4 and 6 | Two pads, up to 25 newborns per game minute, previously 35. This still rewards the player who earns the final tier. |

The earlier serialized boosted Khan effects addressed damage class 0 (Wonder). Both candidates now explicitly target class 3 (base pierce). Earlier nominal attack values do not describe field damage against ordinary troops. The tuning file is [cba-specialists.toml](../modes/cba-specialists.toml).

## Starting commanders and rewards

- **RAM commanders.** The 62 definitions in the [commander catalog](../modes/ram/assets/leaders/catalog.json) are civilization-specific appearances of object 2750. Each has the same starting 300 HP, 25 pierce attack, 5 range, 2/2 armour, 2-second reload, and 1.4 movement speed. The catalog contains 40 bow, 18 crossbow and four firearm assignments. The common counter profile and single projectile are deliberate. Keep an archer, gunner or mounted visual from granting an extra army-level bonus just by choosing a civilization.
- **Speed commander.** Each color starts with one Genghis Khan 731. The original placed references in both modes gain +5 HP and +3 pierce attack every eight game seconds through minute eight. At most sixty ticks add +300 HP and +180 attack. Hiding a commander for half an hour formerly compounded this bonus indefinitely. Newborn Khan armies receive only their current tier's bonuses.
- **Builders.** One male and one female Villager per earned pair. Gathering and working definitions represent the same workers. Preserve delivery retries, the civilization-specific first-razing threshold and one further pair per razing. Builders let an ally turn a screen or flank into a defendable position. Check Speed movement both before and after assigning a construction job.
- **Scorpion Backup.** Six temporary Scorpions with +100 HP and +8 base pierce attack each. The King waits on its mark until the group fits. A partial group rolls back immediately and the one-use charge remains available. The 50-second clock starts on successful delivery. Expiry removes only the six recorded units, including a survivor that changed owner. Previously the effects added 10,000 HP to Scorpions in a whole area, multiplied the Wonder attack class and later removed every Scorpion belonging to the original player. Time the call to screen a retreat or support a massed push.
- **Speed center Trebuchet.** The inherited center reward can deliver a packed Trebuchet after 1,800 qualifying timer seconds, with a +200 HP effect. Manual training of both forms stays blocked. In Rush the packed unit moves faster while the deployed unit keeps its original siege cadence. RAM's hill replaces this reward with civilization reinforcements.
- **Controls.** Sheep sets the Castle army destination. War Penguin controls the hero stream. Skorpion King (King Sancho for P1) activates backup, and White King displays kills. The placed Siege Ram at each rear display is a razing marker. RAM's separate central Gaia ram indicates hill control. None of these display or controller roles warrants a combat buff.

## Player-trained support roster

The following review intersects the installed game's 62 civilization tech-tree files and two future-available-unit lists with the scenario's serialized starting building and unit bans. Some entries are conditional on an ally, age, technology or regional building. Native training-panel availability still needs in-game confirmation. Alternate Chronicles names sometimes share the same object ID. A name in this list is not a promise that every civilization can train it.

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
| Siege Workshop: Battering Ram 1258, Capped Ram 422, Siege Ram 548, Armored Elephant 1744, Siege Elephant 1746 | Keep a builder-funded route to breaking defended Castles. A melee escort should matter. The legacy future-available list also labels 320 as Siege Onager. The current tree's siege-onager definition is 588 and is explicitly banned. |
| Existing Castle: Elite Kipchak 1260, Cao Cao 1954, Liu Bei 1966, Sun Jian 1978, Guecha Warrior 2562 and Elite 2564, Kona 2566 and Elite 2568, Blackwood Archer 2579 and Elite 2581 | These are conditional secondary, ally or hero entries in the game's catalog. Preserve their native availability rules. Test Castle buttons under the relevant civilization and allied tech before treating them as freely repeatable reinforcements. |
| Macedonian Command Post: paired entries 2477–2483 | Catalog lists Ekdromos/Strategos, Slinger/Mercenary Archer, Axe Cavalry/Axeman, Immortal/War Chariot, Skirmisher Cavalry/Heavy Cavalry, Sannahya/Longbowman and Eastern Archer/Sickle Warrior. Treat these as conditional regional entries pending an actual command-post queue test. |

The ordinary Dock and Monastery were already prohibited. RAM and Speed now apply the same building restriction to the alternate Port (2172), Shipyard (2119) and Fortified Church (1806). This closes the catalog routes to transports, fleets and church-trained Monks on a land map with protected controller islands. It also keeps the rule consistent across colors and lobby civilization choices.

## Native playtest

Check one mixed team on each side, followed by the same teams with sides swapped. Record first hero timing and the number of soldiers and heroes actually leaving base. Use a save on either side of 8:00 to verify the commander cutoff. At 2,000 and 3,001 kills, compare a fresh Khan's damage against an ordinary target with an older unmodified Khan. Verify backup expiry, a Speed reward Trebuchet during and after Rush, regional building restrictions, and save/load near each transition.
