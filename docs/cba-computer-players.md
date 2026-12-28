# Playing with computer teammates

Choose the default AI in each computer slot and start a fresh match. RAM v0.14.7 and RA Speed v0.3.6 include the AI in the scenario. Use the local RAM Data Mod with its matching scenario, or the Definitive Set for Speed. Leave Full Tech Tree unchecked. A custom AI selected separately can issue its own orders.

## Plan the first push

Leave the Sheep on HOLD to build up several waves. Move the Penguin to the first road position to gather heroes by your Castle army. Select the white King to check the next wave, military space and personal milestones. Deselect for three seconds before checking again. The Backup King on the island is separate.

Computer players normally wait for 57% of their civilization's Castle limit, rounded up and bounded to 14–32 fighters. A computer can wait another 16 game seconds for an ally close to joining the same attack. It sends fresh troops in groups while the first army fights. The starting commander is counted but held back to protect the base during the first four minutes.

- **Two Castles left or fewer** reduces the target to at most 16. A long wait over 105 seconds allows a group of nine to leave. Rush reduces the usual target to three quarters, rounded up.
- **An attack at home** takes priority. A computer can send even a small group against an immediate threat. It checks for a serious incursion or siege twice, four to eight game seconds apart. A passing scout cannot spend its one Scorpion Backup. The call needs six open pads and six free population slots.
- **A weakened enemy** can attract a second army. Computers approach on two flanks, use scouts to choose a gate, target exposed Castles and redirect after a Castle falls. When the front stalls, some fighters can attack a second gate. One computer can contest the centre while others push.
- **Starting commander** can join an established attack after 4:00 when at least twelve fighters are away and at least eight allies have reached the target area. It heads home below half health. New hero waves fight with the main army.
- **No voluntary resignation** is built into this AI. One original Castle at one HP still counts. Normal defeat and victory rules remain in force, including the end of a match when one team has no opponents.

## RAM signals

Select an Outpost on your signal island. Deselect and reselect to repeat the call after the 12-second personal cooldown. Use the number matching the player's colour. The windows below use game seconds.

| Example for P1 | Request | Computer response |
|---|---|---|
| HELP P1 | Defend my gate | Available allies with at least ten fighters prioritise your gate for 45 seconds. |
| ATTACK P5 | Focus enemy P5 | Prioritise P5 for 100 seconds and assemble at most 16 fighters before leaving. |
| REGROUP P2 | Bring P2 back | P2 pulls back for up to 42 seconds. P3 and P4 keep their own orders. |

A computer under attack may defend its own home first. Without an explicit call the closest available computer can relieve a teammate while others keep pressure on the enemy. Speed has automatic cooperation without the RAM Outposts.

## Construction stays at home

Each player has four designated plots between their original Castle row and their gates. Computer villagers can attempt a Barracks, Siege Workshop, Archery Range and Stable only on those plots. They leave a central route open. If a plot is blocked they move on to the other home plots and try again later. They can repair their own Castles, gates and unfinished buildings. Moving an army to an ally's base never opens that land for construction. This restriction applies to computer orders. Human building choices stay unchanged.

When enemies break into the yard, exposed computer builders withdraw toward their own rear flags. They resume work when the yard clears. Goths wait until Imperial Age to build a Barracks. Newly earned villagers of human players receive one short move to the flags. The computer never takes over their orders.

Computers use the normal builder rewards, age checks, research, training and population limits. They can ask for siege support, spears against cavalry or skirmishers against ranged pressure when the matching buildings and units are available. Orders can still fail or be delayed by the engine.

## What was checked

In the [two earlier games with the friends builds](cba-live-checks.md#private-beta-session-on-the-distributed-maps), the Speed computer in purple kept fighting until its last Castle reached zero HP. Orange built all four production buildings inside its courtyard. In RAM, Red built a Barracks and Siege Workshop, then started an Archery Range inside its own walls. Three allied computers helped bring down a Castle after the human player's Knights died. The [audit plan](ra-audit-plan.md) lists the remaining human and network checks.

The [embedded personality](../modes/cba-tactician.per) suppresses autonomous random-map behaviour. The [scenario orders](../modes/cba-tactician.xs) use synchronised player colours, original Castle references and surviving owners. A human seat, a retired or closed seat, a lost player or a mismatched identity receives no AI orders. The [geometry builder](../src/aoe2modes/lib/cba_ai.py) rejects unexpected Castle positions and blocked starting plots.

The tests compile the orders extracted from the written maps against controlled game readings. They cover all 256 combinations of human and computer seats, all eight orientations, reversed player identities, both sides of the gate, a blocked plot, foreign workers and structures, home defence, Castle losses, ally requests and the transition from siege to a new target.

```powershell
python -m pytest tests/test_ra_speed.py tests/test_ram.py -k "computers or staged_mixed_forces"
```
