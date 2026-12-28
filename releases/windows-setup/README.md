# CBA beta for Windows

**[Download both modes without an installer](https://github.com/AdomasGaldikas/aoe2modes/releases/download/ram-v0.14.6-speed-v0.3.6/CBA-RAM-0.14.6-Speed-0.3.6-No-EXE.zip)** · [ZIP checksum](https://github.com/AdomasGaldikas/aoe2modes/releases/download/ram-v0.14.6-speed-v0.3.6/CBA-RAM-0.14.6-Speed-0.3.6-No-EXE.zip.sha256)

## Install by copying two folders

This ZIP contains RAM v0.14.6 and RA Speed v0.3.6. It needs only File Explorer. If Windows blocks the unsigned setup, use this download and leave the protection settings in place.

1. On a new PC, open AoE II DE once to create the profile. Close the game. Right-click the ZIP and choose **Extract All**.
2. Copy the two folders **mods** and **resources** from the extracted folder.
3. Paste `%USERPROFILE%\Games\Age of Empires 2 DE` into the File Explorer address bar. Open the numbered folder for your game account and paste both folders there. Merge folders and skip any conflicting files while you check for existing copies.
4. Check that `mods\local\RAM-v0.14.6\info.json` and both maps under `resources\_common\scenario` are directly inside that numbered profile. All original Steam game files stay in place.
5. Use the [data sets and scenarios below](#playing). The [optional offline planner](../player-guide/README.md) is a separate download.

## Optional Windows setup

[Download Friends Guide 9](https://github.com/AdomasGaldikas/aoe2modes/releases/download/ram-v0.14.6-speed-v0.3.6/CBA-RAM-0.14.6-and-RA-Speed-0.3.6-Friends-Guide-9.zip) · [Release notes and checksums](https://github.com/AdomasGaldikas/aoe2modes/releases/tag/ram-v0.14.6-speed-v0.3.6)

Friends Guide 9 pairs RAM v0.14.6 with RA Speed v0.3.6. The ZIP contains the installer, instructions, offline HTML planner, a one-page Speed hero reference and SHA-256 checksums. It leaves the previous public pair and earlier friend bundles intact. No separate AI files are needed.

- **Scorpion Backup** — Move the Backup King to the mark. Wait for your private prompt, then return that King to the snow within 12 game seconds. Let the prompt expire to cancel. A blocked landing or fewer than six free slots saves the call for a fresh attempt.
- **Builders** — Each new pair moves one tile to the two flags behind your Castles. Select your white King for the living builder count. Use Go to Idle Villager to cycle through available workers.
- **Rear passages** — Use the shortcuts between allied bases, even after a teammate falls. All troops can cross friendly Castle rows, including Trebuchets. The six shortcuts check for enemy intruders once a second and remove them. Attack through the arena.

## Picking a team

Different civilizations keep the fastest wave timing. Players sharing a civilization on one side add one, three or six seconds to their own waves for two, three or four matching picks. Check the white King for the current interval or try the [team guide](../../docs/cba-team-balance.md).

## Playing

1. If you picked Friends Guide 9 with the unsigned installer, extract it and close AoE II DE before selecting your numbered profile in Setup. Skip this step if you already copied the two folders.
2. Start a fresh Custom Scenario in Skirmish. Pick the data set and the exact scenario version below. Keep Full Tech Tree unchecked. Choose the default AI for computer players.
3. Leave the Sheep on HOLD and recruit several waves before attacking. The white King reports the next wave, army space and progress toward ages and heroes. In RAM the signal Outposts also give orders to [computer teammates](../../docs/cba-computer-players.md).

| Mode | Data set | Scenario |
|---|---|---|
| RA Speed | Definitive Set | CBA Hero 4v4 RA Speed v0.3.6 |
| RAM | Local RAM v0.14.6 | CBA Hero 4v4 RAM v0.14.6 |

If several RAM entries look alike, hover over each Data Mod name to see the full version. Choose the local v0.14.6 entry and wait for the data to load. Check Full Tech Tree again after selecting the scenario because the game can turn it back on.

Start a fresh match to keep gaining 5 HP and 3 pierce attack every eight game seconds while your starting commander survives. Older saves keep their original rules. For a private lobby, use the same build across the team. Network play still needs a separate check.

Setup installs a scenario in the profile's `resources/_common/scenario` folder for each selected mode. RAM also adds its versioned folder under `mods/local`. Each payload is checked before installation. A different file at the same path stops the install. Running Setup again preserves identical files and the known game rewrite of RAM's metadata. To remove just this build, close the game and move only the matching versioned scenarios and local mod folder to a backup outside the game profile.

## Building and checking

With the matching Speed and RAM scenarios and RAM mixed-content ZIP in `dist`, run `python releases/windows-setup/copy_bundle.py` to create the copy-only ZIP and its checksum in `dist/windows-setup`. The script reads the versions and payload hashes from `Installer.cs` and runs without a compiled setup file. Run `python -m pytest releases/windows-setup/test_copy_bundle.py` for the copy-only tests.

For the optional executable, use the maintained project root and Python environment on Windows. Build both scenarios and the RAM mixed-content archive first. The installer checksums in `Installer.cs` and `build.ps1` must refer to that exact pair. The Windows build uses the installed .NET Framework compiler. The guide needs ReportLab and the browser checks need Playwright with Chromium.

```powershell
pwsh -NoProfile -ExecutionPolicy Bypass -File releases/windows-setup/build.ps1
python -m pytest releases/windows-setup
python releases/player-guide/verify_muster.py
python releases/player-guide/build.py --bundle
node releases/player-guide/test_guide.cjs dist/CBA-Player-Guide.html dist/guide-muster-checks.json
```

The ZIP is under `dist/windows-setup`. See the [guide build notes](../player-guide/README.md) for data refreshes. The installer tests create their own temporary profiles. The command-line entry point accepts `--profile <numbered profile folder>` and optionally `--ram-only` or `--speed-only`.
