# How each Castle army changes a team fight

Use this table alongside the [spawn settings and unit roles](cba-armies.md) for the private beta of RAM v0.14.1 and Speed v0.3.1. The last column gives each army a question to test with human players. Repeat each fight with sides swapped and keep the same allies and opponents when comparing tactics.

## How to read a row

Each cell shows **net kills / surviving health** relative to the average army in that slot. The first number is the change in team kills minus deaths. The second is the change in the difference between the two teams' remaining health percentages, in percentage points. Both are averaged over 62 lineups. Positive numbers favor the team with the chosen army. Each column has its own baseline, so use the [three-against-four comparison](cba-armies.md#larger-armies-in-speed-rush) for the size of the comeback bonus.

Each player gathers whole waves from four Castles for 100 seconds, producing a median of 40 ordinary soldiers. The teams fight for 35 seconds while replacements stay home. For each lineup, a single seat rotates through all 62 civilizations. The other three allies and four opponents stay the same. The Rush column uses two allies and four opponents with the smaller team boosted. Every civilization fills every supporting position once per round. A duplicate or mirror is allowed in the rotating seat so the other players never have to change.

The simulation starts with Feudal stats, scenario grants and the measured attacks of the four units that fire multiple shots. It treats every troop as available to fight until killed. Players can kite, flank and focus fire. The comparison omits those orders, Castle fire, hero production, delayed fire damage and terrain. Treat a high score as a matchup to check in the game.

## First matchups to check

Eleven sets of four comparisons cover 169,136 simulated fights. Both 100-second lineup seeds put Teutons, Persians and Byzantines in the top three for frontal 4v4 kills in both modes. A static fight favours heavy melee. Repeat it with archers retreating between shots. The table uses a mixed formation and seed 1212.

- **Malay** still had the lowest kill margin in both 100-second mixed samples after the armour change. With seed 1212 their team was 46.3 net kills and 14.2 percentage points of surviving health below the RAM average. Test the flank and watch enemy hero unlocks.
- **Wu** had the lowest surviving-health margin in both mixed samples. Gurjaras ranked second lowest with seed 1212 and Portuguese with seed 816. Check damage over time, units hit in a line and attacks on buildings before changing Castle numbers.
- **Malians and Varangians** gained the most from a late mass in the RAM sample. Their margins grew from +19.2 and +23.3 after 100 seconds to +60.6 and +60.1 after 180 seconds. Compare both timings with the same allies and a separate flanking player.

The [infantry comparison](cba-frontline-trial.md) isolates the two stat changes. These tables include both changes, armour from opening upgrades and the correction to armour bypass on siege units.

## When formation changes the result

These are 4v4 RAM net-kill differences at 100 seconds with seed 1212. Each column has the same allies and opponents and its own average. A loose group gives a stray projectile a 15% chance to hit another body. A mixed group uses 35% and a packed group uses 55%. The three cases allow zero, one and two extra contacts respectively for projectiles that can travel through a line. These are sensitivity tests. The engine's collision and accuracy results need a live check.

| Army | Loose | Mixed | Packed |
|---|---:|---:|---:|
| Portuguese | −31.9 | −22.8 | −13.8 |
| Khmer | −2.4 | +10.5 | +22.7 |
| Gurjaras | −35.0 | −24.6 | −14.0 |
| Malay | −45.5 | −46.3 | −46.6 |

Each Organ Gun shot uses the same attack. Chu Ko Nu, Kipchaks and Hussite Wagons use the extra projectile's own attack classes. The [Organ Gun rework](https://www.ageofempires.com/news/age-of-empires-ii-definitive-edition-update-81058/) explains the shared damage rule. The installed data determines the current shot count and attack. For Organ Guns, whose accuracy field is zero, the screen assumes 5% direct contact before other bodies intercept dispersed shots. The [projectile flags](https://ugc.aoe2.rocks/general/attributes/attributes/#19-projectile-smart-mode) give unintended hits half or full damage. This includes [full pass-through damage for Chakrams](https://www.ageofempires.com/news/age-of-empires-ii-definitive-edition-update-73855/) and half damage for Ballista Elephants.

A Sicilian Serjeant resists [40% of bonus damage](https://www.ageofempires.com/news/age-of-empires-ii-definitive-edition-update-153015/) after armour. With normal civilization bonuses active, Khitans help 22 Castle units against 18 archer-class targets. Wei help 15 against three siege-class targets. Each effect counts once per team. The screen counts only existing attack classes, leaving five possible recipients unconfirmed. A normal direct hit still deals at least one damage.

## Four-Castle comparison

| Civilization and Castle unit | RAM 4v4 | Speed 4v4 | Speed 3v4 in Rush | What to test with teammates |
|---|---:|---:|---:|---|
| **Britons** · Elite Longbowman | -25.5 / -14.9 | -25.3 / -14.8 | -33.2 / -22.3 | Count Longbow volleys before contact with and without a teammate holding the gate. |
| **Franks** · Elite Throwing Axeman | +0.3 / +0.3 | +0.2 / +0.2 | -1.8 / -1.1 | Compare Axemen behind allied infantry with the same group firing from the front. |
| **Goths** · Elite Huskarl | -17.0 / -8.2 | -17.2 / -8.4 | -15.0 / -8.8 | Flank an archer group with Huskarls, then try the same approach through a melee screen. |
| **Teutons** · Elite Teutonic Knight | +54.9 / +35.9 | +55.2 / +36.0 | +60.1 / +46.8 | Time the Knights' approach against retreating archers and compare with a gate fight. |
| **Japanese** · Elite Samurai | +44.9 / +31.0 | +45.6 / +31.2 | +48.4 / +37.5 | Swap enemy unique troops for ordinary reinforcements to measure Samurai dependence on the matchup. |
| **Chinese** · Elite Chu Ko Nu | +0.7 / +0.5 | +0.5 / +0.3 | -0.8 / -0.2 | Count volleys that land on a packed group and a spread group during Rush. |
| **Byzantines** · Elite Cataphract | +52.6 / +31.4 | +53.0 / +31.5 | +51.9 / +36.9 | Meet the same Cataphract group with infantry, then with a mixed anti-mounted defense. |
| **Persians** · War Elephant | +54.8 / +36.4 | +54.8 / +36.3 | +60.8 / +47.2 | Measure how long an elephant push takes to rebuild after losing its first line. |
| **Saracens** · Elite Mameluke | +10.9 / +1.2 | +10.9 / +1.1 | +10.3 / +1.0 | Compare stationary Mamelukes with a group that fires and retreats as allies hold the lane. |
| **Turks** · Janissary | -23.8 / -15.4 | -23.6 / -15.3 | -30.7 / -22.6 | Compare the first Janissary volley at its maximum distance and at the gate. |
| **Vikings** · Elite Berserk | +6.3 / +7.4 | +6.0 / +7.2 | +11.8 / +12.7 | Rotate injured Berserks home and measure how many return for a second push. |
| **Mongols** · Elite Mangudai | -5.2 / -3.3 | -5.4 / -3.4 | -7.5 / -5.0 | Send Mangudai after exposed siege, then repeat with a protecting teammate. |
| **Celts** · Elite Woad Raider | -1.6 / +2.6 | -1.9 / +2.3 | +4.0 / +6.8 | Compare Woad Raiders reaching the rear of a fight and joining the frontal push. |
| **Spanish** · Conquistador | -17.8 / -16.0 | -17.8 / -16.0 | -24.5 / -23.3 | Time a Conquistador regroup during Rush and after the bonus expires. |
| **Aztecs** · Elite Jaguar Warrior | +15.8 / +11.9 | +15.9 / +11.9 | +20.4 / +17.0 | Measure Jaguar trades against infantry and against a mixed frontline. |
| **Maya** · Elite Plumed Archer | -16.9 / -10.8 | -16.9 / -10.8 | -22.8 / -16.3 | Compare stationary Plumed Archers to moving between volleys under an allied screen. |
| **Huns** · Elite Tarkan | +5.6 / +1.1 | +5.1 / +0.7 | +7.9 / +3.7 | Record gate damage from Tarkans and the number that survive to rejoin the army. |
| **Koreans** · Elite War Wagon | +4.7 / +0.2 | +4.7 / +0.2 | +1.0 / -3.9 | Compare an early War Wagon push to a second push with a full reserve. |
| **Italians** · Elite Genoese Crossbowman | -4.9 / -2.1 | -1.0 / +1.9 | -1.8 / +1.5 | Hold the opposing cavalry mix fixed and compare Italian wave timing in the two modes. |
| **Hindustanis** · Elite Ghulam | -16.5 / -11.5 | -16.6 / -11.7 | -14.5 / -12.8 | Count Ghulam hits through an enemy column and against the same group spread out. |
| **Inca** · Elite Kamayuk | -17.6 / -8.0 | -15.8 / -5.1 | -9.7 / -2.6 | Check how many ranks of Kamayuks make contact at the gate and on open ground. |
| **Magyars** · Elite Magyar Huszar | -22.5 / -15.4 | -22.8 / -15.5 | -22.5 / -18.6 | Record both the siege losses and the Magyar Huszars that escape a raid. |
| **Slavs** · Elite Boyar | +38.8 / +23.0 | +38.6 / +22.8 | +44.0 / +31.1 | Compare Boyars holding against melee with Boyars fighting under archer fire. |
| **Portuguese** · Organ Gun | -22.8 / -21.5 | -22.5 / -21.3 | -30.9 / -30.3 | Count Organ Gun secondary hits on a wide line and on a dense entry. |
| **Ethiopians** · Elite Shotel Warrior | -13.5 / -2.7 | -14.1 / -3.2 | -8.0 / -0.2 | Compare two short Shotel flanks with committing the entire group at once. |
| **Malians** · Elite Gbeto | +19.2 / +10.6 | +19.0 / +10.3 | +14.6 / +9.0 | Check whether a protected Gbeto group can keep firing while allies rotate the frontline. |
| **Berbers** · Elite Camel Archer | -7.8 / -6.6 | -7.8 / -6.7 | -11.7 / -10.4 | Repeat a Camel Archer flank against mounted archers and foot archers. |
| **Khmer** · Elite Ballista Elephant | +10.5 / +4.6 | +10.5 / +4.6 | +8.1 / +1.2 | Line up Ballista Elephants down a lane, then fight in the open with the same headcount. |
| **Malay** · Elite Karambit Warrior | -46.3 / -14.2 | -46.5 / -14.3 | -46.9 / -18.1 | Record Karambit losses, military population and time until the opponent unlocks a hero. |
| **Burmese** · Elite Arambai | -12.2 / -11.1 | -12.3 / -11.1 | -16.9 / -16.1 | Measure Arambai hits at close and long distance against the same formation. |
| **Vietnamese** · Elite Rattan Archer | -10.1 / -9.0 | -10.0 / -9.0 | -17.5 / -15.1 | Compare Rattan survival against ranged pressure and a melee flank. |
| **Bulgarians** · Elite Konnik | -8.5 / -9.1 | -8.7 / -9.3 | -8.9 / -11.1 | Count both mounted and dismounted Konnik survivors after the same push. |
| **Tatars** · Elite Keshik | +2.5 / -1.0 | +2.1 / -1.3 | +4.1 / +0.7 | Check Keshik performance against an armoured line when development is already free. |
| **Cumans** · Elite Kipchak | -26.4 / -21.2 | -26.4 / -21.1 | -34.0 / -29.9 | Measure how many Kipchak secondary arrows connect while firing and retreating. |
| **Lithuanians** · Elite Leitis | +49.1 / +32.2 | +49.4 / +32.2 | +54.9 / +42.1 | Compare Leitis trades into heavy armour and into a ranged line across open ground. |
| **Burgundians** · Elite Coustillier | +24.9 / +16.2 | +24.9 / +16.1 | +25.5 / +19.9 | Time the first Coustillier charge, retreat and second charge against one continuous fight. |
| **Sicilians** · Elite Serjeant | +11.4 / +8.5 | +11.2 / +8.3 | +14.5 / +12.3 | Compare Serjeants anchoring an allied archer screen with pushing first through the gate. |
| **Poles** · Elite Obuch | -12.2 / -6.0 | -12.6 / -6.3 | -11.2 / -6.6 | Track allied damage on targets before and after the Obuch group makes contact. |
| **Bohemians** · Elite Hussite Wagon | +15.1 / +6.9 | +15.2 / +6.9 | +11.9 / +3.8 | Check casualties behind Hussite Wagons and beside them against the same opposing fire. |
| **Dravidians** · Elite Urumi Swordsman | -19.2 / -8.7 | -19.4 / -8.9 | -20.3 / -12.0 | Measure the opening Urumi attack on a dense formation and on spaced targets. |
| **Bengalis** · Elite Ratha (Ranged) | -3.6 / -1.3 | -3.6 / -1.4 | -10.1 / -6.1 | Switch Ratha forms during Rush and check both movement and delay after expiry. |
| **Gurjaras** · Elite Chakram Thrower | -24.6 / -21.6 | -24.2 / -21.4 | -31.3 / -30.0 | Measure Chakram hits through multiple ranks before considering any change to the limit. |
| **Romans** · Elite Centurion | +35.3 / +21.7 | +35.3 / +21.6 | +41.2 / +30.2 | Compare Centurions advancing alone with a teammate's infantry near them. |
| **Armenians** · Elite Composite Bowman | -19.4 / -9.4 | -19.3 / -9.3 | -23.1 / -13.1 | Test Composite Bowmen against high armour with and without a friendly screen. |
| **Georgians** · Elite Monaspa | +5.4 / +5.5 | +4.8 / +5.0 | +10.6 / +9.8 | Compare one mass of Monaspa with two flanks of the same combined size. |
| **Achaemenids** · Elite Immortal (Ranged) | -18.2 / -13.2 | -18.1 / -13.2 | -25.7 / -20.2 | Switch Immortals between forms before and during Rush, checking HP and attack timing. |
| **Athenians** · Elite Strategos | -11.2 / -6.0 | -11.6 / -6.3 | -9.0 / -6.2 | Measure allied survival beside a Strategos group and away from it. |
| **Spartans** · Elite Hippeus | -0.1 / +1.1 | -0.5 / +0.9 | +4.1 / +4.6 | Try Hippeus as a reserve that intercepts a flank, then as a frontal group. |
| **Shu** · Elite White Feather Guard | -12.2 / -5.6 | -12.4 / -5.7 | -7.7 / -3.9 | Compare White Feather Guards under sustained fire with fighting at close range. |
| **Wu** · Elite Fire Archer | -39.9 / -26.7 | -39.7 / -26.5 | -48.9 / -36.7 | Count Fire Archer hits and delayed damage while screened at long range. |
| **Wei** · Elite Tiger Cavalry | +2.7 / -0.5 | +2.2 / -0.9 | +6.6 / +2.5 | Time a Tiger Cavalry flank against an exposed group and a defended one. |
| **Jurchens** · Elite Iron Pagoda | +16.4 / +8.0 | +16.0 / +7.6 | +21.3 / +13.2 | Check Iron Pagoda survival under concentrated fire and dispersed fire. |
| **Khitans** · Elite Liao Dao | -6.6 / -4.3 | -6.9 / -4.5 | -4.9 / -4.1 | Compare Liao Dao damage against a narrow line and a stacked column. |
| **Macedonians** · Elite Companion Cavalry | +31.3 / +17.7 | +31.3 / +17.5 | +35.1 / +23.6 | Measure Companion Cavalry after a straight entry and after approaching from the side. |
| **Thracians** · Elite Rhomphaia Warrior | -20.1 / -8.6 | -20.2 / -8.7 | -16.1 / -8.1 | Time a Rhomphaia interception of approaching cavalry and measure losses to follow-up fire. |
| **Puru** · Elite Pattiyodha Longbowman | -23.9 / -16.0 | -23.8 / -15.9 | -31.4 / -23.4 | Compare Pattiyodha Longbowmen behind allied infantry with the same group exposed. |
| **Muisca** · Elite Temple Guard | +19.0 / +13.1 | +18.7 / +12.8 | +27.2 / +21.2 | Hold a disputed hill with Temple Guards and measure how long ranged allies can stay. |
| **Mapuche** · Elite Bolas Rider | -17.0 / -11.9 | -17.2 / -12.0 | -24.8 / -19.0 | Check how long a Bolas Rider pursuit keeps opponents within reach of allies. |
| **Tupi** · Elite Ibirapema Warrior | +12.1 / +9.2 | +12.0 / +9.0 | +18.4 / +15.1 | Compare Ibirapema Warriors spearheading the first wave and following an allied attack. |
| **Saxons** · Elite Hearth Troop | -11.4 / -5.1 | -11.9 / -5.4 | -9.2 / -4.8 | Compare Hearth Troops reinforcing an existing formation and meeting the same enemy alone. |
| **Varangians** · Elite Jarl | +23.3 / +12.5 | +23.2 / +12.4 | +20.0 / +12.6 | Test a late mass of Jarls behind an ally, then let cavalry reach the firing line. |
| **Danes** · Elite Jomsviking | -11.9 / -4.1 | -12.2 / -4.3 | -5.6 / -1.3 | Measure Jomsviking building damage separately from kills earned on the way in. |

## Reproduce the comparison

Run `python modes/ram/review_grid.py --output dist/cba-teams` from the repository root for all 16 sets, including the 35,216 sampled team fights. One round covers 3,844 fights per column. The JSON also contains the three-against-four control without the boost. Use the same seed to change gathering time or how much room the melee lines have. A new seed changes the supporting lineups.

```sh
python modes/ram/muster_review.py --castles 4 --muster 100 --rounds 1 --seed 1212 --fixed-slot frontal
python modes/ram/muster_review.py --castles 4 --muster 60 --rounds 1 --seed 1212 --fixed-slot frontal
python modes/ram/muster_review.py --castles 4 --muster 100 --rounds 1 --seed 1212 --fixed-slot wide
python modes/ram/muster_review.py --castles 4 --muster 180 --rounds 1 --seed 1212 --fixed-slot frontal
python modes/ram/muster_review.py --castles 4 --muster 100 --rounds 1 --seed 816 --fixed-slot frontal
```

The remaining six runs use the same four cases. The width option fits the recorded collision diameters into a fixed front. The population option counts Karambits as half a military slot. The default counts a full slot. In the recorded Malay opening each Karambit occupied one military place and half a lobby slot. The population variant tests sensitivity to that rule.

```sh
python modes/ram/muster_review.py --muster 100 --rounds 1 --seed 1212 --fixed-slot frontal --formation loose
python modes/ram/muster_review.py --muster 100 --rounds 1 --seed 1212 --fixed-slot frontal --formation packed
python modes/ram/muster_review.py --muster 100 --rounds 1 --seed 1212 --fixed-slot frontal --frontage-basis width
python modes/ram/muster_review.py --muster 180 --rounds 1 --seed 1212 --fixed-slot frontal --frontage-basis width
python modes/ram/muster_review.py --muster 180 --rounds 1 --seed 1212 --fixed-slot frontal --cap-basis population
python modes/ram/muster_review.py --muster 180 --rounds 1 --seed 1212 --fixed-slot frontal --frontage-basis width --cap-basis population
```
