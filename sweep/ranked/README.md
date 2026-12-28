# Ranked matches from Hugging Face

How the ranked matches on the real replays page were made (Dec 27, 2026). Source: [melee-ranked-replays](https://huggingface.co/datasets/erickfm/melee-ranked-replays) by erickfm, MIT license. The replays have no names or codes, only a rank for each side.

Run everything from a working folder that also has the scripts of `sweep/run/`, `page.html` and its data files. `RK_ARCHIVES` = folder with the downloaded .tar.gz files, `RK_DATA` = where to unpack them, `RK_LISTS` = where the lists go. The archives are untrusted data, so the scripts that read them run with `python -I`.

1. `unpackall.py rest|falco` unpacks a group, `prep.py` lists each game once (a game is in both characters' folders) and leaves out games with a computer player, `twins.py` looks for the same game under two names.
2. `rkall.py <port> <part> 3 <name> low`, three parts at once: one pass over every game that collects presses, buttons, projectile flights, the 70 frames before each press and which press frames would have worked. About 30 games a second with three windows. Resumes.
3. `rkrows.py <name>:<part>` for each part, then `rkmerge.py`: one row per press.
4. `rklikely.py prep`, `fit`, `join`: how likely each press was an attempt. The ranked matches get a model of their own. `rktest.py` tests it on ranked games it has not seen.
5. `rkreal.py <port> <part> 3 low`: every press played out by all 25 characters with every technique. About 40 presses a second with three windows. Resumes.
6. `rkcheck.py <port> <part> 3 low`, then `rkcheck.py sum`: the simulator against what really happened.
7. `rkdata.py <melee-ps folder>` writes `ranked-falco.js`, `ranked-rest.js` and the tables. Then run `matchdata.py` again with `rk_kinds.json` next to it, because both files share one list of projectiles.
8. `rkhealth.py pick <n>`, `rkhealth.py <port> <part> 3 low`, then `rkhealthfile.py <page folder>`: a sample at 12 shield healths.

`valcmp.py` runs steps 2 to 5 on replays that were already on the page and compares: 991 of 991 presses gave exactly the same numbers.
