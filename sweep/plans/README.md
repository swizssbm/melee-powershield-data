# Should you stand, crouch or dash against Falco's short hop lasers?

Falco short hops in place. The defender stands, crouches, dashes toward him or dashes away, and presses on one frame. What happens to each of his 49 lasers? The result is `plan-data.js` for the simulation page (drawn by `planview.js`).

- `sweep/plans.js` does one press against one laser: reflected, flies past, caught by Link's own shield, hits the shield, or hits the defender. All four techniques at once. The shield stays up until the laser is gone.
- `plans_run.js` tries every press frame, and for a dash every frame to start it on, and keeps the best one for every character, spacing, technique and choice of lasers.

## Steps

Run in a working folder that has `cdplib.py`.

1. `mkpage.py <melee-ps folder>` writes `page.html`.
2. `timings.py` (in the melee-ps folder) writes `simulator/js/timings.js`: how often Falcos use each timing, by every short hop laser people shielded against (each by how likely the press was an attempt). Both replay pages use it too. `mix.json` has the same shares for step 3.
3. `plans_run.py <port> <part> <parts> low`, three at a time, about 2.5 minutes. Needs `plans_run.js` next to it as `run.js`. Writes `out/<character>.json`.
4. `planpack.py <melee-ps folder>` writes `window-explorer/plan-data.js` (84 kB).

## How it was counted

- Falco's jump has no drift. Spacing is measured from him to the defender when he jumps: 30 to 90 units in steps of 10, each the average of five spots one unit apart. That covers every place a laser can be in, because it moves 5 units a frame.
- Standing and crouching are averaged over 20 moments of the idle animation.
- A shield needs the fifth frame of a dash toward him, or the second of a dash away. The defender stays at least 20 units from him, or moves away at most 40.
- Full shield. Ice Climbers without Nana.
- "The three" are B on frame 4, 5 and 6, each with a fast fall on frame 14. They are 77.1% of the lasers people shielded against. All 12 timings with B on 4 to 6 are 88.1%.

## Checks

- `exact.py <port> <characters> low`: the same press in `plans.js` and in the exact simulator. 17 characters. The same outcome in 99.1% of 66,402 cases. Nearly all the others are about what happens to a laser that is not reflected.
- `plcheck.py <port> <melee-ps folder> low`, then `plcomp.py <melee-ps folder>`: 384 settings of the page against `out/`, worked out separately. All 24,576 numbers match.
- Against the older tables (`windows_corrected.csv`, measured in Dolphin, and `jump_dashes.csv`) for the three lasers with one press: everybody who could do it there can do it here, with two exceptions that have a reason. Mr. Game & Watch's only way was a press on the first dash frame, where a shield doesn't come out. And Ice Climbers could not do it there dashing away, because Nana took two of the three lasers. With Nana in the simulator the old rows come back.
