# CBA private checks in Definitive Edition

## 13 December 2026

Private single-player Custom Scenario, build 101.103.57257.0 (#188329), 1920×1080, Fast (2.0), 200 population, seven Easiest AIs unless specified. Times use the game clock. Check Full Tech Tree **after** choosing the scenario. Loading it switched that option on, so I turned it off again. These runs test the local game, controls and display. They cannot establish human win rates, network synchronization or the experience of a second client.

### Private beta session on the distributed maps

These two matches used the [corrected friends builds](ra-audit-plan.md#2026-12-13-ram-v0141-and-ra-speed-v031-private-beta). We used normal rewards and victory rules, with no test triggers or extra logging. Both used the seven default computers, Fast, 200 population, Full Tech Tree off and normal fog. An earlier Speed build stopped at a script error in `tacPlan`. That file and its installer were withdrawn locally. The corrected Speed file loaded cleanly after we separated the calculation of group size from the regroup condition.

#### Speed v0.3.1

P1 Malay, P2 Sicilians, P3 Huns, P4 Magyars, P5 Portuguese, P6 Cumans, P7 Burmese and P8 Slavs. We kept multiple waves at home, then reinforced both allied flanks.

| Game time | Observation |
|---|---|
| 0:18–0:34 | HOLD displayed one soldier per Castle every six seconds and a limit of 76. An Elite Karambit had 48/48 HP, 8+2 attack and 1+3 / 1+2 armour. |
| 2:05–2:17 | All eight still held Backup. Selecting the white P1 King showed four Castles, 76/76, waves paused, Castle Age at 200 kills and 200 to Robin Hood. |
| 3:03–4:15 | P5 called Backup after losing troops. P3 earned a first razing. The player sent 60 Karambits from the four starting groups and left the commander behind. |
| 6:06–8:40 | P3 used Backup under attack from P5 and P7. The player had another 60 ready by 7:06 and sent them to P3. Red and blue troops appeared alongside green at the gate. |
| 10:00–13:45 | P2 also supported P4 at the other entrance. A player group of 36 joined P4 inside its base. P4 kept fighting after a gate fell. |
| 19:00–21:37 | The centre paid ten kills. A group of 34 reached P8. P8 called Backup at the gate and P6 helped. At 21:18 two orange villagers and completed production buildings were visible behind the orange gates with a clear route down the middle. P8 had two razings. |
| 24:28 | Two entrances at P4 were open and another gate was burning. P6 and P8 continued to attack. P4 was still fighting after 626 losses. |
| 26:37 | All seven computer players remained in the game. Their peak army sizes in colour order were 95, 72, 76, 75, 90, 82 and 81. DE's military statistics showed 680, 416, 491, 595, 519, 758 and 467 kills respectively. The computer players had razed six buildings. |
| 26:37–27:01 | P1 quit deliberately. Returning to the map let the same match continue with seven computer players. Team 1 showed 2× movement, 1.8× attack rate and 300 seconds. The timer read 294 at 26:45 and 278 at 27:01. P8 had a Barracks, Siege Workshop, Archery Range, Stable, two villagers and a ram in its own courtyard. |
| 29:43–30:17 | P2 and P4 attacked together inside P6. One original Castle had fallen by 30:01. At 30:17 the second had collapsed and a damaged Castle showed 2,244/5,280. |
| 30:31–30:42 | P6 remained active with one original Castle at 3,144/5,280 and 590 kills. At 30:42 the selected Castle showed 0/5,280, P6 had 592 kills and DE displayed **Purple was defeated**. The Team 1 timer showed 57 seconds and Team 2 showed 296 seconds. Both countdowns were visible together. |
| 31:39–31:52 | The Team 1 expiry message appeared around 31:39. Team 2's countdown continued. P2 reached 1,035 kills and seven razings by the time we left the map. |

P1's deliberate exit triggered the first Rush. The second followed a computer losing its last Castle in ordinary play. The winner of this game was not observed. The local Speed recording (SHA-256 `786ef913537ae3bd029b464571cea8ccc178648a99362fa288346d6e7443b173`) contains 1,734.744 seconds of game time without a postgame block. Its only decoded resignation was P1 at 26:37. The later Castle loss and overlapping timers were observed on screen, beyond the end of the recording.

#### RAM v0.14.1

P1 Teutons, P2 Maya, P3 Vietnamese, P4 Britons, P5 Mongols, P6 Vikings, P7 Turks and P8 Inca. The matching local RAM Data Mod was selected before loading the map.

| Game time | Observation |
|---|---|
| 0:10 | The banner named RAM v0.14.1. The centre started at 50% per team and empty. HOLD showed one unit per Castle every nine seconds, a cap of 68 and two builders per razing from the third. |
| 0:43 | The teal Outpost confirmed the P5 attack call. |
| 1:19 | The red Outpost confirmed the request to regroup P2 at home. |
| 1:53–2:00 | The blue Outpost confirmed Help P1. All eight players still had Backup. P3 and P5 were already fighting. |
| 6:17–6:51 | Centre control awarded two kills. P3, P4 and P6 had used Backup. P6 had a razing. The starting Teutonic Crossbow Captain had 545/545 HP. An Elite Teutonic Knight showed 114/114 HP, 17+1 attack and 8+1 / 2+1 armour. |
| 7:00–7:47 | Double-click selected 60 Knights from the four Castle groups. They left for the centre at 7:20. Red and yellow archers fought P6 and P8 together at a burning purple entrance. |
| 8:01–8:27 | P5 and P7 attacked through a breach at P3. P3 kept defending. Blue's 60 Knights reached the centre. The meter moved from 50% to 51% then 60% for Team 1. |
| 9:12–9:38 | The centre gave four kills, the cycle restarted at 179 seconds and P1's total rose from two to six. Control reached 100%. All 60 Knights set off to reinforce P2 and P4. |
| 10:45–11:46 | A gate collapsed. P2 earned its first razing. Red, yellow and blue attacked together inside P6. P1 directed the surviving Knights at a Castle. |
| 12:09–13:03 | P2 had a completed Barracks at home. Its Siege Workshop went from 1,314/1,800 to 1,800/1,800. It then started an Archery Range at the edge of the same courtyard. Selecting each building showed Red (Maya). Troops had room to cross the middle. Team 1 received a further five centre kills. |
| 13:15–13:57 | All 60 blue Knights had died. P3 joined P2 and P4 in the assault. The selected purple Castle showed 391/4,800 at 13:33 and collapsed by 13:57. P3's razing counter increased to one. |
| 14:14–14:53 | P6 was still fighting with 281 kills and 424 losses at 14:14. All seven computer players remained active as we ended the test. |

The local RAM recording (SHA-256 `79a9d439728e423983a40f6bdaeca6408f785be70fd206ab4b1a251209f1f03e`) ends with a postgame block at 892.930 seconds. The only decoded resignation was P1 at that time. RAM did not reach a last-Castle loss in this shorter run. The earlier [RAM H match](#ram-h-with-normal-rewards-and-human-signals) ran to victory.

Both recordings contain actions the decoder does not recognise. The unit and building observations come from the game display. The three confirmations in this RAM match verify the prompts. The earlier RAM H observations and the separate script checks measure the responses. These are two single-player matches with fixed lineups. Neither provides a human win rate or a two-client synchronisation check.

### Scripted Speed run A

The separate map `CBA QA Speed 1213A` used standard data. Local recording 09:48:40 has SHA-256 `0d4d9aa60ae6a8768a8d08e88f2a8fdd11f93482ebe3a17f8ce5c3ceb7b7c471`. The observation file contains 5,376 records. Only the private check map injects kills, razings, two temporary archers and staged Castle losses. The eight seats were Malay, Cumans, Poles, Ethiopians, Burgundians, Bohemians, Italians and Aztecs. The screen showed three short startup lines including one soldier per Castle, HOLD and two builders per razing.

* One white King selection showed one countdown while held. A later selection showed 76/76 and explained the pause. Double-clicking a male villager selected four men and four women. The centre paid exactly ten kills at 3:00 with no misleading stone tribute.
* Malay stayed Feudal at 199 and reached Castle at 200, with the Robin Hood notice. Imperial followed at 400. A jump straight to 5,000 unlocked Imperial for Cumans without changing the human player's age or notices. The zero-kill control remained Feudal. The recorded unlock thresholds were 200, 400, 600, 800, 1,000, 1,500, 2,000, 2,501, 3,001, 3,500 and 5,000. A selected late Malay Khan had 550 HP, 25+52 attack and 5+3 range.
* The 14:25 loss produced no Rush. Losses at 15:15 and 16:40 started and refreshed Team 1's countdown. The HUD showed 298 seconds on one line at 16:43. Movement doubled and reload divided by 1.8 for all 62 Castle definitions on both survivors. The second loss never multiplied those values again. The other team stayed unchanged. All 74 sampled entries on each of the five survivors returned to their pre-Rush speed, reload and frame delay. The HUD disappeared and the end message appeared.
* Two failures required another build. The 200 lobby allowed 275 population because reserved housing exceeded the lobby limit. A fractional multiplier cleared every positive wind-up on 34 affected definitions. The starting commander with individual stat edits also kept his ordinary speed and reload while the base Khan definition changed. Run B exposed a DE load error in the first population expression that offline validation had accepted. Run C separates the arithmetic from each comparison. Individual instances require their own check.

The private maps and their observation files live outside all release packages. The loader is [tests/cba_private_checks.py](../tests/cba_private_checks.py). The first run logged the engine's primary-object count in the slot later reused for the lobby limit.

### Scripted RAM run C

Private 22:51 match on build 101.103.57257.0. The scenario SHA-256 was `9a75f64458182b1bf42134a6d4d793f0edec6556ce7b5d081c58db9619b37c64`. The RAM data SHA-256 was `4d53abfc7433dcf38aa8705c481500dd8e00ac5654f3eac69f559af8bf80c3ee`. The 10:11:31 replay hash was `02634a907d4dca0f76d1051c3855e3802390b18bf6b01892c7c0994579d22184`. The 8,141-record observation file through 22:30 had SHA-256 `87c9f784c045512afc58ceeff49f661e29d9f351ae9c0b9ba2238f423e1d9e5c`. Khmer, Lithuanians, Japanese, Byzantines, Portuguese, Celts, Mongols and Franks occupied P1–P8. The lobby and loading screen said 100. All eight seats reported a unit limit of **200** in the running scenario and the HUD agreed. Five players reached exactly 200 with 75 free housing. No one exceeded 200. Selecting the map left Full Tech Tree off.

* The first two temporary archers completed the capture at 1:25. Team 1 got 17 kills each by 3:05 and Team 2 got none. Removing the archers started decay. A player-led push won the hill back. The clock and percentage fit on one line.
* Holding the blue HELP marker generated one team call. Switching to the P5 attack marker generated one more. The attack text wrapped in the small window. Double-clicking a female villager selected the male villager too. Double-clicking 25 Elite Ballista Elephants left the commander separate. All 25 cleared their own gate and reached the centre.
* Khmer reached Castle Age at 300 and Imperial at 700. The first 37 live P2 Elite Khans had 550 HP, 76 pierce and 8 range after the scripted skip to 5,000. P2 then switched off hero reinforcements for several minutes at 116 population with four Castles. All seven stock AIs called Backup in the opening minute. Scripted kill jumps test unlocks only. They cannot measure who fought well.

### Scripted Speed run C

The private 22:31 game used Malay, Teutons, Burgundians, Spanish, Saracens, Mongols, Byzantines and Italians. The 10:24:15 replay SHA-256 was `a0594bfc2b7b1672526e04afa3e13298bd1be3454e52ea926c3190623193295a`. The 7,697-record file through 22:30 had SHA-256 `09ff364a853a7f0c5b0713192e6f776de0a860bb5f1e6b2d1d4443e10fcd02c3`.

* All eleven milestone announcements advanced once at the intended thresholds. The 75 Karambits cost 37½ population. P1 stopped receiving full-cost heroes at 199½ while the military counter read 228. No seat exceeded 200 population. P2 again turned off heroes unprompted.
* All 73 sampled definitions on each of the five final survivors returned to baseline. The corrected wind-up rounded up to whole frames where required on entry and refresh. No independent team received a boost. The early departure paid nothing and the two later losses started and refreshed a single countdown.
* The live-unit check exposed a separate issue. At 14:50 P1 had 73 units of type 731. During Rush, 55 individually edited units kept their old movement and reload while the 18 unedited ones gained the boost. Removing 36 Karambits in the private test freed exactly 18 population. All 18 new Elite Khans kept the boost past its deadline. P2's original commander and all 146 individually boosted Khans missed the boost on entry. This is why the next build checks the actual instances at both transitions.

### Computer-seat and building probe D3

The private 3:27 game had a human in P1 and default AI entries elsewhere. Each embedded personality had a distinct one-shot signal for the experiment. Even slots had the editor personality lock checked. Odd slots had it unchecked. All seven computers raised their respective signals, including the three unlocked AI seats. P1 did not. DE reported type 1 for the human and type 3 for all seven computers. The regular build leaves all slots unlocked and does not include the probe signals.

The initial experiment failed to load when treating `xsBuildUnit` as a boolean condition. DE accepted it as a command. A P2 Gurjara Barracks ordered at 0:30 at (85.5, 28.5) was counted by 1:20 with the zero-resource rule intact. P5 and P6 went from four to one Castle at 1:25. Military counts rose from 38 and 26 at 1:30 to 49 and 33 at 3:05. Both were defeated after their final Castle was removed at 3:10. All seven sheltered their Backup Kings on the activation marks despite the custom personality. The next build filters this accidental activation while keeping the original human trigger.

The 10:39:59 replay SHA-256 is `6f473d0b92af777634a0b59360dffa58a1d974efbd30a111222dc4b67fda96d4`. The 1,625-record file used the hero count fields for type, legacy signal, modern signal, Backup and Barracks. The limit and stall fields recorded wood and the P2 build request. Its SHA-256 is `331d7709c3c284a44214864b76dfa3fa94572fe3a0a6ff270f85c3865e67084c`.

### Rush transitions in Speed E

The 22:55 run used staged milestones, Rush and a refresh. All 225 sampled commanders and Khans had the movement and reload bonus at 15:40. At 17:10 all 258 had it, including 38 born during Rush. The surviving sample returned to 1.45 movement and 2.0 seconds of reload at 22:05. Personal tier bonuses remained. Checks on 73 unit definitions for each of five surviving players covered attack delays.

Replay SHA-256 `638bb5c3a44463f10ffda9741dce56ce7d5e37a9b1dfca2121da7115e287cba5`. The 7,620 records have SHA-256 `5ca9c0979864be0cb6c4923212842dd930d58bdf29e957b0cd42fa1031894005`.

### Speed F and G

F ran 8:57. First computer groups numbered 17–41 fighters. P3 had 171 kills and a final Castle on 95 HP at 7:50. The attackers destroyed it. Backup stayed unused until a home invasion. Two of the four seats given builders failed to get a production building started. The next check moved plots off the half-tile boundary.

G compared paths and movement orders over 11:19. The direct movement variant used by P2, P3 and P6 underperformed. P4 and P7 used attack-move with the unused path argument set to −1. P5 and P8 used an explicit vector list. Both reached the correct approach. Zero was a valid array handle and could pull armies towards a map corner. The shared AI now passes −1.

Replay hashes for F and G are `3145e08a98c4b62cdc5aeb0e5b6f8dddfe66668f615ba6b533b6390a914a7709` and `8d75356c248490795c27c6e0ea9b15a65f3444f2b21a34f35adec9aee8c226da`. The observation files have 3,820 and 5,484 records.

### Speed H with staged builder rewards and Castle losses

The 10:28 game had Huns in P1. All eight three-gate rows started with 12,000 total HP after the wall upgrade. The previous Huns row had 4,950.

- At 0:25 P2, P3, P5 and P6 received four razings. By 4:05 each had a Barracks, Archery Range and Stable. All twelve were inside their respective bases. No foreign construction was recorded. The Siege Workshop was unavailable at the opening age.
- P3's gate total recovered from 8,557 to 9,876. The P3 and P4 computers used Backup under real pressure. P3 faced 30 attackers with 22 home fighters. P4 faced 38 with 18 at home.
- P6 lost three Castles to the test trigger at 3:30, kept fighting on one and was eliminated when the trigger removed the last one at 8:40. P5, P7 and P8 focused P4's Castle 22021. Total Castle health there fell from 19,200 to 19,114 and subsequently to 19,068.
- All 847 active computer observations retained Sheep 0 and Penguin 3. The custom personality removed the unrequested hero pause seen in the earlier runs.

Replay SHA-256 `dda9244d9c0091d7d080c809872712c0e3a817a6e6af02bdc87c7c7a8ba5f8f2`. The 5,187 observations have SHA-256 `0f4df602ec0ef92fc7ed964866d5e1661dbb4c29197752cb324feda706ef9767`.

### RAM H with normal rewards and human signals

This match used the local commander Data Mod. No kills, razings or Castle losses were injected. P1 selected the RAM Outposts. All eight gate rows reached 12,000 HP at the start.

| Game time | Observation |
|---|---|
| 0:53 | ATTACK P5. P2 and P4 launched groups of 21. P3 waited for 17 before joining. |
| 1:21 | REGROUP P2. Only P2 was asked to pull back. |
| 1:58 | HELP P1. P3 and P4 responded immediately. P2 followed by 2:10. |
| 14:45 | All eight players were active. P2 had 88 fighters and 430 kills. P3 had 543 kills. P6 faced 89 attackers and 35 were inside. |
| 14:50 | The final partial sample shows P2 with 86 fighters and 437 kills, and P3 with 546 kills. |

The four opposing computer players launched their first groups of 33, 33, 33 and 41 without human calls. All 1,235 active computer samples retained the initial Sheep and Penguin settings. The 1 MiB observation limit was reached partway through 14:50, so this file cannot establish the final outcome. Its 8,192 records have SHA-256 `08a1f18f46dde692c0ac7d3487dbb2740d7244d76b331d2dc75abb2edcface5e`.

The result screen later confirmed a natural **RAM victory at 36:03** with every opposing Castle destroyed. P1 razed no buildings. P2, P3 and P4 razed 8, 17 and 1, respectively. Their unit kills were 1,108, 1,587 and 699. The local 11:15:13 replay has SHA-256 `48865edfc1cdcce8a65a89119866a10633aa16678e12517c1b656af90d3664b8`. Its postgame clock matched the recorded 2,163.136 seconds. There are unclassified actions in this recording, so the building and kill totals come from DE's military statistics.

The later beta also protects the original commander, tries a second gate after a stalled push and includes the two infantry changes. Those differences have automated coverage. These private maps contain additional observation code. The two distributed scenarios contain none of the private triggers or recording hooks.

### RA Speed v0.2.5

Used the installed scenario matching SHA-256 `c5e49d5649be786cdeda7833284f60cf57e3bb1f4ec32c39946a896094182f83`, standard dataset. P1 Malay with Persians, Italians and Burmese against Sicilians, Berbers, Celts and Saracens. The 22:54 recording has SHA-256 `9019f2ca45af39cd1f0fc4b8e61725cecb33f24ff53046108ff5e6302a0cdf6c`. The replay is local to the test machine.

| Game time | Action and result |
| --- | --- |
| 0:46 | An Elite Karambit displayed 48 HP, 8+2 attack and 1+2 / 1+2 armour. The same stats were visible at 8:49. |
| 1:01–1:29 | Double-click selected 36 Karambits at 21/200 population. Ordered them to the gate. They stayed there as the next waves gathered at the Castles on HOLD. |
| 1:57–2:52 | A single white King selection showed both a 2s and a 1s countdown. At the limit, 39 Karambits and the commander remained at home alongside the separate 36 at the gate. King reported 76/76 at 41/200 population. Each Karambit uses one military slot and half a lobby population slot. Each timer starts a few seconds after match start. |
| 5:05–11:39 | One double-click selected 60, leaving 15 in reserve. The group crossed the centre at 6:37. At the defended gate against Saracens, the first 60 died for seven enemy units. The gate showed 3,000/4,000 HP at 9:13 and 710 at 10:44. A second group with the faster commander crossed the centre. He ran ahead and died. |
| 12:29–13:43 | The counter reached one razing and two villagers appeared. The match credited P1 with the gate. The last individual hit was not identified. Double-clicking the man selected both, including the woman behind the opposite Castle. Moved them into view, cleared selection and double-clicked the woman. Both selected again. |
| 14:42–15:08 | Started a free Archery Range with the man. With one idle villager showing, double-clicked the woman at 14:56 and the working builder at 15:08. Each selected both villagers. |
| 15:26 | White King reported 36 kills and 164 to Robin Hood. The words “Starting commander” remained after he died. |
| 21:50–22:48 | At 76/76, queued a free Archer from the Range. Population rose from 42 to 43. The King then reported 77/76. Military space controls automatic Castle waves. Trainable support can exceed the limit and postpone their return. |
| 22:54 | Quit with all four Castles intact. The generic defeat text claimed they had fallen. Statistics confirmed one razing, no buildings lost, 104 losses, 36 kills and 78 largest army. The King discounts one control unit. Orange lost 16 units. Two centre awards of 10 explain the difference and each caused a misleading stone tribute notification. |

All seven AI colours called Scorpion Backup early. Only P1 and P8 exchanged kills. A human attack into a stationary defence is a poor basis for a blanket damage increase. For a repeatable comparison, keep the commander in a second group, rally with an ally and vary the escort and the target.

A second start with the same setup reproduced the clipped builder message (“1 building razings”) and the overlapping countdowns. Selecting the white King once near 1:01 gave both “Wave due” and “Next wave in 5s” by 1:05. Military count also refreshed from 37 to 61 without a second click by 1:38. The Genghis Khan starter showed 315 HP and 25+10 attack at 0:31, 325 and 25+16 at 0:47, 360 and 25+37 at 1:38, and 385 and 25+52 at 2:16. He had 2+1 / 2+1 armour and 5+1 range.

At 7:34 the starter had 580 HP and 25+169 attack. At 8:06 and 8:32 he had 600 HP and 25+181 attack, consistent with 60 growth ticks and a separate point from startup. The 8:32 recording has SHA-256 `ba1a72c5f3ab4b4f633f08dd78bc64b0afcb99cf3e875145a06eac397fa12831`. The uninterrupted run covers the time boundary. Save and reload are a separate check.

### RAM v0.13.0

The installed scenario matches SHA-256 `15a991709e4421c470373451b786d3042ffa2f4aa4f819e842b681333c8f0303`. Both installed copies of its Data Mod have the same DAT, SHA-256 `c5cf26befee3959188bac94878a8c5e03fc971a4c1a879e3e5fd7de5fadcb706`. The release prompt, centre display and Malay Bow Captain appeared. P1 Malay, Inca, Hindustanis and Burgundians faced Sicilians, Maya, Bohemians and Magyars. The 4:04 recording has SHA-256 `b3d221aeade0e76824785b5006f4b68df6cdbd394419b9c5d1ffcf20ffd5445d`.

| Game time | Action and result |
| --- | --- |
| 0:19–0:44 | Scorpion calls pushed the builder briefing offscreen. The captain showed 320 HP, 25+12 attack, 2/2 armour and 5 range at 0:32. Elite Karambits had 48 HP, 8+2 attack and 1+2 / 1+2 armour. |
| 0:57–1:46 | Selected 32 Karambits at 19/200 and ordered them to the gate. The group arrived intact as reinforcements stayed home. |
| 2:15–2:46 | Boxed the home troops separately, selecting 44 including the captain. That gives 32 + 43 Karambits and one commander at 41/200. Double-clicking the captain selected him alone despite a shared portrait. His stats rose to 400 HP and 25+60 attack at 2:46. |
| 3:15–4:04 | The starting Castle showed 4,800 HP, 8/11 armour, 11+2 attack and 8+2 range. The empty centre timer wrapped its three-digit countdown onto another line. On voluntary exit the same misleading defeat text appeared as in Speed. |
