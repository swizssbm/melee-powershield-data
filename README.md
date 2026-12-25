# Powershield windows against every projectile

> **This project was coded entirely with Claude**, Anthropic's AI model, using Claude Code. That covers the pages, the simulation and analysis scripts, the charts, the PDF and this README. A person came up with the project, decided what to measure and how to weigh it, and supplied the replays.

How many frames can you press on and still powershield it? For Super Smash Bros. Melee (NTSC 1.02), against Falco's lasers and the other projectiles you meet in tournament play, with a normal powershield, a Z-powershield (ZPS) and analog presses (ADT).

**Open the pages:**

- **[Simulation](https://swizssbm.github.io/melee-powershield-data/):** every situation counts the same, however rare it is in a real match.
- **[Real replays](https://swizssbm.github.io/melee-powershield-data/matches.html):** 15,257 shield presses from Slippi replays, weighted by what players really ran into. Filter by player rating, bracket stage, character and more.

<img src="charts/simulation/sim1_every_projectile.png" width="420" alt="Simulated windows against every projectile"> <img src="charts/real-matches/match2_skill_level.png" width="420" alt="Windows in real matches by skill level">

| Average working frames | Normal | ZPS | ADT 49 | ADT 94 |
|---|---|---|---|---|
| Falco's lasers, simulation | 1.37 | **2.76** | 1.08 | 1.05 |
| Falco's lasers, real matches | 1.44 | **2.69** | 1.21 | 1.17 |
| Dr. Mario's pills, simulation | 0.89 | **3.57** | 0.26 | 0.37 |
| Dr. Mario's pills, real matches | 1.36 | **4.33** | 0.24 | 0.31 |

In real matches ZPS has 1.8 to 1.9 times the normal window against Falco's lasers at every rating cutoff from 1800 to 2700, and down to the top 8 of majors.

See also the [powershield simulator](https://swizssbm.github.io/melee-powershield-simulator/) ([code](https://github.com/swizssbm/melee-powershield-simulator)), where you can try a press or check your own replays, and the [Dolphin test results](https://github.com/swizssbm/melee-powershield-windows) for Falco's lasers.

## The techniques

- **Normal:** a full press of the shoulder button.
- **ZPS:** hold A, then press Z and the shoulder button together.
- **ADT:** a light press of the trigger, then a full press one frame later. ADT 49 means the light press was at an analog value of 49.

## Simulation or real replays?

The **simulation** set gives all 25 characters, six stances and every height the same weight. The stances are standing, crouching, dashing toward and away, and running toward and away. Falco's lasers cover all 47 short hop heights. Other projectiles were moved to every distance where they would hit somebody who does nothing. Pills, turnips and missiles don't fly one fixed path, so up to 16 different flights of each were copied from replays.

The **real replays** set only uses moments that came up in matches: Swiz's Slippi folder, Cody Schwab's Slippi replays, and tournament sets. Each moment was played again with every technique and all 25 characters.

- Nobody can see what a player meant to do, so each press counts by how likely it was a powershield attempt, from 0 to 100%. Together they add up to about 12,719 attempts.
- The likelihood comes from how early the press was and what came before it, such as when that Falco usually fires after jumping and whether there were 16 frames to react.
- Presses made after the projectile already hit are left out, because no technique could have saved them.
- The average is balanced, so a character with many attempts does not decide it. Each character uses its own attempts plus the shared mix, which counts as much as 100 attempts.

## How accurate is it?

The simulator gave the same answer as the real match in 99.0% of 10,380 Falco laser presses and 98.8% of 4,048 presses against other projectiles. Most of those lasers come from Swiz's Slippi folder. In everyone else's replays it is 97.0% of 2,056. The misses are mostly presses at the very edge of a window.

Not covered: Sheik's needles, Mewtwo's Shadow Ball, Pikachu's Thunder, thrown items such as Mr. Saturn, beam swords and Bob-ombs, and Yoshi as the defender. Ice Climbers are simulated as Popo alone. Projectiles other than lasers have few tournament attempts, so check the number of attempts next to each result.

## What's here

| File | What it is |
|---|---|
| `index.html`, `matches.html` | the two pages. To use them offline, download this repository and open either one |
| [`powershield-windows-every-projectile.pdf`](powershield-windows-every-projectile.pdf) | all 25 charts in one PDF |
| `charts/simulation/` | 20 charts: every projectile, every character, shield health and ADT values, every stance, and one sheet per projectile |
| `charts/real-matches/` | 5 charts: every projectile, skill level, every character, what defenders were doing, and what happened to the attempts |
| `data/simulation_summary.csv` | simulated averages by projectile, character and stance, at full shield health |
| `data/match_weighted_summary.csv` | real-match averages by projectile and character |
| `data/real_situations.csv` | the 15,257 presses, one row each |
| `data/real_situations_windows.npz` | the window for each of those rows, for 25 characters and 19 techniques |
| `data/falco_windows_*.npz` | the full tables for Falco's lasers, five characters per file |
| `data/projectiles_by_height.npz` | the other projectiles by hit height, stance, character and shield health |
| `data/falco_equal_weight.json` | the averages behind two of the charts |
| `chart_scripts/` | `python chart_scripts/draw_charts.py` redraws every chart and the PDF (needs `numpy`, `pandas` and `matplotlib`) |
| `sweep/` | the scripts that did the simulating and counting |

There are no game files or replays here. Player names are left out, apart from the two people the replay groups are named after and three well-known players on their main characters. Ratings are rounded down to the cutoffs the page uses.

### Columns in `real_situations.csv`

| Column | Meaning |
|---|---|
| `source`, `replay` | where the replay came from, and a made-up number for it |
| `defending_player` | Cody Schwab, Zain or Hungrybox, only on their main character |
| `defender_elo_at_least`, `attacker_elo_at_least` | 1800, 2000, 2200, 2500 or 2700. 0 = under 1800, blank = unknown |
| `major_top_n` | how deep in a major: 16 means both players were sure of at least 16th place. 999 = earlier in a major |
| `stance`, `action_state`, `action_frame` | what the defender was doing on the frame before the press |
| `speed_share`, `stick_x` | speed as a share of the character's top speed, and the stick |
| `projectile_height` | height in game units when it reaches the defender |
| `analog_value` | the light press, for ADT |
| `attempt_likelihood` | how likely the press was a powershield attempt, 0 to 1 |
| `it_worked`, `zps_would_have_worked` | what really happened, and whether ZPS on the same frame would have reflected it |
| `counted_by_the_old_rule` | counted by the first, simpler rule: anything up to 15 frames early |

### Reading the full Falco tables

```python
import numpy as np
t = np.load("data/falco_windows_3_link_to_mewtwo.npz")
frames = t["hundredths"] / 100          # character x stance x laser (1 = highest) x way
ways = list(t["ways"])                  # "zps|60" = ZPS at 60 shield health, "adt49|30", ...
print(t["characters"], frames[0, 0, :, ways.index("zps|60")])
```

Shield health runs from 1 to 60 for normal, ZPS, ADT 49, 70, 94 and 140, and in steps of 5 for every ADT value from 43 to 140.

### The scripts in `sweep/`

They are here to show how it was done, not as a ready-made tool. They need the simulator with its character data as files, and that data belongs to the game, so it can't be included. They also need your own replays, and Python 3.12 or newer. `sweep.js` is the fast version of the simulator: instead of playing one laser position at a time, it works out the whole stretch of positions where a press reflects. `likely.py` is the attempt likelihood, `weigh.py` the match weighting.

## Credits

- Tournament game data files sourced from Lucky Stats, https://luckystats.gg, along with player ratings and set details. Its tournament data comes from [start.gg](https://www.start.gg) and [parry.gg](https://parry.gg).
- Which tournaments count as majors follows [Liquipedia](https://liquipedia.net/smash/Major_Tournaments/Melee).

## License

[MIT-0](LICENSE): use, change and share the pages, scripts, charts and results however you like, no credit needed. Two exceptions: ratings and tournament details come from the sources above, so credit them if you pass those on, and the Inter font in `chart_scripts/fonts` has its own free license, the [SIL Open Font License 1.1](https://openfontlicense.org).

Not affiliated with Nintendo, HAL Laboratory or Lucky Stats.
