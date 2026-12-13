# Arriving as a team in RAM and Speed Rush

Pick a lane and a meeting point while your Castle waves gather. A player with a fast army can wait for more reinforcements at home or take a longer route to cut off a retreat. Keep the slow screen in front when you meet.

## One call for two speeds

In the [offline guide](../releases/player-guide/README.md) choose **Castle armies**, **Time a team push**, add an ally and tick **Arrive together**. Enter each route length and the remaining Rush seconds from Objectives. Leave the match clock empty for relative times. The guide offers a line you can copy. It never sends a message.

For example, four working Castles per player can produce 24 Teutonic Knights in 54 seconds and 24 Karambits in 36 seconds with fresh timers, no new heroes, a living commander and free space. Both start at home. The distance from [HOLD to the centre](cba-armies.md#gathering-heroes-with-castle-troops) is about 54 tiles before detours.

| Time on the Rush timer now | Teutons leave in | Malay leave in | Both there by | Gap if both leave at 0:54 |
|---|---:|---:|---:|---:|
| No Rush | 0:54 | 1:11 | 1:56 | 16s |
| 70 seconds | 0:54 | 1:02 | 1:40 | 16s |
| 300 seconds | 0:54 | 1:02 | 1:25 | 8s |

Each estimate uses the Castle unit’s starting speed. The planner credits double speed only during the part of each trip inside the remaining Rush window. It rounds the proposed meeting up to the next second, then finds the latest whole second each group can leave and still make it. A slower hero, blocked gate, formation change or hill detour can change the result. Send a scout and adjust the call. Castle wave timers themselves stay the same.

## How much does an open lane matter?

We compared 26 ranged Castle units with 36 close combat Castle units. In each of the 936 pairings, the shooter starts at maximum range and the pursuer runs towards it. The numbers below count possible volleys **per shooter before the pursuer reaches melee range**. We count a volley if its first projectile could arrive in time. An attack with several projectiles still counts once. Each pairing has equal weight.

| Rush active for | Stand still | 6 tiles back | 12 tiles back | 22 tiles back | 12 tiles with slower orders |
|---|---:|---:|---:|---:|---:|
| Neither team | 2.47 | 4.58 | 5.66 | 6.46 | 4.62 |
| Ranged team only | 4.19 | 8.53 | 12.48 | 18.13 | 8.74 |
| Melee team only | 1.26 | 1.71 | 1.71 | 1.71 | 1.58 |
| Both teams | 2.22 | 3.80 | 4.21 | 4.48 | 3.02 |

- **Longbows and Teutonic Knights** have four possible volleys at a standstill, eight with six tiles to retreat and eleven with twelve. Against a Karambit the counts are three, six and six. If you are screening with Teutons, have a mobile ally close off the exit. The [four HP reduction](cba-frontline-trial.md) is in the private beta. Check it both on open ground and at a gate.
- **Mangudai, Mamelukes, Plumed Archers and Kipchaks** gain the most additional volleys on average with twelve tiles of space at normal speed. They gain 5.33, 5.25, 4.64 and 4.64 respectively. Flank them or force them to turn. The [team comparison](cba-team-comparison.md) alone can miss this advantage.
- **War Elephants** face the largest average increase, from 3.27 to 9.65. Their health, armour and the damage of those volleys still matter. A fast ally can shorten the chase or make a ranged army turn to defend a different lane.
- **A melee team with Rush** leaves little time to move after firing. Even with twelve tiles of space, only 404 of 936 pairings gain a volley over standing still. At normal speed, 890 gain one or more. Keep an ally or gate close when the opposing team gets Rush.

The [62-army table](cba-approaches.csv) gives each unit's travel time and opening comparison. For rows marked **Firing**, the averages count the unit's own volleys across 36 opponents. For **Closing**, they count enemy volleys faced across 26 opponents. The column **More volleys with room** counts opponents where retreating twelve tiles improves the firing opportunity at normal speed.

## Units that fire successive arrows

**Wu.** The [official civilization guide](https://www.ageofempires.com/games/aoeiide/civilizations/wu/) distinguishes the volley against soldiers from the long shot against structures and ships. In the installed DAT the Elite Fire Archer has a 10-tile single shot, a range change of −4 on its troop attack, a displayed range of 6, a maximum of three projectiles and a second firing animation. The [Fire Archer description](https://ageofempires.fandom.com/wiki/Fire_Archer_%28Age_of_Empires_II%29) agrees with three successive arrows and a longer effective interval of about 4.17 seconds. The opening Blacksmith upgrade takes the long shot to 11 tiles and the troop attack to seven. The measured troop delay is 0.33s versus 0.50s for the long shot. The model uses 3.50s of reload and two extra 0.33s intervals for the volley.

The data gives no distinct attack profile for the additional two arrows. The guide marks totals with **≈** and uses the [community combat model’s estimate](https://github.com/ddk220-light/aoe2-unit-analyzer/blob/main/analysis/config_combat.py) of three pierce attack each. A full volley at a Teutonic Knight with three pierce armour would deal about six damage before splash. Test the same attack against unarmoured soldiers so the one-damage minimum cannot hide the difference. Red Cliffs Tactics concerns buildings and ships, so the initial troop comparison assigns no delayed burn.

**Chinese.** The [Elite Chu Ko Nu fires in sequence](https://ageofempires.fandom.com/wiki/Chu_Ko_Nu_%28Age_of_Empires_II%29). The guide allows four extra 0.222s intervals for five arrows after the starting Chemistry and Thumb Ring grants. This raises the estimated time between volleys from 2.40s to 3.29s. Releasing two arrows together or cancelling an attack changes this time. The [Hussite Wagon fires simultaneously](https://ageofempires.fandom.com/wiki/Hussite_Wagon), so it keeps the single delay.

The [follow-up comparison](../modes/ram/burst_review.py) keeps the other seven armies fixed in each of 62 lineups. At 100 seconds of gathering, these are the average team kills minus deaths after 35 seconds of fighting. Each army rotates into one seat. These are raw team margins, so compare cells across the same row. The [full roster table](cba-team-comparison.md) subtracts a different baseline.

| Unit and mode | Faster release or weaker arrows | Central timing or damage check | Slower release or stronger arrows |
|---|---:|---:|---:|
| Chinese, RAM · 3 / 4 / 5 releases | +10.1 | +5.4 | +1.2 |
| Chinese, Speed · 3 / 4 / 5 releases | +10.0 | +5.2 | +1.0 |
| Wu, RAM · 1 / 3 / 5 pierce on extras | −40.5 | −39.3 | −34.1 |
| Wu, Speed · 1 / 3 / 5 pierce on extras | −40.2 | −39.1 | −33.9 |

All three Chinese cases count five arrows. Only the number of separate release moments changes. The Wu cases use three arrows in every test. Both modes keep the existing Castle rates while we check whether an ally can cover a full volley and whether Wu's extra building range offsets its low kill score in a real push. The three gathering times of 60, 100 and 180 seconds yield 2,232 fights in total.

## Where the estimate stops

The inputs come from the same [measured DE dataset](../modes/ram/assets/balance/screen-inputs.json) as the other army checks, with Feudal bonuses and the scenario's initial grants. The model multiplies [frame delay](https://ugc.aoe2.rocks/general/attributes/attributes/#41-frame-delay) by time per graphic frame to estimate [attack delay](https://ageofempires.fandom.com/wiki/Attack_delay). It uses the [reload interval](https://ugc.aoe2.rocks/general/attributes/attributes/#10-attack-reload-time) between successive attack starts. A shooter waits for release, pauses for 0.25 seconds or 0.50 for slower orders, then retreats while reloading. It stays within reach for the next command. Movement stops at first melee reach or the end of the available lane. Minimum range is checked at release. A Kamayuk can reach one tile away. The comparison excludes special opening attacks like the Saxon javelin and slowing effects such as the Bolas Rider’s snare.

The Rush comparison assumes every listed boost stays active through contact. The linked planner handles an expiring boost for travel. The table rounds a boosted firing delay up to a whole frame. Rounding it down instead changes the twelve-tile result in 162 pairings with ranged Rush alone and 274 with both teams boosted. The guide shows both counts where they differ.

There are no actual hits, casualties or kill rewards in this model. It ignores later upgrades, collisions, formation turns, attack cancellation, status effects, splash, secondary shots, allies, Castle fire and pathfinding. The simulated armies can keep firing even if the target would already have died. Check both [standing and moving fights](ra-audit-plan.md) in a private match before changing the public balance.

## Reproduce the checks

Run these from the project root. The stored measurements work offline. Use the [input refresh instructions](cba-armies.md#refreshing-the-inputs) after a game update.

```powershell
python modes/ram/approach_review.py --pairs dist/cba-lanes.csv
python modes/ram/burst_review.py --output dist/cba-bursts.json
python -m pytest tests/test_cba_approaches.py tests/test_cba_review_reports.py
```

The detailed CSV has 26,208 rows. Each pairing uses four Rush states and a stationary case plus two pauses at each of three retreat distances. The guide build compares movement, reload, attack-delay coverage, duration and eligibility against the saved Speed v0.3.1 script.
