# The simulation with near misses (Dec 26-27, 2026)

Engine: `../cover.js`, run in hidden Edge windows through `cdplib.py` (first argument = a free port, add `low` for low priority). `page.html` loads the simulator and the engine.

1. `lasers.py` (Falco's 47 lasers with every technique, and 0.1-unit heights for Falco and Fox), `more.py` (30 finer stances against Falco), `flights.py` (every other projectile). They save each piece and skip finished ones.
2. `las1.py`, `fly1.py`, `save.py`: pack the pieces into `data/sweep/near_*.npz`. `las2.py`, `fly2.py`: main numbers. `brk.py`: the height breakdown.
3. `contact.py <folder with fly_*.json>`: the height each real projectile was at when it reached the defender -> `data/sweep/work/contact_heights.csv`.
4. `nearpage.py falco`, `fox`, `rest` (side by side), then `nearpage.py join`: `window-explorer/sim-data.js`, `window-explorer/heights/`, and the tables the charts use (`data/sweep/simulation_windows.npz`, `simulation_summary.csv`).
5. Checks: `morechk.py` (finer stances against the old tables), `nearcmp.py <port> falco|fox|rest` and `hcmp.py <port>` (the page against the saved results), `chartcheck.py` (every number in the charts against the saved results, run it from the project folder), `nshot.py` (pictures).
