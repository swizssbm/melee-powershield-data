"""Charts for every projectile, in two sets.
simulation: every character, stance, height and distance counts the same. real-matches: only moments from replays, weighted by how often they came up.
Reads data/, writes PNGs to charts/ and one PDF."""
import json, pathlib, warnings, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.backends.backend_pdf import PdfPages
ROOT = pathlib.Path(__file__).resolve().parents[1]; S = ROOT / "data"; OUT = ROOT / "charts"
for d in ("simulation", "real-matches"): (OUT / d).mkdir(parents=True, exist_ok=True)
for f in (ROOT / "chart_scripts" / "fonts").glob("Inter-*.ttf"): font_manager.fontManager.addfont(str(f))
plt.rcParams.update({"figure.max_open_warning": 0, "font.family": "Inter", "font.size": 12, "axes.spines.top": False, "axes.spines.right": False, "axes.titleweight": "medium", "axes.titlesize": 14, "figure.dpi": 150, "axes.edgecolor": "#999", "xtick.color": "#555", "ytick.color": "#333", "pdf.fonttype": 42})
TN = ["Normal", "ZPS", "ADT 49", "ADT 94"]; COL = ["#0072B2", "#E69F00", "#009E73", "#CC79A7"]
R = pd.read_csv(S / "real_situations.csv", encoding="utf-8-sig"); Z = np.load(S / "real_situations_windows.npz"); V = Z["frames"].astype("f4"); C = [str(c) for c in Z["characters"]]; T = [str(t) for t in Z["techniques"]]; IX = [T.index(t) for t in ("digital", "zps", "adt49", "adt94")]
H = np.load(S / "projectiles_by_height.npz"); B = H["frames"].astype("f4"); HK = [str(x) for x in H["projectiles"]]; HP = [str(x) for x in H["postures"]]
R["name"] = R.projectile
CN = lambda c: {"dr_mario": "Dr. Mario", "mr_game_and_watch": "Mr. Game & Watch"}.get(c, c.replace("_", " ").title())
PN = dict(stand_front="Standing", crouch_front="Crouching", dash_to="Dash toward it", dash_away="Dash away", run_to="Run toward it", run_away="Run away")
LK = R.attempt_likelihood.to_numpy(float)  # every press counts by how likely it was a powershield attempt
N = lambda ix: int(round(LK[np.asarray(ix)].sum()))
def mean(ix, per_char=False):
    """balanced average: a character's own attempts plus the shared mix, which counts as much as 100 attempts"""
    ix = np.flatnonzero(np.asarray(ix)); who = R.defender_character.to_numpy()[ix]; a = LK[ix]; n = pd.Series(a).groupby(who).sum(); big = next(b for b in ([c for c in n.index if n[c] >= k] for k in (30, 10, 1e-9)) if b); p = a * np.array([1 / n[w] / len(big) if w in big else 0 for w in who]); O = np.zeros((25, 4))
    for i, c in enumerate(C): own = (who == c) * a; w = (own + 100 * p) / (own.sum() + 100); O[i] = (w[:, None] * V[i][ix][:, IX]).sum(0)
    return O if per_char else O.mean(0)
pages = []; warnings.filterwarnings("ignore", "Mean of empty slice")
def save(fig, name, foot):
    fig.text(.012, .008, foot, fontsize=9.5, color="#666", va="bottom"); fig.savefig(OUT / f"{name}.png", facecolor="white"); pages.append(fig)
def head(fig, title, sub): fig.text(.012, .985, title, fontsize=20, fontweight="bold", va="top"); fig.text(.012, .985 - .5 / fig.get_figheight(), sub, fontsize=12, color="#555", va="top")
def key(fig, y): fig.legend(handles=[plt.Line2D([], [], marker="o", ls="", ms=9, color=c, label=t) for t, c in zip(TN, COL)], loc="upper left", bbox_to_anchor=(.005, y), ncol=4, frameon=False, handletextpad=.2, columnspacing=1.4)
def dots(ax, rows, ratio=True, fs=11.5):
    y = 0; Y = []; L = []; mx = max(max(r[2]) for r in rows if r[2] is not None)
    for n, sub, v in rows:
        if v is None and sub is None: ax.text(0, y + .1, n, transform=ax.get_yaxis_transform(), ha="right", va="center", fontweight="bold", fontsize=fs + 1); y -= 1; continue
        Y.append(y); L.append(n + (f"  ({sub})" if sub else ""))
        if v is None: ax.text(.02 * mx, y, "no attempts in the replays yet", va="center", color="#777", fontsize=fs - 1); y -= 1; continue
        ax.plot([min(v), max(v)], [y, y], color="#d5d5d2", lw=2, zorder=1)
        for k in (3, 2, 0, 1): ax.scatter(v[k], y, s=62, color=COL[k], zorder=3, edgecolor="white", linewidth=1)
        if ratio: ax.text(1.0, y, f"{v[1] / max(v[0], 1e-9):.1f}×", transform=ax.get_yaxis_transform(), ha="right", va="center", fontweight="medium", fontsize=fs)
        y -= 1
    ax.set_yticks(Y, L, fontsize=fs); ax.set_ylim(y + .4, .7); ax.set_xlim(0, mx * 1.16); ax.grid(axis="x", color="#ececea"); ax.set_axisbelow(True); ax.tick_params(length=0); ax.spines["left"].set_visible(False); ax.spines["bottom"].set_visible(False)
REAL = "Working frames = frames you could press on and still reflect it. Real matches, replayed in the simulator. ×: ZPS ÷ normal. Tournament replays and Elo: LuckyStats.gg"
SIM = "Working frames = frames you could press on and still reflect it. Simulation only: every situation counts the same. ×: ZPS ÷ normal."
def fig_rows(rows, name, title, sub, foot=REAL, w=11): h = 1.75 + .36 * len(rows); fig = plt.figure(figsize=(w, h)); head(fig, title, sub); key(fig, 1 - .8 / h); ax = fig.add_axes([.33, .62 / h, .65, 1 - 1.85 / h]); dots(ax, rows); ax.xaxis.tick_bottom(); save(fig, name, foot); return fig
fal = (R.name == "Falco's laser").to_numpy()
Q = json.loads((S / "falco_equal_weight.json").read_text()); FC = np.array(Q["postures"])[:, [0, 2, 16, 17, 18, 19]]  # Falco's lasers over all 47 heights: character, stance, technique
def equal(k, h=0):
    """simulation only: character x stance x technique at one shield health, every height counts the same"""
    return FC if HK[k] == "Falco's laser" and h == 0 else np.nanmean(B[k][:, :, h], -1).transpose(1, 0, 2)
if __name__ == "__main__":
    # ---------- simulation: nothing about how often things happen ----------
    SX = "averaged over standing, crouching, dashing and running"; rows = [(n, "", np.nanmean(np.nanmean(equal(k), 1), 0)) for k, n in enumerate(HK)]; rows.sort(key=lambda r: -r[2][1] / r[2][0]); sim = {n: v for n, _, v in rows}
    fig_rows(rows, "simulation/sim1_every_projectile", "ZPS has the bigger window against every projectile", f"Average working frames at full shield health, all 25 characters, {SX}.", SIM)
    own = FC.mean(1); fig_rows([(CN(C[i]), "", own[i]) for i in np.argsort(-own[:, 1])], "simulation/sim2_characters_falco", "Every defending character against Falco's lasers", f"Average working frames at full shield health, all 47 heights, {SX}.", SIM)
    hp = np.array(Q["hp"]); ad = np.array(Q["adt"])
    fig, axs = plt.subplots(1, 2, figsize=(13, 5.9)); fig.subplots_adjust(left=.05, right=.93, top=.8, bottom=.15, wspace=.3); head(fig, "ZPS gains the most from a healthy shield", f"Falco's lasers, all 47 short hop heights and every distance, all 25 characters, {SX}.")
    for k in range(4): axs[0].plot(range(1, 61), hp[k], color=COL[k], lw=2.4)
    ends = sorted([(hp[k][-1], k) for k in range(4)]); last = -9
    for v, k in ends: y = max(v, last + .11); last = y; axs[0].text(61, y, TN[k], va="center", fontsize=12)
    axs[0].set(title="Working frames by shield health", xlabel="Shield health", xlim=(1, 60), ylim=(0, None))
    for j, (h, ls) in enumerate(((60, "-"), (45, (0, (5, 2))), (30, (0, (3, 2))), (15, ":"))): axs[1].plot(range(43, 141), ad[j], color=COL[2], lw=2.4, ls=ls); axs[1].text(141.5, ad[j][-1], f"{h} health", va="center", fontsize=12)
    axs[1].set(title="Every ADT value", xlabel="ADT value (43 = lightest, 140 = fully pressed)", xlim=(43, 140), ylim=(0, 1.6))
    for a in axs: a.grid(color="#ececea"); a.set_axisbelow(True); a.title.set_ha("left"); a.title.set_position((0, 1))
    save(fig, "simulation/sim3_shield_health_and_adt", "Working frames = frames you could press on and still reflect it. Simulation only: every situation counts the same.")
    fig_rows([(n, q, v) for n, q, v in Q["post"]], "simulation/sim4_stances", "What you are doing changes the window a lot", "Falco's lasers at full shield health. Average working frames, all 47 heights and all 25 characters.", SIM)
    for num, (n, _, r) in enumerate(rows, 1):
        k = HK.index(n); fig = plt.figure(figsize=(13, 13.4)); head(fig, n, f"Simulated: ZPS works on {r[1]:.2f} frames and a normal powershield on {r[0]:.2f} at full shield health ({r[1] / r[0]:.1f}×), {SX}."); key(fig, .938); e = equal(k)
        ax = fig.add_axes([.13, .665, .33, .19]); ax.set_title("By what you are doing", loc="left"); dots(ax, [(PN[p], "", np.nanmean(e[:, i], 0)) for i, p in enumerate(HP)])
        ax = fig.add_axes([.07, .37, .36, .2]); ax.set_title("By shield health, standing", loc="left"); hh = [60, 50, 40, 30, 20]; q = np.array([np.nanmean(np.nanmean(B[k, 0, :, h], -1), 0) for h in range(5)])
        for t in range(4): ax.plot(hh, q[:, t], color=COL[t], lw=2.4, marker="o", ms=5)
        ax.set(xlabel="Shield health", ylim=(0, None)); ax.grid(color="#ececea"); ax.set_axisbelow(True)
        ax = fig.add_axes([.07, .075, .36, .2]); ax.set_title("By the height it hits at, standing", loc="left"); x = np.arange(12) * 2 + 1; hs = np.where(np.isfinite(B[k, 0, :, 0, 0]).sum(0) >= 13, 1, np.nan)
        for t in range(4): ax.plot(x, np.nanmean(B[k, 0, :, 0, t], 0) * hs, color=COL[t], lw=2.4)
        ax.set(xlabel="Height above the ground, in game units (Marth is about 19 tall)", ylim=(0, None), xlim=(0, 24)); ax.grid(color="#ececea"); ax.set_axisbelow(True)
        pc = np.nanmean(e, 1); ax = fig.add_axes([.63, .06, .35, .8]); ax.set_title("By character", loc="left"); dots(ax, [(CN(C[i]), "", pc[i]) for i in np.argsort(-pc[:, 1])])
        slug = n.lower().replace("'s", "").replace("'", "").replace("& ", "").replace(".", "").replace(" ", "_"); save(fig, f"simulation/projectile{num:02d}_{slug}", "Simulation only: every distance and every height it hits at counts the same. Full shield unless shown, all 25 characters. ×: ZPS ÷ normal.")
    # ---------- real matches: only moments from replays ----------
    cnt = pd.Series({n: N(R.name == n) for n in R.name.unique()}).sort_values(ascending=False); rows = [(n, f"{cnt[n]:,}", mean((R.name == n).to_numpy())) for n in cnt.index if cnt[n] >= 15]; rows.sort(key=lambda r: -r[2][1] / r[2][0]); res = {n: v for n, _, v in rows}
    fig_rows(rows, "real-matches/match1_every_projectile", "In real matches, ZPS helps most against slower projectiles", "Average working frames in real-match situations, all 25 characters. Number of attempts in brackets.")
    T5 = [1800, 2000, 2200, 2500, 2700]; sk = lambda n, ix: (n, f"{N(ix):,}", mean(ix) if N(ix) else None); de, ae, st = R.defender_elo_at_least.to_numpy(), R.attacker_elo_at_least.to_numpy(), R.major_top_n.to_numpy()
    with np.errstate(invalid="ignore"): rows = [sk("Everyone", fal), ("Defender's Elo", None, None)] + [sk(f"{t}+", fal & (de >= t)) for t in T5] + [sk("Known, under 2500", fal & (de < 2500)), ("Attacker's Elo", None, None)] + [sk(f"{t}+", fal & (ae >= t)) for t in T5] + [("Majors", None, None)] + [sk(f"Top {t}", fal & (st <= t)) for t in (128, 64, 32, 16, 8, 4)]
    fig_rows(rows, "real-matches/match2_skill_level", "The ZPS advantage is about the same at every level", "Falco's lasers. Average working frames, all 25 characters in the situations those players were in. Under 50 attempts is rough.")
    own = mean(fal, True); fig_rows([(CN(C[i]), "", own[i]) for i in np.argsort(-own[:, 1])], "real-matches/match3_characters_falco", "Every defending character in real-match situations", "Falco's lasers. Average working frames. Each character uses its own attempts plus the shared mix.")
    GR = {"Standing": ("stand_front", "stand_back"), "Crouching": ("crouch_front", "crouch_back", "crouch_down", "stand_up"), "Walking": ("walk",), "Turning": ("turn",), "Landing": ("landing",), "Dash toward it": ("dash_to",), "Dash away": ("dash_away",), "Run toward it": ("run_to",), "Run away": ("run_away",)}
    fig_rows([sk(n, fal & R.stance.str.startswith(p).to_numpy()) for n, p in GR.items()], "real-matches/match4_what_defenders_were_doing", "What defenders were doing when Falco's laser came", "Average working frames, all 25 characters. Number of attempts in brackets.")
    src = R.source.map({"Swiz's Slippi folder": 0, "Cody Schwab Slippi Replays": 1, "tournament sets": 2}).to_numpy(); fig = plt.figure(figsize=(11, 4.6)); head(fig, "What happened to real powershield attempts", "Normal powershields against Falco's lasers. Failed ones were played again with ZPS on the very same frame."); ax = fig.add_axes([.31, .17, .66, .55]); W = [("Worked", COL[0], "white"), ("Failed, ZPS would have worked", COL[1], "#161616"), ("Failed, ZPS fails too", "#cfcfcb", "#161616")]
    for y, (n, m) in enumerate([("Swiz's Slippi folder", src == 0), ("Cody Schwab Slippi Replays", src == 1), ("Tournament sets", src == 2), ("All together", src >= 0)]):
        m = m & fal & (R.technique == "normal").to_numpy(); a = LK * m; ok = (R.it_worked == "yes").to_numpy(); z = (R.zps_would_have_worked == "yes").to_numpy(); v = [(a * ok).sum(), (a * (~ok & z)).sum(), (a * (~ok & ~z)).sum()]; x0 = 0
        for q, (_, c, tc) in zip(v, W): w = q / sum(v) * 100; ax.barh(-y, w, left=x0, color=c, edgecolor="white", linewidth=2, height=.68); ax.text(x0 + w / 2, -y, f"{w:.0f}%", ha="center", va="center", color=tc, fontweight="medium"); x0 += w
        ax.text(-1.5, -y, f"{n}  ({sum(v):,.0f})", ha="right", va="center", fontsize=11.5); print(n, [round(float(q)) for q in v])
    ax.set(xlim=(0, 100), yticks=[], xticks=[]); [ax.spines[q].set_visible(False) for q in ("left", "bottom")]; fig.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c, label=l) for l, c, _ in W], loc="upper left", bbox_to_anchor=(.005, .84), ncol=3, frameon=False, handlelength=1, handleheight=1); save(fig, "real-matches/match5_what_happened", "Number of attempts in brackets. Each press counts by how likely it was a powershield attempt. Tournament replays: LuckyStats.gg")
    with PdfPages(ROOT / "powershield-windows-every-projectile.pdf") as pdf:
        for f in pages: pdf.savefig(f, facecolor="white")
    pd.DataFrame([dict(projectile=n, attempts=int(cnt[n]), character=ch, normal=o[0], zps=o[1], adt49=o[2], adt94=o[3]) for n in res for ch, o in [("average of 25", res[n])] + list(zip(map(CN, C), mean((R.name == n).to_numpy(), True)))]).round(3).to_csv(S / "match_weighted_summary.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame([dict(projectile=n, character=ch, stance=st, normal=o[0], zps=o[1], adt49=o[2], adt94=o[3]) for n in sim for e in [equal(HK.index(n))] for ci, ch in [(None, "average of 25")] + list(enumerate(map(CN, C))) for si, st in [(None, "average of six")] + [(i, PN[p]) for i, p in enumerate(HP)] for o in [np.nanmean(np.nanmean(e if ci is None else e[[ci]], 0) if si is not None else np.nanmean(e if ci is None else e[[ci]], 1), 0) if si is None else np.nanmean(e[:, si] if ci is None else e[[ci], si], 0)]]).round(3).to_csv(S / "simulation_summary.csv", index=False, encoding="utf-8-sig")
    print(len(pages), "pages", {k: [round(float(x), 2) for x in v] for k, v in sim.items()})
