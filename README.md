# aoe2modes

A Python build pipeline for **Age of Empires II: Definitive Edition** custom scenarios. Focused on **CBA Hero**-style modes: hero-arena scenarios with automatic wave spawning, castle-as-lives loss conditions, and everything expressed as diffable code rather than binary editor saves.

Built on top of [AoE2ScenarioParser](https://github.com/KSneijders/AoE2ScenarioParser). One `aoe2modes build` command turns a mode's `mode.toml` + `build.py` (+ optional `xs/*.xs`) into a `.aoe2scenario` file the game can load.

## Play CBA with friends

**[Listen to Scorpion Backup](https://github.com/AdomasGaldikas/aoe2modes/releases/download/ram-v0.14.7-speed-v0.3.6/RAM-Scorpion-Backup.mp3)** · In RAM v0.14.7 you hear a horn, the player number and a six-shot volley after deployment. The confirmation prompt stays private and silent. Subscribe to the mode you want to play.

| Age of Empires II DE | What it installs | Lobby data set |
| --- | --- | --- |
| [RAM v0.14.7](https://www.ageofempires.com/mods/details/605347/) | Scenario, Data Mod, voices and sounds | RAM v0.14.7 |
| [RA Speed v0.3.6](https://www.ageofempires.com/mods/details/605143/) | Scenario | Definitive Set |

If you still have RAM v0.13.0, subscribe to the RAM link above. The older entry is unlisted and has its own subscription. Select the data set first, then open the matching Custom Scenario. For a manual installation, use the Windows ZIP below.

[Team balance across 62 civilizations](docs/cba-team-balance.md) · Goths now have a 72 military limit, ten-second waves and native Huskarl HP. On either team, two, three or four players choosing the same civilization add 1, 3 or 6 seconds to their own Castle intervals. The white King reports the adjusted time.

Spain can gather 60 Conquistadors, including Elites. The commander, heroes and support use only lobby space. The base interval is 11 seconds. Scorpion Backup calls six invincible Scorpions for 50 seconds. Their bolts can destroy a Castle in one hit.

- **Scorpion Backup** — Move the Backup King to the mark. Wait for your private prompt, then return that King to the snow within 12 game seconds. Let the prompt expire to cancel. A blocked landing or fewer than six free slots saves the call for a fresh attempt.
- **Builders** — Each new pair moves one tile to the two flags behind your Castles. Select your white King for the living builder count. Use Go to Idle Villager to cycle through available workers.
- **Rear passages** — Use the shortcuts between allied bases, even after a teammate falls. All troops can cross friendly Castle rows, including Trebuchets. The six shortcuts check for enemy intruders once a second and remove them. Attack through the arena.

**[Download RAM v0.14.7 and RA Speed v0.3.6 for Windows without an installer](https://github.com/AdomasGaldikas/aoe2modes/releases/download/ram-v0.14.7-speed-v0.3.6/CBA-RAM-0.14.7-Speed-0.3.6-No-EXE.zip)** · [Release notes and checksums](https://github.com/AdomasGaldikas/aoe2modes/releases/tag/ram-v0.14.7-speed-v0.3.6) · [Printable hero tiers](output/pdf/CBA-Speed-Rush-Hero-Tiers-v0.3.6.pdf)

Close the game and extract the ZIP. Copy the two folders `mods` and `resources` into your numbered profile under `%USERPROFILE%\Games\Age of Empires 2 DE`. Leave your Windows security settings in place. [Full installation instructions](releases/windows-setup/README.md) are available.

Start a fresh Custom Scenario. Select **Definitive Set** for Speed or **local RAM v0.14.7** for RAM. Check that Full Tech Tree is off after choosing the scenario. Use the default AI for computer slots. Both maps include their own [computer player tactics](docs/cba-computer-players.md).

The starting leader gains +5 HP and +3 pierce attack every eight game seconds for as long as they survive. This update still needs live testing. See the [installation guide](releases/windows-setup/README.md) before hosting.

## Build from source

```bash
make setup                              # create .venv and install (editable) with dev extras
aoe2modes list                          # every mode in modes/
aoe2modes build --all                   # build all modes into dist/
aoe2modes build cba_hero --deploy       # build one mode and copy it to the game folder
```

Then in-game: **Single Player → Scenarios**, or host a lobby and pick it under Custom Scenario.

`--deploy` auto-detects the AoE2:DE scenario folder for Steam installs (including Proton on Linux). Override with `AOE2_SCENARIO_DIR` or `--scenario-dir` for non-standard installs.

Requires **Python 3.11+** (uses `tomllib`).

## What's here

The project includes blank, code-defined and decompiled scenarios.

| Mode | Kind | Notes |
| --- | --- | --- |
| [`cba_hero`](modes/cba_hero/) | blank build | 8-player 4v4 hero arena. 45 triggers, 16 units, XS wave clock — everything is Python. The canonical example. |
| [`cba_hero_duel`](modes/cba_hero_duel/) | blank build | 1v1 sudden-death cut of the above, on a smaller map. Same library, different pacing. |
| [`adrenaline_rush`](modes/adrenaline_rush/) | decompiled | King Zalabatta's 4v4 variant with civilization-specific Rush bonuses. |
| [`cba_naval`](modes/cba_naval/) | code-defined | **Naval Admirals v0.5.1** — isolated harbors, automatic fleets, flagship progression, and kill-earned construction. |
| [`cba_royale`](modes/cba_royale/) | code-defined | **Last Caravan v0.1.1 prototype** — 4v4 moving command wagons, randomized shrinking firestorm, teammate rescues, supply objectives and limited construction. [Playable download](releases/cba-royale/v0.1.1/); live DE acceptance and human balance pending. |
| [`big_ytri`](modes/big_ytri/) | decompiled | Big_Ytri's Royal 4v4, decompiled to Python: 2993 triggers, 3314 conditions, 7814 effects, 1123 units, 20736 terrain tiles. `verify` compares 100,857 fields against the original. |
| [`ram`](modes/ram/) | code-defined + Data Mod | **RAM v0.14.7**. Choose the v0.14.7 Data Mod and scenario together. Hold the hill with allies, bank reserve soldiers and use Outpost calls to coordinate with [computer teammates](docs/cba-computer-players.md). |
| [`evolution_alpha`](modes/evolution_alpha/) | code-defined | **CBA Hero 4v4: RA v1.9** — normal RA: automatic Castle armies, eleven Hero tiers, protected team routes, free development, independent Sheep/Penguin controls, Scorpion Backup, center rewards, vote-kicks, cleanup/victory and a compact lowercase combat HUD. [Current work and release gates](docs/ra-audit-plan.md). |
| [`ra_speed`](modes/ra_speed/) | code-defined | **RA Speed v0.3.6**. Follow eleven unlocks in chat and select your white King for a private army report. Double-click either villager to select your villagers together. After 15 game minutes a teammate loss gives survivors 2× movement and 1.8× attack rate for five minutes. Each team has its own active countdown. |
| [`chieftains_4v4`](modes/chieftains_4v4/) | decompiled | Big_Ytri's published Chieftains 2026 4v4 (workshop `469500`) — Royal 4v4 plus the Chieftains/Greece/Three Kingdoms DLC blocks and a team vote-kick. 3184 triggers, 1171 units; `verify` compares 117,824 fields. |
| [`chieftains_ffa`](modes/chieftains_ffa/) | decompiled | The free-for-all cut of the same 2026 release (workshop `469501`): all-enemy diplomacy, no vote-kick. 3151 triggers, 1059 units; `verify` compares 115,299 fields. |

Have everyone check the scenario version in the lobby. For RAM, choose the matching Data Mod from the same installation. A subscribed copy and a copy installed from the Windows ZIP can both appear on one PC.

The [offline field guide and friend bundle](releases/player-guide/README.md) cover the starting commander, all eleven hero unlocks and a four-player Castle wave planner. Pick an enemy to compare one minute of hero arrivals, team volleys or support units. The [specialist review](docs/cba-specialists.md) explains the availability checks and single-hit estimates.

The [team comparison](docs/cba-team-comparison.md) reviews all 62 Castle armies after players gather several waves at home. The [paired comparison](docs/cba-frontline-trial.md) explains the Malay armour and Teuton HP changes in the beta. See the [private game observations](docs/cba-live-checks.md) and [remaining checks](docs/ra-audit-plan.md).

Earlier normal RA and Speed builds are available in [the scenario archive](releases/ra-candidates/).

Three authoring styles are supported:

- **Blank build** — the mode's `build.py` generates the whole scenario from scratch, using helpers in `src/aoe2modes/lib/`. Diffable end-to-end. (`cba_hero`, `cba_hero_duel`)
- **Decompiled** — an existing `.aoe2scenario` has been dumped to Python under `modes/<id>/generated/`, so it rebuilds from source and `aoe2modes verify` proves the output still matches. This is where a reverse-engineered mode should end up. (`big_ytri`, `chieftains_4v4`, `chieftains_ffa`)
- **Code-defined** — the mode has outgrown its origin binary: the Python *is* the scenario, with no `scenario.base` and no `scenario.reference` to verify against. `aoe2modes audit` on the built file is the structural check. (`evolution_alpha`)
- **Base+patch** — the mode loads a real `.aoe2scenario` binary and modifies it in place. The quick intermediate step, but the base stays an opaque blob in git. No mode uses it today.

A decompiled mode rebuilds at the *current* scenario version rather than the original's, because the parser only ships blank templates for v1.57 and v1.58 — `big_ytri` moved from v1.51 to v1.58. The content is unchanged; `verify` reports the v1.55+ fields the older format never had (`execute_on_load`, `caption_string`, `max_units_affected`, `disable_sound`) separately from real differences. Ascendants is different: its maintained Python source is authoritative, `tests/test_evolution_alpha.py` verifies the finished scenario, and `aoe2modes audit --strict` checks the serialized build.

Scaffold a new mode from the template:

```bash
aoe2modes new my_mode
```

## Authoring a mode

Every mode is a folder under `modes/` with two files that split cleanly:

```
modes/my_mode/
├── mode.toml     # settings: map, players, teams, resources, which XS to bundle
├── build.py      # logic: triggers, unit placement, XS injection
├── xs/           # optional: mode-local XS scripts
├── generated/    # optional: `aoe2modes decompile` output, called from build.py
└── README.md     # what the mode is and how it plays
```

Rule of thumb: **anything a non-Python-user could reasonably tune goes in `mode.toml`; anything with logic goes in `build.py`.** Full guide: [`docs/authoring.md`](docs/authoring.md).

## Reverse-engineering an existing scenario

Six CLI commands cover the loop from opaque binary to code-generated mode:

```bash
aoe2modes inspect "input/CBA Hero Royal 4v4 Big_Ytri.aoe2scenario" --triggers
aoe2modes audit "dist/CBA Hero 4v4 RA v1.6.aoe2scenario" --strict
aoe2modes map evolution_alpha --html dist/ascendants-map.html
aoe2modes diff modes/chieftains_4v4/base.aoe2scenario modes/chieftains_ffa/base.aoe2scenario
aoe2modes decompile "input/CBA Hero.aoe2scenario" --out scratch/generated/
aoe2modes verify chieftains_4v4                    # prove a decompiled mode's round trip
pytest tests/test_evolution_alpha.py               # verify the code-defined Ascendants build
```

- **`inspect`** — map size, player count, unit/trigger counts, and (with `--triggers`) the full trigger summary. First look at a scenario.
- **`audit`** — fail on broken trigger/object/variable references, invalid coordinates,
  and immediate unconditional victory/defeat. Scheduling and editor risks such as
  timerless loops, unconditional cleanup, duplicate names, and empty shells are warnings.
- **`map`** — render the map as a self-contained HTML report: a terrain view and a zone view
  (bases, shared arena, gated areas, unreachable islands), the walkable regions with gates
  open and with them shut, terrain and object symmetry against all eight transforms of the
  square, per-player parity, and a distance matrix. `--png [--zones]` writes just the render.
  `inspect` tells you what a scenario contains; `map` tells you what shape it is.
- **`diff`** — compare two scenarios by trigger signature (name + condition/effect types) and report added / removed / reshaped groups. Fastest way to see what changed between versions of the same mode. Auto-orders newest-first (see gotcha below).
- **`decompile`** — read a scenario back as regenerable Python under `modes/<id>/generated/`, chunked into `part_N.py` files. Works by introspecting the parser's factory signatures — the fields a factory accepts are exactly the fields to read back — and only emitting fields that differ from a freshly constructed default.
- **`verify`** — build the decompiled mode into a tempdir, snapshot both it and the original as plain-data dicts, and diff field-by-field. Fields that exist only on the newer version go into a `version_only` bucket rather than reported as differences. This is what makes decompiling trustworthy.

The `input/` folder is where local mod dumps and scenario files go for analysis — not part of the build.

## Project layout

```
aoe2modes/
├── src/aoe2modes/          # the CLI, builder, and shared library
│   ├── cli.py              # build, inspect, audit, map, diff, decompile, verify, and deployment commands
│   ├── builder.py          # build_mode: TOML + build.py → .aoe2scenario
│   ├── config.py           # mode.toml schema and validation
│   ├── context.py          # BuildContext passed to every build(ctx)
│   ├── registry.py         # discover / load / sort modes
│   ├── paths.py            # repo layout + game scenario folder detection
│   ├── toolchain.py        # parser fixups (encoding, xs-check bit)
│   └── lib/                # shared helpers: terrain, spawns, triggers, heroes, xs,
│                           #   plus diff / decompile / verify for reverse-engineering
│                           #   and mapview for the HTML map report
├── modes/                  # one folder per mode; see above
│   └── <id>/generated/     # decompiled modes only — machine-written, excluded from ruff
├── xs/lib/                 # shared XS (util.xs, random.xs)
├── docs/                   # deeper design docs
│   ├── authoring.md        # writing a mode, ctx API, XS bundling
│   ├── cba-hero.md         # what CBA Hero is and how this repo models it
│   └── tooling.md          # why AoE2ScenarioParser; triggers vs XS; alternatives surveyed
├── tests/                  # pytest — every mode must build and round-trip
├── input/                  # (untracked) local mod dumps and scenarios for analysis
├── CLAUDE.md / AGENTS.md   # onboarding for AI coding agents (kept in sync)
└── .claude/skills/         # curated AoE2ScenarioParser reference pinned to 0.8.4
```

## Developing

```bash
make test              # pytest — every mode must build into a file the parser can re-read
make lint              # ruff check .
make fmt               # ruff check --fix .
make clean             # remove dist/ and Python caches
```

No hosted GitHub Actions workflow is committed, so pushes cannot consume runner minutes. Run `make test`, `make lint`, `make build`, and `make check-ascendants` locally before publishing.

## For AI coding agents

The full architecture, gotchas (AoE2ScenarioParser has a real version-state leak and a Windows encoding bug — both worked around in `toolchain.py`), and conventions live in [`CLAUDE.md`](CLAUDE.md) / [`AGENTS.md`](AGENTS.md) (identical content, two filenames so Claude Code, Aider, Codex and others each find their expected file). Version-pinned parser reference material lives under [`.claude/skills/aoe2-scenario-parser/`](.claude/skills/aoe2-scenario-parser/) and is worth reading before trusting any upstream API snippet — the pinned 0.8.4 diverges from ksneijders.github.io in a few named places.

## Further reading

- [`docs/authoring.md`](docs/authoring.md) — writing a mode from scratch.
- [`docs/cba-hero.md`](docs/cba-hero.md) — what CBA Hero is, what mechanics a build has to provide, and how this repo models each one.
- [`docs/tooling.md`](docs/tooling.md) — the landscape of AoE2 scenario tooling, why this repo uses AoE2ScenarioParser, and how DE actually distributes XS.

Ascendants (`modes/evolution_alpha`) has its own documentation set — start with the gameplay or architecture doc depending on what you are here for:

- [`docs/ascendants-gameplay.md`](docs/ascendants-gameplay.md) — the mode as played: sliders, hero tiers, free economy, rewards, walls, vote-kick, victory. No code.
- [`docs/ascendants-architecture.md`](docs/ascendants-architecture.md) — the two source layers, the build pass order, and the fail-closed assertions.
- [`docs/ascendants-xs-runtime.md`](docs/ascendants-xs-runtime.md) — the generated XS runtime, the trigger-variable bridge, and the scenario-color vs lobby-slot identity rule.
- [`docs/ascendants-data-tables.md`](docs/ascendants-data-tables.md) — the civilization tables, hero milestones, the full 0–144 variable registry, and runbooks for changing them.
- [`docs/ascendants-map.md`](docs/ascendants-map.md) — the eight-way transform, the V2 map pass, territory anatomy, and how to read the map report.
- [`docs/ascendants-testing.md`](docs/ascendants-testing.md) — what the build assertions, the test suite, and the audit each prove, and where the engine boundary is.
- [`docs/ascendants-development.md`](docs/ascendants-development.md) — the sole v1.0.3 historical baseline, v1.0.19 candidate, verification layers, and safe issue-fixing loop.
- [`docs/ascendants-control-map.md`](docs/ascendants-control-map.md) — exact color identities, Sheep/Penguin lanes, Castle rows, creation pads, and army/Hero destinations.
- [`docs/ascendants-issue-register.md`](docs/ascendants-issue-register.md) — reports recovered from the publishing task, parser evidence, and the in-game acceptance matrix.
- [AoE2ScenarioParser docs](https://ksneijders.github.io/AoE2ScenarioParser/) — upstream. Ahead of the pinned 0.8.4 in places; the version-pinned reference in `.claude/skills/aoe2-scenario-parser/` calls out the divergences.
- [Castle Blood Automatic — Age of Empires Wiki](https://ageofempires.fandom.com/wiki/Castle_Blood_Automatic) — background on the scenario family this repo is aimed at.
