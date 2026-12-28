# Ranked matches from Hugging Face

How the ranked matches on the real replays page were made (Dec 27 to 28, 2026). Source: [melee-ranked-replays](https://huggingface.co/datasets/erickfm/melee-ranked-replays) by erickfm, MIT license. The replays have no names or codes, only a rank for each side.

They came in two batches. The first had every Master against Master match with Falco, Dr. Mario, Samus, Ice Climbers, Peach or Link, and Young Link's from Platinum up. The second added Diamond against Diamond and Platinum against Platinum, so the three ranks have a similar number of matches: 45,953 Master, 32,904 Diamond, 38,672 Platinum and 3,462 mixed, 120,991 in all.

Run everything from a working folder that also has the scripts of `sweep/run/`, `page.html` and its data files. `RK_ARCHIVES` = folder with the downloaded .tar.gz files, `RK_DATA` = where to unpack them, `RK_LISTS` = where the lists go. The archives are untrusted data, so the scripts that read them run with `python -I`.

1. First batch: `unpackall.py rest|falco` unpacks a group, `prep.py` lists each game once (a game is in both characters' folders) and leaves out games with a computer player, `twins.py` looks for the same game under two names. Second batch: `unpack2.py`, `prep2.py` and `twins2.py` do the same for the groups dr, df (Diamond) and pr, pf (Platinum), where f = Falco's folders and r = the rest. `drive.py` runs steps 1 to 3 for those four and removes its unpacked copies.
2. `rkall.py <port> <part> 3 <name> low`, three parts at once: one pass over every game that collects presses, buttons, projectile flights, the 70 frames before each press and which press frames would have worked. About 30 games a second with three windows. Resumes.
3. `rkrows.py <name>:<part>` for each part, then `rkmerge.py`: one row per press. Name the parts that were there before first and in the same order, so that step 5 keeps what it has.
4. `rklikely.py prep`, `fit`, `join`: how likely each press was an attempt. The ranked matches get a model of their own, with the defender's rank as one of its clues. `rktest.py` tests it on ranked games it has not seen: one model that knows the rank did best overall, and a separate model for each rank did worse against slower projectiles and Fox's lasers.
5. `rkreal.py <port> <part> 3 low`: every press played out by all 25 characters with every technique. About 40 presses a second with three windows. Resumes.
6. `rkcheck.py <port> <part> 3 low`, then `rkcheck.py sum`: the simulator against what really happened. `FROM=<set>` checks only the sets from there on.
7. `rkdata.py <melee-ps folder>` writes `ranked-falco.js` (Master defenders), `ranked-falco-diamond.js`, `ranked-falco-platinum.js`, `ranked-rest.js` and the tables. If `rk_kinds.json` changed, run `matchdata.py` again with it next to it, because both files share one list of projectiles.
8. `rkhealth.py pick <n>`, `rkhealth.py <port> <part> 3 low`, then `rkhealthfile.py <page folder>`: a sample at 12 shield healths. It resumes by file name, so empty `rkhealth/` first when the sample changes.

`valcmp.py` runs steps 2 to 5 on replays that were already on the page and compares: 991 of 991 presses gave exactly the same numbers.
