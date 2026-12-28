# Team balance in RAM v0.14.5 and RA Speed v0.3.5

The same balance rules apply to RAM v0.14.7 and RA Speed v0.3.6. Friends Guide 9 recommends the lineups checked at full strength as well as during buildup.

## Picking together

All 62 civilizations remain available. Each living teammate who picks something different keeps their usual Castle timing. If a civilization appears more than once on **your side**, only the players sharing it wait longer. The count uses map colors 1–4 and 5–8 and their actual lobby owners. Vacant slots, eliminated players and matching opponents do not count. The next timer uses the new lineup. No existing soldiers disappear.

| Same civilization on your team | Delay per wave | Goths | Spanish |
|---|---:|---:|---:|
| 1 | 0s | 10s | 11s |
| 2 | 1s | 11s | 12s |
| 3 | 3s | 13s | 14s |
| 4 | 6s | 16s | 17s |

Two Goths with two Spanish get 11s and 12s respectively. A lone Goth beside three Spanish still gets 10s. The white King includes the delay in the interval. The friendly AI follows the same Castle rule. Hero timers, training, the 50-second Scorpion Backup and the Rush combat multipliers are unchanged. Spanish regular and Elite Conquistadors still share 60 places separately from support and heroes.

## What changed for Goths

With four Castles, a living commander, clear exits and no extra support, a single Goth player gathers 40 Huskarls in 100 seconds and 71 in 180 seconds. The previous figures were 44 and 80. At 180 seconds, that reduces the group from 5,920 HP to 4,970 HP. Elite Huskarls keep their native 9 opening pierce armour and +10 against archers. They still get the better of the 18 archer-class armies in the 100-second direct approach sample. They do worse against armoured melee troops.

Attack an exposed bow line while an ally keeps the defenders busy. For example, Goths flank, Slavs hold the front, Spanish fire from cover and Huns attack the Castle. With four Goth players, gathering 24 each now takes 96 seconds. A single Goth player needs 60 seconds.

## Counter examples

Choose the enemy Castle army in the [offline guide](../releases/player-guide/README.md) to see a possible response to repeated picks. The [original timed examples](cba-counter-teams.csv) and [current guide picks](cba-full-armies.csv) cover every opponent.

| Repeated pick | Try these four together | What to do |
|---|---|---|
| Goths | Teutons, Slavs, Malians, Gurjaras | Put the armoured melee units in front. Let Gbetos and Chakrams deal melee damage from behind them. |
| Persians | Teutons, Italians, Saracens, Varangians | Keep the elephants busy with Teutonic Knights. Focus the ranged anti-cavalry attacks on one side. |
| Teutons | Byzantines, Persians, Chinese, Armenians | Keep space for Composite Bowmen to bypass armour while Cataphracts engage infantry. |
| Japanese | Teutons, Persians, Malians, Varangians | Hold a narrow approach while the ranged units attack from behind the line. |

These examples came from 18 suggested lineups. For each opposing civilization the script started at a different point in the list and kept a lineup that finished ahead across all eight cases. The counter table therefore shows selected examples. It does not measure the chance of winning. A different randomized team can perform much worse, especially when a three-player Persian side is in Rush.

## When both armies are full

If you usually wait at home until the Castle waves stop, use the [full-army picks for all 62 opponents](cba-full-armies.csv). Once both sides have reached their limits, a slower wave timer only matters when replacing losses. The test keeps those replacements at home.

Against four **Goths**, keep **Teutons and Slavs** between the Huskarls and your **Malians and Gurjaras**. The two back lines deal melee damage at range, so the Huskarls’ high pierce armour offers little protection. This lineup also finished ahead against three Goth players with Rush active. Against **Persians**, bring **Teutons, Italians, Saracens and Varangians** instead.

The original guide lineups stayed ahead in every full-army case against 49 opponents. For the other 13, try these combinations if you expect a long buildup. Each of these teams also passed the original eight timed cases.

| Repeated opponent | Four allies to try |
|---|---|
| Teutons | Byzantines, Lithuanians, Chinese, Persians |
| Aztecs | Byzantines, Persians, Chinese, Armenians |
| Huns | Teutons, Slavs, Malians, Gurjaras |
| Italians | Teutons, Persians, Malians, Varangians |
| Malians | Romans, Slavs, Turks, Varangians |
| Lithuanians | Inca, Danes, Italians, Saracens |
| Romans | Japanese, Muisca, Malians, Armenians |
| Athenians | Romans, Slavs, Turks, Varangians |
| Jurchens | Teutons, Slavs, Malians, Gurjaras |
| Khitans | Teutons, Slavs, Malians, Gurjaras |
| Macedonians | Teutons, Italians, Saracens, Varangians |
| Saxons | Aztecs, Teutons, Franks, Berbers |
| Varangians | Sicilians, Vikings, Saracens, Wu |

Each suggested team faced the same opponent under 18 conditions. RAM, Speed and three surviving players with Rush were each tested with two approach widths and three target formations. The Rush group could already be full when the bonus started. We used the original 35-second engagement, commander at home and ordinary Castle troops only. The simulation tracks the percentage of each side’s original HP remaining. A positive margin favours the mixed team. We chose lineups that held up across these cases, so the results show possible counters, with no guarantee against human players. The CSV gives the original example’s count of positive cases and the margins for the recommended team.

## All 62 civilizations

The [complete comparison](cba-team-balance.csv) has 496 rows. We changed 27 armies and kept the other 35 base profiles. The delay for matching teammates applies to all 62. A slash separates RAM and Speed where they differ. A dash means the setting stayed the same.

| Civilization | Army limit | Wave seconds | Bonus HP |
|---|---:|---:|---:|
| Goths | 84 → 72 | 9 → 10 | 4 → 0 |
| Teutons | 68 → 60 | 9 → 10 | — |
| Japanese | 72 → 60 | 9 → 11 | 4 → 0 |
| Byzantines | 52 → 48 | 11 → 12 | — |
| Persians | 36 → 30 | 14 → 16 | — |
| Turks | — | 10 → 9 | — |
| Vikings | 80 → 76 | 8 → 9 | 8 → 4 |
| Celts | 76 → 72 | — | — |
| Aztecs | 80 → 72 | 9 → 10 | — |
| Maya | — | 9 → 8 | — |
| Huns | 72/68 → 64 | — | — |
| Koreans | 52 → 48 | 13 → 14 | — |
| Magyars | — | 11 → 10 | — |
| Slavs | 52 → 48 | 11 → 12 | — |
| Portuguese | — | 13 → 12 | — |
| Ethiopians | 80 → 72 | — | — |
| Malians | 68/64 → 64 | 10 → 11 | — |
| Burmese | — | 11 → 10 | — |
| Cumans | — | 12 → 10 | — |
| Lithuanians | 75 → 68 | 9 → 10 | 18 → 8 |
| Gurjaras | — | 13 → 12 | — |
| Romans | 56 → 52 | — | — |
| Wu | — | 11 → 10 | — |
| Macedonians | 64 → 60 | 11 → 12 | — |
| Puru | 72 → 64 | 10 → 9 | — |
| Muisca | 72 → 68 | — | — |
| Varangians | 64 → 60 | — | — |

The [army table](cba-armies.md) lists every unit. Keep the lobby population limit in mind. A commander takes one place under the normal limit. Spain counts only its Conquistadors for its own threshold.

## How often did a repeated team finish ahead?

For each civilization, all participating players on one side picked it. Each group faced the same 62 rotating lineups of four distinct opponents. The middle columns count how many of the 62 civilizations finished ahead in more than half those matchups. The last column gives the highest number of positive results for any one civilization, out of 62.

| Side under test | Gather time | Old majority | New majority | Highest count before → after |
|---|---:|---:|---:|---:|
| RAM | 60s | 21 | 0 | 62 → 28 |
| RAM | 100s | 16 | 2 | 62 → 40 |
| RAM | 180s | 13 | 3 | 62 → 50 |
| Speed | 60s | 21 | 0 | 62 → 28 |
| Speed | 100s | 15 | 2 | 62 → 39 |
| Speed | 180s | 14 | 4 | 62 → 52 |
| Rush | 100s | 18 | 7 | 62 → 62 |
| Rush | 180s | 19 | 11 | 62 → 61 |

Rush means three survivors with the bonus active for the whole engagement. Speed and RAM rows use four players per side. Rush remains powerful. In the 100-second sample three Persians finished ahead in every rotating matchup. The mixed Persian counter above also finished ahead of that group when tested directly.

The first trial added one second per matching teammate. Against four Persians that still left the repeated team ahead in 62 of 62 RAM matchups at 100 seconds. The final timing reduced this to 40 of 62. A pair still pays just one second. Staying at home long enough to hit a cap can erase the timing difference, so the new limits matter too.

## Reading and repeating the checks

The [simulation](../modes/ram/team_review.py) uses the measured opening stats, four working Castles, one commander left at home, no fresh heroes or combat replacements and 35 seconds of fighting after gathering. The same seed, 1212, rotates all 62 civilizations through every fixed ally and enemy position. Each mixed trial swaps just the first pick. If that creates a repeated pick, both matching allies get their delay. Each build has 61,504 team fights and 11,346 separate wide-front duels. One-second steps approximate contact and attacks.

A positive HP margin means the team retained a larger fraction of its starting HP. Margins are percentage points. Kill margin counts enemy deaths minus friendly deaths. The count columns show troops per player. Castle damage assumes all primary hits land once on the same stock Castle and does not include splash, extra projectiles, pathfinding or allied bonuses. The three-player Rush sample has no single-lane result. The [counter script](../modes/ram/counter_teams.py) uses the same assumptions.

Run from the project root with the project Python environment. For prior results, supply the previous mode tables from commit 09c946f and pass \`--repeat off\` to the new script. Pass \`--repeat linear\` with the new tables to reproduce the first timing trial.

\`\`\`sh
python modes/ram/team_review.py ram dist/team-ram.csv
python modes/ram/team_review.py ra_speed dist/team-speed.csv
python modes/ram/team_review.py ra_speed dist/team-rush.csv --gather 100 180 --rush
python modes/ram/counter_teams.py
python modes/ram/full_army_review.py
\`\`\`

These offline comparisons prioritize playtests. Actual targeting, kiting, Castle fire, terrain, native abilities, unit upgrades, hero management and player coordination can change the result. No live match was run for these builds.
