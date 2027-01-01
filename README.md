# Powershield windows against every projectile

> **This project was coded entirely with Claude**, Anthropic's AI model, using Claude Code. That covers the pages, the simulation and analysis scripts, the charts, the PDF and this README. A person came up with the project, decided what to measure and how to weigh it, and supplied the replays.

How many frames can you press on and still powershield it? For Super Smash Bros. Melee (NTSC 1.02), against Falco's lasers and the other projectiles you meet in tournament play, with a normal powershield, a Z-powershield (ZPS) and analog presses (ADT).

**Open the pages:**

- **[Simulation](https://swizssbm.github.io/melee-powershield-data/):** every character, stance and distance counts the same, however rare it is in a real match. Only the part about standing, crouching or dashing can count Falco's lasers by how often they are used.
- **[Real replays](https://swizssbm.github.io/melee-powershield-data/matches.html):** 456,773 shield presses from Slippi replays, weighted by what players really ran into. Most of them come from 239,859 ranked matches, with a similar number for every pairing of Platinum, Diamond and Master. The rest come from Cody Schwab's Slippi replays and tournament sets. It also shows what another press would have done: earlier, later, or as a ZPS. Filter by player rating, rank, bracket stage, character, shield health and more.

<img src="charts/simulation/sim1_every_projectile.png" width="420" alt="Simulated windows against every projectile"> <img src="charts/real-matches/match2_skill_level.png" width="420" alt="Windows in real matches by skill level">

| Average working frames | Normal | ZPS | ADT 49 | ADT 94 |
|---|---|---|---|---|
| Falco's lasers, simulation | 1.60 | **3.24** | 1.19 | 1.19 |
| Falco's lasers, simulation, only shots that would hit | 1.59 | **2.55** | 1.26 | 1.32 |
| Falco's lasers, real matches | 1.64 | **2.94** | 1.29 | 1.26 |
| Dr. Mario's pills, simulation | 1.15 | **5.35** | 0.19 | 0.26 |
| Dr. Mario's pills, simulation, only shots that would hit | 1.20 | **4.20** | 0.20 | 0.29 |
| Dr. Mario's pills, real matches (16 characters) | 2.06 | **5.91** | 0.33 | 0.48 |

The main simulation numbers count shots that would hit you **and near misses**: shots that would miss, but that a ZPS with a full shield could still reflect. That definition favors ZPS, so the numbers for shots that would hit are always shown next to them.

In real matches ZPS has about 1.8 times the normal window against Falco's lasers at every rank from Platinum to Master. It is 1.7 times at the rating cutoffs from 1800 to 2700 and 1.9 times in majors down to the top 32. The rating groups only have enough attempts by 10 to 15 characters and the majors by 5 or 6, so part of the difference is which characters they are. Most of the rated attempts are Cody Schwab's own. Both pages can also show the lead as extra frames instead, compare ZPS with ADT 49 or ADT 94, and change how often the ZPS input is landed.

The numbers on this page, the charts and the PDF count every ZPS input as landed. The two pages start at 95% instead, so ZPS is slightly lower there. That is an estimate of the best a person could do with two matching buttons, not a measured rate: in a match, 85 to 90% is more likely even for a top player, and 71% of the 370 ZPS tries in these replays landed.

Of about 273,000 powershield attempts against Falco's lasers in the replays, 38% worked. If every one had been a ZPS on the same frame, 58% would have. Against everything except lasers it goes from 40% to 79%. This assumes the ZPS input itself never fails.

In the ranked matches, attempts against Falco's lasers work about equally often at every rank: 38% for Master, Diamond and Platinum defenders alike. Against everything except lasers the rank matters more: 44%, 39% and 36%.

The height of the laser matters a lot. In the same replays ZPS has about 1.4 times the normal window against Falco's low and very low lasers, 1.8 times against mid ones and 2.8 times against high ones. Both pages can be filtered by height type.

The real replays page also breaks down Falco's short hop lasers by height, by the frame B was pressed and by what they do to the defending character, with the average window for every stance in each group. There is no agreed meaning of low, mid, high, early or late, so you can move those groups yourself. It counts the lasers people shielded against, not every laser that was fired.

“Would another press have worked?” also goes by when the projectile arrived after the press, and a filter keeps only the attempts where it came within 1, 2 or 4 frames. Every chart can be shown as a table with the exact numbers.

For the same lasers it shows when Falco fast fell, frame by frame, by laser height and by laser timing. Frames count from his first one in the air. He can't fast fall before frame 14, but the game also takes a push of the stick from up to 3 frames earlier, so pushes on frames 11 to 14 all begin the fall on 14. The page can count either one. The frame of the stick is only known for Cody Schwab's replays and the tournament sets. The start of the fall is known for the ranked matches too, because it shows in the laser's height. The exception is a B press on frame 1 or 2, where the fall always comes too late to change the height. If you choose only Cody Schwab's replays or only the tournament sets, the page uses the real frames.

It also shows how many of his lasers one press would catch. Falco can fire a short hop laser in 49 ways, and you usually have to choose when to press before you know which one is coming. So about 7,300 real attempts from Cody Schwab's replays and the tournament sets were played again with all 49 timings, with Falco drifting as he really did, straight up, forward or back. When to press depends on the spacing, because a laser flies 5 units a frame. Somebody who goes by how far away he jumps, and whether he is moving away, in place or toward them, catches 9.5 of the 49 with a normal powershield and 16.0 with ZPS. Always pressing on the same frame after his jump catches 6.6 and 11.5, and the best frame for each exact situation 11.8 and 18.9. Ranked matches are not part of this, because the full stick movement in them wasn't kept. How it works and how it was checked is in [`sweep/drift`](sweep/drift/README.md).

Falcos don't use the 49 timings equally. Three of them, B on frame 4, 5 or 6, each with the earliest fast fall, are 77% of the short hop lasers people shielded against, and all 12 with B on frame 4 to 6 are 88%. So both pages can count every laser as often as Falcos use it, or only those three or twelve. Counted by use, the press that goes by his spacing and movement catches 38% of his lasers with a normal powershield and 56% with a ZPS that lands 95% of the time.

The simulation page also compares standing, crouching, dashing toward him and dashing away: the best single press for each character, and what happens to the lasers it doesn't reflect. With ZPS, from 50 units, 21 of the 25 characters can always catch the three most common lasers with one press by dashing away, 15 by dashing toward him, 8 by crouching and none by standing. That is with Falco jumping in place. He can also jump forward or back, from a standstill or out of a dash. One press usually catches more of his lasers when he jumps toward you, and fewer when he jumps back. How that was worked out is in [`sweep/plans`](sweep/plans/README.md).

The same laser can go over a crouching Fox and hit a standing Marth, so both pages can also sort the lasers by what they do to the defending character in that stance: go overhead, hit but too high for a normal powershield, can be reflected by a normal powershield, or hit but too low for one. Crouching, standing, walking, and dashing or running toward or away each have their own list.

The [replay page of the powershield simulator](https://swizssbm.github.io/melee-powershield-simulator/replays.html) has the same charts for your own replays, worked out the same way.

See also the [powershield simulator](https://swizssbm.github.io/melee-powershield-simulator/) ([code](https://github.com/swizssbm/melee-powershield-simulator)), where you can try a press or check your own replays, and the [Dolphin test results](https://github.com/swizssbm/melee-powershield-windows) for Falco's lasers.

## The techniques

- **Normal:** a full press of the shoulder button.
- **ZPS:** hold A, then press Z and the shoulder button together.
- **ADT:** a light press of the trigger, then a full press one frame later. ADT 49 means the light press was at an analog value of 49.

## Simulation or real replays?

The **simulation** set gives all 25 characters, eight stances and every distance the same weight. The stances are standing, crouching, dashing and running, each toward the projectile and away from it.

- **Would hit:** the shot hits somebody who never presses anything.
- **Near miss:** it would miss them, but a ZPS with a full shield could still reflect it on some frame. The near misses stay the same ones when the shield health goes down.
- **Left out:** shots that even ZPS can't reach (14% of the Falco laser cases), and shots that Link's or Young Link's own shield would stop.
- Falco's lasers cover all 47 short hop heights and every frame of a stance.
- Other projectiles were moved to every distance and to every height from 0 to 30 units in steps of 0.1. The averages use the heights where 98% of them reached the defender in the replays. Samus's Charge Shot and homing missile, and Pikachu's Thunder Jolt, had fewer than 70 shots each in the replays used for that, which are the ones from before the ranked matches. So their height ranges are rough.
- Pills, turnips and missiles don't fly one fixed path, so up to 16 different flights of each were copied from replays.

The **real replays** set only uses moments that came up in matches: Cody Schwab's Slippi replays, tournament sets, and ranked matches. Each moment was played again with every technique, for the character that was really there. Unlike the simulation, it keeps moments where the shot is out of reach, so compare the techniques within a set rather than one set with the other.

- The ranked matches are from [melee-ranked-replays](https://huggingface.co/datasets/erickfm/melee-ranked-replays), a collection by erickfm on Hugging Face. 239,859 different matches with Falco, Dr. Mario, Samus, Ice Climbers, Peach, Link or Young Link were searched: 45,953 between two Master players, 32,904 between two Diamond players and 38,672 between two Platinum players, 40,466 between Master and Diamond, 43,191 between Master and Platinum and 38,673 between Diamond and Platinum. The Master and Diamond ones are all it has with those characters. The pairings do not have the same mix of projectiles, so compare them against one projectile at a time.
- Cody Schwab's Slippi replays are 17,086 singles from 2025 and 2026. Some are on other accounts that are very likely his too, going by who is in every game and how the controller is used, and those count as him. The “Defending player” filter covers all his characters, and his tournament sets as well.
- The ranked replays have no names. Each side of each match counts as a different player there, which makes the margins somewhat too small.
- Nobody can see what a player meant to do, so each press counts by how likely it was a powershield attempt, from 0 to 100%. Together they add up to about 303,000 attempts, 293,000 of them ranked. Cody Schwab made about 7,100 of the others.
- Two kinds of presses are known. A **ZPS try** always counts in full, even when it failed: A held, with Z and the shoulder button up to 6 frames apart. A light shield with no full press and no Z is an ordinary shield and never counts, and the likelihood compares every other press with those.
- The likelihood learns nothing from the ZPS tries. Hardly anyone uses ZPS: 370 of about 303,000 attempts were ZPS tries (0.12%), 52 of them by one player in a single match. So they mostly show how a few players time ZPS, not what other attempts look like.
- For every other press it goes by how close it was to contact and what came before it, such as when that Falco usually fires after jumping and whether there were 16 frames to react.
- On ranked matches the model had not seen, ZPS tries scored 91% on average against Falco's lasers and known ordinary shields 47%, because nearly every shield near a laser lands close to contact. Against slower projectiles, known ordinary shields scored 15% and all other presses 24%, and there are too few ZPS tries against those to check with. Fox's lasers and boomerangs have few presses and are the hardest to judge.
- The ranked model has the defender's rank as one of its clues. The other replays use it too, except against Falco's lasers. There they have a model of their own, which described matches it had not seen better.
- Failed ZPS tries are their own group: 28% of the 256 tries against Falco's lasers and 32% of the 114 against other projectiles missed the shared frame.
- Singles only. With two opponents a shield may be meant for the other one, so doubles and other four-player games are left out.
- Every group has both players' presses. In Cody Schwab's Slippi replays, about 77% of the attempts are his own.
- Presses made after the projectile already hit are left out, because no technique could have saved them.
- The “give or take” margins are worked out player by player. Cody Schwab made many of these presses, and a thousand presses by one person say more about that person than about everybody else.
- “Would another press have worked?” plays real attempts again with the press up to 5 frames earlier or later, as a normal powershield and as a ZPS. Everything else stays as it happened.
- “How often would it work for you?” turns the windows into a chance to succeed, for presses that spread more or less around the best frame to aim for. Presses that come too late count as failures there. The spreads given are estimates from the early half of their presses, because late ones aren't in the list.
- “Every moment at every value” plays each moment again at 12 shield healths, so only the shield changes. The ranked matches use a sample for that.
- Every character's number comes from that character's own attempts only. The average then counts all characters the same, so Fox and Marth, who have the most attempts, do not decide it. Characters with fewer than 20 attempts are left out of the average, and numbers from fewer than 50 are marked as rough. The files in `data/` also have the windows of all 25 characters for every moment.

## How accurate is it?

The simulator gave the same answer as the real match in 99.8% of 425,168 presses from the ranked matches, against every kind of projectile. In Cody Schwab's Slippi replays and the tournament sets it is 99.9% of 14,136. For moments from real matches it starts from what the defender did in the 70 frames before the press, because a landing or a crouch can let a laser's front pass over them while its tail still reaches their shield.

Which of Falco's lasers hit, pass by or get stopped by Link's shield was also compared with a test in the real game: 4,622 of 4,670 agree. 47 of the other 48 are dashes that had already turned into runs in that test, and one is unexplained (Donkey Kong dashing away).

Not covered: Sheik's needles, Mewtwo's Shadow Ball, Pikachu's Thunder, thrown items such as Mr. Saturn, beam swords and Bob-ombs, and Yoshi as the defender. Ice Climbers are simulated as Popo alone. Some projectiles have few attempts, so check the number of attempts next to each result.

## What's here

| File | What it is |
|---|---|
| `index.html`, `matches.html` | the two pages. To use them offline, download this repository and open either one |
| [`powershield-windows-every-projectile.pdf`](powershield-windows-every-projectile.pdf) | all 34 charts in one PDF |
| `charts/simulation/` | 28 charts: every projectile, every character, shield health and ADT values, 30 stances, which of Falco's 47 lasers each character can reflect (one sheet per stance), and one sheet per projectile |
| `charts/real-matches/` | 6 charts: every projectile, skill level, every character, what defenders were doing, what happened to the attempts, and the same by what was pressed |
| `data/simulation_summary.csv` | simulated averages by projectile, character and stance, at full shield health: with near misses, only shots that would hit, and only near misses |
| `data/simulation_windows.npz` | the simulation by projectile, character, stance, technique and shield health, and by height |
| `data/falco_height_breakdown.csv` | each of Falco's 47 lasers for each character and stance: whether it hits always, sometimes or never, and whether a normal powershield or ZPS can reflect it |
| `data/falco_height_totals.csv` | the same, counted per character and stance |
| `data/match_weighted_summary.csv` | real-match averages by projectile and character, with the number of attempts by each |
| `data/real_situations.csv` | the 14,189 presses from Cody Schwab's Slippi replays and tournament sets, one row each |
| `data/real_situations_windows.npz` | the window for each of those rows, for 25 characters and 19 techniques |
| `data/ranked_situations.csv.gz` | the 442,584 presses from ranked matches, one row each. pandas reads it as it is, 7-Zip opens it |
| `data/ranked_windows.npz`, `ranked_windows_2.npz` to `ranked_windows_6.npz` | the window for each of those rows, up to 80,000 rows in each file (`first_row` says where it starts, counted from 0), for 25 characters and normal, ZPS, ADT 49, ADT 94 and ADT as pressed. Stored as codes: frames = 32 × (code ÷ 254)² |
| `data/falco_windows_*.npz` | every ADT value and shield health for each of Falco's lasers, five characters per file |
| `chart_scripts/` | `python chart_scripts/draw_charts.py` redraws every chart and the PDF (needs `numpy`, `pandas` and `matplotlib`) |
| `sweep/` | the scripts that did the simulating and counting. `sweep/near/` is the simulation with near misses, `sweep/ranked/` the ranked matches, `sweep/drift/` how many of Falco's timings one press catches, `sweep/plans/` the best press when you stand, crouch or dash, `sweep/named/` Cody Schwab's replays and the tournament sets |

There are no game files or replays here. Player names are left out, apart from Cody Schwab. Ratings are rounded down to the cutoffs the page uses.

### Columns in `real_situations.csv`

| Column | Meaning |
|---|---|
| `source`, `replay` | where the replay came from, and a made-up number for it |
| `defending_player` | Cody Schwab, on any character. Blank = somebody else |
| `defender_elo_at_least`, `attacker_elo_at_least` | 1800, 2000, 2200, 2500 or 2700. 0 = under 1800, blank = unknown |
| `major_top_n` | how deep in a major: 16 means both players were sure of at least 16th place. 999 = earlier in a major |
| `stance`, `action_state`, `action_frame` | what the defender was doing on the frame before the press |
| `speed_share`, `stick_x` | speed as a share of the character's top speed, and the stick |
| `projectile_height` | height in game units when it reaches the defender |
| `technique` | normal, zps, adt, or failed_zps when Z and the shoulder button landed on different frames |
| `failed_zps_first_button`, `failed_zps_frames_apart` | for a failed ZPS: which button came first, and by how many frames |
| `analog_value` | the light press, for ADT. Blank for other presses |
| `attempt_likelihood` | how likely the press was a powershield attempt, 0 to 1 |
| `falco_b_frame`, `falco_stick_down_frame`, `falco_fast_fall_frame` | for Falco's short hop lasers: the frame he pressed B, pushed the stick down for a fast fall, and began to fast fall, counted from his first frame in the air. 0 = no fast fall, blank = another projectile or not a short hop laser. Not in the ranked file |
| `it_worked`, `zps_would_have_worked` | what really happened, and whether ZPS on the same frame would have reflected it |

`ranked_situations.csv.gz` has the same columns where it can. Instead of ratings it has `defender_rank` and `attacker_rank`, `match` is a made-up number for the match, and `port` tells its two players apart. A likelihood of 0 means the press was almost certainly an ordinary shield. The page leaves those out.

### Reading the simulation file

```python
import numpy as np
w = np.load("data/simulation_windows.npz")
shots, frames = w["shots"], w["frames"]  # projectile x character x stance x (would hit, near miss), and the same with technique x shield health
k = list(w["projectiles"]).index("Falco's laser")
n, f = shots[k][:, :, None], frames[k][:, :, :, 0]  # 0 = full shield
print(((n * f).sum(-1) / n.sum(-1)).mean((0, 1)))   # normal, ZPS, ADT 49, ADT 94
```

`shots` says how much of the average each group makes up. `laser_frames` has every shield health from 1 to 60 for Falco's and Fox's lasers, `height_shots` and `height_frames` have the 0.1-unit heights, and `finer_shots` and `finer_frames` have 30 more stances against Falco's lasers, such as walking, turning and landing.

### Reading the full Falco tables

```python
import numpy as np
t = np.load("data/falco_windows_3_link_to_mewtwo.npz")
frames = t["hundredths"] / 100          # character x stance x laser (1 = highest) x way
ways = list(t["ways"])                  # "zps|60" = ZPS at 60 shield health, "adt49|30", ...
print(t["characters"], frames[0, 0, :, ways.index("zps|60")])
```

These tables use six stances and average over every laser, including the ones that fly past out of reach, so they come out lower than the simulation file. Shield health runs from 1 to 60 for normal, ZPS, ADT 49, 70, 94 and 140, and in steps of 5 for every ADT value from 43 to 140.

### The scripts in `sweep/`

They are here to show how it was done, not as a ready-made tool. They need the simulator with its character data as files, and that data belongs to the game, so it can't be included. They also need your own replays, and Python 3.12 or newer. `sweep.js` is the fast version of the simulator: instead of playing one laser position at a time, it works out the whole stretch of positions where a press reflects. `real.js` starts it from the recorded frames of a real match, and `realcheck.py` compares the results with what happened in that match. `cover.js` builds on it and sorts shots into would hit, near miss and out of reach. `likely.py` is the attempt likelihood, `likelytest.py` its test on unseen replays, `weigh.py` the match weighting.

## Credits

- Tournament game data files sourced from Lucky Stats, https://luckystats.gg, along with player ratings and set details. Its tournament data comes from [start.gg](https://www.start.gg) and [parry.gg](https://parry.gg).
- Which tournaments count as majors follows [Liquipedia](https://liquipedia.net/smash/Major_Tournaments/Melee).

- Ranked matches: [melee-ranked-replays](https://huggingface.co/datasets/erickfm/melee-ranked-replays) by erickfm, MIT license.

## License

[MIT-0](LICENSE): use, change and share the pages, scripts, charts and results however you like, no credit needed. Two exceptions: ratings and tournament details come from the sources above, so credit them if you pass those on, and the Inter font in `chart_scripts/fonts` has its own free license, the [SIL Open Font License 1.1](https://openfontlicense.org).

Not affiliated with Nintendo, HAL Laboratory or Lucky Stats.
