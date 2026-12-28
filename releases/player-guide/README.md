# Offline CBA field guide for RAM v0.14.6 and Speed v0.3.6

The team planner includes 1, 3 or 6 extra seconds per wave for two, three or four active players sharing a civilization. Add all current teammates for accurate timing. Choose an enemy Castle army to see a mixed response to repeated picks from the [full-army review](../../docs/cba-full-armies.csv). All 62 examples passed eight timed and 18 full-strength tests with simulated Castle troops. The [comparison](../../docs/cba-team-balance.md) explains the limits of these examples.

[Install both maps with File Explorer](https://github.com/AdomasGaldikas/aoe2modes/releases/download/ram-v0.14.6-speed-v0.3.6/CBA-RAM-0.14.6-Speed-0.3.6-No-EXE.zip) and follow [the copy instructions](../windows-setup/README.md#install-by-copying-two-folders). The game-only ZIP includes a text guide. Download the planner separately to use the interactive tables.

Players can open [the offline planner](https://github.com/AdomasGaldikas/aoe2modes/releases/download/ram-v0.14.6-speed-v0.3.6/CBA-Player-Guide.html) directly from the [extracted friends ZIP](https://github.com/AdomasGaldikas/aoe2modes/releases/download/ram-v0.14.6-speed-v0.3.6/CBA-RAM-0.14.6-and-RA-Speed-0.3.6-Friends-Guide-9.zip). It works without an account, a server or a connection to the game. The [one-page hero sheet](../../output/pdf/CBA-Speed-Rush-Hero-Tiers-v0.3.6.pdf) covers all 12 bands.

- **Scorpion Backup** — Move the Backup King to the mark. Wait for your private prompt, then return that King to the snow within 12 game seconds. Let the prompt expire to cancel. A blocked landing or fewer than six free slots saves the call for a fresh attempt.
- **Builders** — Each new pair moves one tile to the two flags behind your Castles. Select your white King for the living builder count. Use Go to Idle Villager to cycle through available workers.
- **Rear passages** — Use the shortcuts between allied bases, even after a teammate falls. All troops can cross friendly Castle rows, including Trebuchets. The six shortcuts check for enemy intruders once a second and remove them. Attack through the arena.
- **Hero tiers** shows every kill band, birth interval and the base HP, attack and range of a new arrival including tier bonuses. Pick a row or enter a personal kill count to see the next threshold. Open **Compare one minute of new heroes** to see how many fit and how much damage their first hits can do against your chosen army. Try 19 and 20 free slots at 1,500 and 2,000 kills against Longbowmen.
- **Castle armies** compares RAM and Speed for each civilization. Enter a Castle soldier target and the surviving Castle count. The planner starts with one commander and no new heroes. Spain has a separate pool of 60 regular and Elite Conquistadors. Other units still need free lobby slots. Open the army settings to change the number gathered, other military, free lobby slots and rate of new heroes. Add up to three allies under **Time a team push**. A blocked group gets an explanation and an optional smaller plan for the team. Only pressing the smaller targets button changes the requested counts.
- **Gathering time** starts from fresh timers with no losses, extra training, travel, blocked pads or hill rewards. Check the military count and next wave on your white King in both modes. A simultaneous hero and Castle wave can compete for the last slot. For Malay the guide tests both one and half a military point per soldier. Each Karambit takes half a lobby slot.
- **Arrive together** uses the length of each army's route to a meeting point and the remaining team Rush time. Check the game clock and send slower groups first. The planner shows how far apart you would arrive by leaving together. See the [worked example](../../docs/cba-approaches.md).
- **Volleys before contact** compares a stationary shooter with one moving back up to twelve tiles between attacks. Pick the team with Rush in the separate matchup menu. The estimate assumes the boost lasts until contact. Only ranged against melee pairs have this comparison.
- **Compare attacks on a Castle** shows the damage each group can deal in one attack on a starting Castle. Pick the defending civilization for its initial HP and range after opening upgrades. Add a Saracen ally to see which ranged units benefit. Wu troops fire once at buildings and three times at soldiers.
- **Support units** compares 97 definitions against each of the 62 Castle units and a Castle. The table estimates a single landed primary hit. The strongest hit may come from a slow, fragile or unavailable unit. Check the ability to train it before planning a team around it.

Under **Time a team push**, the optional match clock converts the wait to a departure time you can copy to team chat. Nothing is sent automatically. Open **Compare your team against an enemy** to see a main hit, every shot from one attack and the total for each requested group. A dash means the requested number is unavailable or uncertain. The calculation includes confirmed attack classes for Khitan and Wei team bonuses once per team. It assumes all shots connect, so spread and movement can reduce the total. Splash, pass-through hits, upgrades and damage over time can raise it.

Leave Full Tech Tree unchecked. The guide includes the [two infantry changes](../../docs/cba-frontline-trial.md), Castle and Imperial Age thresholds and first builder rewards. The [computer player notes](../../docs/cba-computer-players.md) explain how to use the RAM signals.

To [gather heroes and Castle troops at home](../../docs/cba-armies.md#gathering-heroes-with-castle-troops),
leave the Sheep on HOLD and move the Penguin to the first road position.
Its starting position sends heroes 13 tiles farther forward.

## Build

Use the project Python environment with AoE2ScenarioParser. Place the two scenario files named in [Installer.cs](../windows-setup/Installer.cs) under `dist`. This keeps the private beta tied to the correct RAM Data Mod and both scenarios. Refresh the [support table](../../docs/cba-specialists.md#reproduce-the-comparison) when the game dataset changes. The guide reads the written scenario scripts, checks their settings against the [army table](../../docs/cba-armies.md) and checks that the two written hero ladders match. The tactical advice lives in [tactics.json](tactics.json).

```powershell
python releases/player-guide/build.py
```

To print or share the full Speed ladder on a single A4 page, run the command below with a Python environment containing ReportLab. It reads the generated HTML and writes a versioned PDF under `output/pdf/`. The PDF is a separate reference. The installer works without it.

```powershell
python releases/player-guide/hero_sheet.py
```

For the complete friends ZIP, use a project environment with ReportLab and build and test the matching installer on Windows first. Set the installer version and expected hashes to the approved scenario and RAM Data Mod before running the installer build. The bundle command creates a new archive and preserves any previous copy at that path.

```powershell
& .\releases\windows-setup\build.ps1
python -m pytest releases/windows-setup/test_setup.py
python releases/player-guide/build.py --bundle
```

The ZIP ending in `-Friends-Guide-9.zip` in `dist/windows-setup` contains setup, the field guide, printable Speed tier sheet, start instructions and SHA-256 checksums. The build does not publish it or install into a player profile.

## Check

Run `python -m pytest tests/test_ram_support_review.py` to check the stored damage matrix. The optional browser check needs Node.js and `playwright-core` with Chromium. Set `CBA_CHROME` to a Chromium executable if using a separate install. It opens a new headless browser offline and exercises the generated guide without touching AoE II or an existing browser session.

```powershell
python releases/player-guide/verify_muster.py
node releases/player-guide/test_guide.cjs dist/CBA-Player-Guide.html dist/guide-muster-checks.json
```

The Python check verifies all 768 hero streams per map, including the two distinct final pads for each player assignment. It runs the written Castle and hero functions with controlled population readings. It writes 12,096 cases for the browser to compare, covering both modes, all 62 civilizations, both orders of simultaneous births, all hero tiers, one to four Castles and the observed Karambit body count and a half-slot sensitivity check. Compare `dist/cba-gathering.csv` with the [reviewed 100-second table](../../docs/cba-gathering.csv) when changing wave rules. A browser-only run without either argument skips this cross-check.
