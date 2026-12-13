# Infantry changes in the private beta

The beta adds one melee armour to the Elite Karambit Warrior and reduces the Elite Teutonic Knight HP bonus from eight to four. The [62-army comparison](cba-team-comparison.md) put Teutons near the top of the frontal kill trade and Malay last in both mixed samples. The two changes preserve the original Castle timings, limits, team signals, Rush and [all 12 hero bands](cba-specialists.md).

| Mode | Control | Private beta | Host setting |
|---|---|---|---|
| RA Speed | v0.3.0 | v0.3.1 | Definitive Set with the selected version of the scenario |
| RAM | v0.14.0 | v0.14.1 | Select the matching scenario and Data Mod for each run |

The normal build and the new [Friends Guide 4 archive](../releases/player-guide/README.md) include the beta settings. Use the separate control builder below to reproduce the previous infantry values with the same AI. The older public RAM Data Mod and Friends Guide 3 remain separate.

## What to look for in the first fight

| Castle army | Control → trial | Unchanged | Example at starting stats |
|---|---|---|---|
| Malay Elite Karambit Warrior (1125) | 3 → 4 melee armour | 48 HP, 3 pierce armour, threshold 76, 6s waves | A Teutonic Knight deals 15 → 14. After three hits a Karambit has 3 → 6 HP left. A Longbow still deals 5. |
| Teuton Elite Teutonic Knight (554) | 118 → 114 HP | 9 melee armour, 3 pierce armour, threshold 68, 9s waves | An Elite Longbowman deals 5 per hit. It takes 23 hits instead of 24. |

Across the 62 Castle attackers, the number of primary hits to defeat a full-health unit changes for 18 attackers against Malay and 46 against Teutons. This comparison counts landed primary hits before later upgrades. Secondary shots, charge damage, healing and movement can change the result. The Leitis still ignores armour.

## What the simulations showed

The [comparison script](../modes/ram/frontline_review.py) changes one seat and holds allies and opponents fixed, even for duplicate civilizations. We tested 62 lineups with seed 1212, four living Castles per player and 35 seconds of fighting. Replacements stay at home. Six cases cover 60, 100 and 180 seconds of gathering, loose through packed formations, different amounts of room at the front and the observed body count and a half-slot sensitivity check for Karambits. Four Teuton settings and six Malay settings across two modes give 7,440 simulated fights.

The table shows the difference from that seat's control after gathering for **100 seconds**, using measured collision widths and mixed formations. The two modes use slightly different caps. Net kills means team kills minus team deaths. The health margin compares the fractions of starting HP left on each team. An enemy kill can bring an earlier hero unlock.

| Adjustment | Change in net kills | Health margin change | Change in enemy kills |
|---|---:|---:|---:|
| Malay gain one melee armour, RAM | +4.2 | +2.4 points | −2.3 |
| Malay gain one melee armour, Speed | +4.1 | +2.3 points | −2.3 |
| Malay get a five-second wave instead, RAM | +0.5 | +6.1 points | +4.7 |
| Malay get a five-second wave instead, Speed | +0.3 | +6.0 points | +4.9 |
| Teutons keep four of eight bonus HP, RAM | −1.3 | −0.9 points | +0.9 |
| Teutons keep four of eight bonus HP, Speed | −1.4 | −1.0 points | +0.9 |

Shortening the Malay timer brings more bodies into the fight and gives opponents more chances to reach their next hero. Armour helps existing Karambits survive without filling more slots. A ten-second Teuton timer cost 4.7 to 4.8 net kills at 100 seconds, yet made no difference at 60 seconds or after reaching the cap. Keeping the wave timing lets a slow allied push leave on schedule.

### A ranged matchup from a recording

A completed Speed v0.2.3 recording supplied only the starting lineup for a second comparison. Spanish, Maya, Khmer and Gurjaras faced Turks, Mongols, Burmese and Gurjaras. We tried each infantry variant in all eight seats, with three gathering times and three formation assumptions in both modes. These 720 additional simulations do not reconstruct the players' actual fight.

Even in this all-ranged lineup, the melee armour matters. A Chakram Thrower deals melee damage from range. Its primary hit on a Karambit falls from 3 to 2. After gathering for 100 seconds, the Malay change gained 1.9 net kills with loose formations, 3.6 in mixed groups and 5.5 in packed groups. Ordinary pierce hits stay unchanged. Kiting, pass-through contacts, delayed damage, hero play, Castle fire and terrain need a live check. None of these results estimates a win rate.

### Playing together and facing each other

For another 4,800 fights, both changes were active together in the trial. For each matchup the remaining 60 civilizations rotated once through every supporting position. One military point per player was reserved for a commander staying at home. The tests used 60, 100 and 180 seconds of gathering and repeated the last case at half a military point per Karambit. Dropping the last ally kept all four opposing armies in place. Rush applied only to the three survivors, with double movement and 1.8× attack rate for the full engagement.

Each count below is the number of lineups out of 60 with more kills than deaths after **100 seconds of gathering and 35 seconds of fighting**. In the last two rows the first named army is on the smaller team. The arrows compare identical lineups before and after the edits.

| Team being measured | Control → trial | Average net kill change |
|---|---:|---:|
| RAM 4v4, Malay and Teutons together | 37 → 37 | +1.4 |
| RAM 4v4, Malay facing Teutons | 0 → 1 | +3.6 |
| Speed 4v4, Malay and Teutons together | 37 → 37 | +1.3 |
| Speed 4v4, Malay facing Teutons | 0 → 1 | +3.6 |
| Speed 3v4 before Rush, together | 14 → 15 | +1.0 |
| Speed 3v4 during Rush, together | 50 → 49 | +1.2 |
| Speed 3v4 during Rush, Malay facing Teutons | 3 → 3 | +3.5 |
| Speed 3v4 during Rush, Teutons facing Malay | 60 → 60 | −2.2 |

The change helps Malay a little, but heavily armoured Teutons still dominate this frontal fight. The model counts every cheap Karambit death and lets a slow melee army keep contact. The real test is whether Teutons can reach moving targets while Malay can flank, protect ranged allies and contest the hill. Record objective control as well as kills.

**Timing an allied attack.** With four living Castles from a fresh timer, an unobstructed 40-soldier group takes 60 seconds for Malay and 90 for Teutons. From the [HOLD line](cba-armies.md#gathering-heroes-with-castle-troops) to the center, the mean straight-line distance is 53.75 tiles. At starting speeds of 1.20 and 0.88 tiles per game second, allow about 45 and 61 seconds of travel respectively. Let the Teutons leave first. Send the same-size Malay group about 16 seconds later and keep the surplus as a reserve. If both groups have Rush for the entire journey that gap is about 8 seconds. From road position 5 it falls to about 10 seconds normally or 5 during Rush. Gates, turns, mixed formations and congestion can change arrival times. The [arrival planner](cba-approaches.md) includes remaining Rush seconds and each route length.

## Private match checklist

1. Use a fresh lobby for each matching pair. Leave Full Tech Tree unchecked in the lobby. Keep the same allies, opponents, routes and upgrades. Play each side once.
2. Check the first wave and the next one. Both Malay players in a duplicate pick should have the same armour. Check Teuton HP before and after a save and reload and an age advance. Watch for bonuses applying twice.
3. Leave the Sheep on HOLD. With four Castles, room to spawn and the Penguin paused, gather 24 soldiers, then repeat with 40. Malay need six or ten waves at 6 seconds each. Teutons need six or ten waves at 9 seconds each. Set one departure time so the slower army can join.
4. Fight at a gate and repeat on open ground with the ranged player moving between volleys. Record military population, group sizes, departure time, both kill counters, the first hero unlock and who controls the lane or hill 35 seconds after contact. Repeat with heroes enabled.
5. Compare control and trial with sides reversed. Keep the Malay change only if it reduces early losses without making a surrounded enemy helpless. Check that the Teutons can still protect their ally across open ground. Consider the two changes independently.

The [opening comparison](cba-approaches.md) gives a specific gate and field check. Starting at maximum range, a Longbowman can fit four volleys before a Teutonic Knight reaches him at normal speed if he holds still. Allowing him twelve tiles to move between volleys raises the estimate to eleven. Count the actual volleys, record the room available and check whether the changed HP affects this approach differently from a gate fight.

## Reproduce locally

Use the project environment with the RAM data dependencies. The [trial settings](../modes/cba-frontline-trial.toml) specify the control versions, two unit IDs and expected HP bonuses. The control builder writes to a separate directory. It leaves installed game files and the friend bundle alone.

```powershell
python modes/ram/frontline_review.py --output dist/frontline-review.json
python -m modes.ram.frontline_trial --game-dir "C:\Program Files (x86)\Steam\steamapps\common\AoE2DE"
python -m aoe2modes audit "dist/frontline-trial/CBA Hero 4v4 RA Speed v0.3.0.aoe2scenario" --strict
python -m aoe2modes audit "dist/frontline-trial/CBA Hero 4v4 RAM v0.14.0.aoe2scenario" --strict
```

The Teuton startup grant changes from +8 to +4 HP. Malay retain +8 HP and receive one point of armour in damage class 4. Both changes apply to the actual civilization of each owner. The packaged RAM manifest records the same adjustments as the embedded script. See the [audit plan](ra-audit-plan.md) for the outstanding live checks.
