# The replays with player names

Cody Schwab's Slippi replays and the tournament sets: the first two groups on the real replays page. The ranked matches (`../ranked/`) have no names and are kept apart.

These scripts reuse the ones in `../ranked/` (scan, simulation, check against the matches) and the attempt likelihood in the folder above. They run from one working folder that has copies of both.

1. `tourn.py` puts the tournament singles in one folder, `nwprep.py` leaves out games that are there twice and writes `games.json` (who played) and `files.json` (what to scan).
2. `rkall.py` from `../ranked/` scans every game for shield presses near a projectile.
3. `nwrows.py`, then `nwmerge.py`: one row per moment, with the 70 recorded frames before the press.
4. `nwlikely.py prep`, `test falco`, `test slow`, `test fox`, `fit`: how likely each press was a powershield attempt. Against Falco's lasers it is learned from these replays. Against everything else there are too few presses for that, so the ranked matches' version is used.
5. `rkreal.py` plays every moment again for all 25 characters, `rkcheck.py` compares the real presses with what happened in the match.
6. `nwdata.py join`, `nwhealth.py` (12 shield healths, then `join`), `nwdata.py page <project folder>`: the page's data and the tables.
7. `../laserheights.py` afterwards, because it depends on the order of the presses.

`people.py` decides which accounts belong to the same person. The account codes are left out of the public copy.
