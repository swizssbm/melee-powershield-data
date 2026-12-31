# How many of Falco's short hop lasers one press catches, in real situations

Every real short hop laser somebody shielded against is played again with all 49 timings and four ways to drift. For each one the result is which press frames would have reflected it, with a normal powershield, ZPS, ADT 49 and ADT 94. The result is `coverage-data.js` for the real replays page.

The parts that do the work are in the simulator, because its replay page does the same live:

- `drift.js`: reads Falco's jump from a replay, changes his stick to another timing, and moves him with the game's air movement.
- `coverage.js`: the defender from the recorded frames before the press, and every press frame that reflects each timing.
- `coverview.js`: adds the answers up and draws them. The data site has a copy. `tools/build_fast.py` makes both copies, and `build_public.py` prints CHECK if one is out of date.

## Steps

Run in a working folder that has `page.html` (an empty page with these scripts in this order: engine, sim, trial, data/common, heights, items, mods, slp, likely, shots, replay, shift, drift, then sweep.js and real.js, then coverage), `cdplib.py`, `games.json` (Cody Schwab's folder, see `../named`) and `zips2.json`, `zips3.json` (tournament sets).

1. `cov.py <port> <part> <parts> low`, three at a time, about 6 minutes. Writes `cov_<part>.json`.
2. `covs.py` joins them as `cov.npz` and compares every press at its real timing with the match.
3. `moves.py <melee-ps folder>` prints the best frames per movement (`AT` in `coverview.js`) and says so when the page has others.
4. `coverpack.py <melee-ps folder>` writes `window-explorer/coverage-data.js` (3.2 MB).

## Checks

- `drift.js` against 4,994 real jumps: Falco in the right place on every frame of 4,916. Fast fall frame and laser direction right in all 4,254 short hop lasers, first laser position exact in 4,230 of 4,248.
- `covs.py`: at the real timing and press frame, 7,539 of 7,545 presses (99.9%) come out as in the match. It also stops when lasers of nearly the same height have different windows (biggest difference allowed 0.12 frames).
- The stored answers in `coverage.js` (one per laser and laser age) give the same result as working every one out again: 109,760 of 109,760 windows on 58 games. Until December 30, 2026 (evening) two of them could share a number, so 19 of the 49 timings could get the answers of the next laser. That made normal and ZPS too small and ADT 49 too big, most of all on back jumps (22% of the windows wrong there, 13.5% in all).
- `dolphin.py <port> <part> <parts> low`, then `dolphincmp.py`: 25 characters standing 120 units from a Falco who jumps straight up, against the windows measured in Dolphin. 4,340 of 4,900 are identical and nearly all others are one frame longer or shorter. Best press frame and lasers caught, here / Dolphin: normal 5.7 on frame 48 / 5.5 on 48, ZPS 11.5 on 46 / 11.1 on 47, ADT 49 6.1 on 45 / 6.3 on 45, ADT 94 7.4 on 45 / 7.2 on 46.
- `covcheck.py` and `moves.py`: the page's averages worked out again in Python. They match to two decimals for every drift, one character, and "only those that would hit".
- `pagecheck.py <port> low`: the replay page against `cov.npz` on 60 games. All 127 presses that are in both give the same answer for all 784 combinations.

## Which frame to press on

It depends on the spacing, because the laser flies 5 units a frame. The page measures it from where Falco jumps to where the defender shields, since that is what somebody can still react to. That alone is no better than one fixed frame: Falcos who are far away mostly jump forward and Falcos who are close mostly jump back. Together with whether he is moving away (48%), in place (22%) or toward the defender (30%) it is as good as knowing where he fires. Normal / ZPS, ZPS always landed: one fixed frame 6.6 / 11.5, spacing alone 6.1 / 10.4, his movement as well 9.4 / 16.0, each exact situation 11.8 / 18.9.

One frame per 5 units was checked against the situations within 7.5 units of each spacing: from 30 to 90 units the best frame there is almost always the same or one off, and the page's frame catches at most half a laser less. Not under 30 units, and not for a Falco who jumps toward the defender from under 40 units, which is rare.

## How the jumps are changed

The four ways to drift are neutral, all the way forward, all the way back, and as he really drifted. For the last one:

- Everything up to three frames before B stays. With a later B the last of those frames is held longer, with an earlier B the end of it is cut off.
- The last two frames before B stay next to B. If the real B came on his first or second frame in the air, the missing frames are taken from the end of his jumpsquat.
- From B on it is the real stick again, up to the frame before the fast fall. That frame is held until the new fast fall, or the end is cut off. A stick that was already moving down before the fast fall moves along with it.
- If the real jump had no fast fall, the new one is straight down.
- If a new timing would turn him around, or stop a turnaround he really did, the frame before B becomes a full push the right way. On B frame 1 there is no room for that, so that timing is left out.

Left out: jumps from a slope, off the stage or onto a platform (one timing at a time), Fountain of Dreams jumps near a platform when the replay doesn't record its height, jumps that were hit, blown or pushed, Falco pushed by another player's body, defenders on another level, and defenders who can't be hit.

Of 11,778 presses against Falco's lasers, 8,131 are used. 1,585 were not against a short hop laser, 959 defenders could not be hit, 365 jumps were not from flat floor, 240 lasers had another height than flat ground allows, 227 defenders stood on another level, 160 jumps were pushed, and 111 had another reason.
