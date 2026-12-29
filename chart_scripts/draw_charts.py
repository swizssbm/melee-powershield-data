"""Charts for every projectile, in two sets.
simulation: every character, stance and distance counts the same. It counts shots that would hit and near misses (a shot that would miss, but that a full-shield ZPS can still reflect). real-matches: only moments from replays, weighted by how often they came up.
Reads data/, writes PNGs to charts/ and one PDF."""
import pathlib, warnings, numpy as np, pandas as pd, matplotlib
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
W = dict(np.load(S / "simulation_windows.npz")); HK = [str(x) for x in W["projectiles"]]; HP = [str(x) for x in W["stances"]]; H12 = W["shield_health"]
R["name"] = R.projectile
CN = lambda c: {"dr_mario": "Dr. Mario", "mr_game_and_watch": "Mr. Game & Watch"}.get(c, c.replace("_", " ").title())
PN = dict(stand_front="Standing, facing it", stand_back="Standing, facing away", crouch_front="Crouching, facing it", crouch_back="Crouching, facing away", crouch_down="Going into crouch", stand_up="Standing up from crouch", walk_slow_to="Slow walk toward it", walk_mid_to="Medium walk toward it", walk_fast_to="Fast walk toward it", walk_slow_away="Slow walk away", walk_mid_away="Medium walk away", walk_fast_away="Fast walk away", turn_to_face="Turning to face it", turn_away="Turning away", landing_front="Landing, facing it", landing_back="Landing, facing away", dash_to="Dash toward it", dash_away="Dash away", run_to="Run toward it", run_away="Run away", teeter_front="Teetering, facing it", teeter_back="Teetering, facing away")
# the ranked matches behind the others. Their windows are one byte each: 32 * (code / 254) ** 2 frames
K = pd.read_csv(S / "ranked_situations.csv.gz", encoding="utf-8-sig", keep_default_na=False); Q = np.concatenate([z["codes"] for z in sorted((np.load(f) for f in S.glob("ranked_windows*.npz")), key=lambda z: int(z["first_row"]))], 1); K["name"] = K.projectile; K["posture"] = K.stance; assert (Q < 255).all() and Q.shape[1] == len(K)
V = np.concatenate([V[:, :, IX], 32 * (Q[:, :, :4].astype("f4") / 254) ** 2], 1); IX = [0, 1, 2, 3]; R = pd.concat([R.assign(rk=False), K.assign(rk=True)], ignore_index=True)
LK = np.round(R.attempt_likelihood.to_numpy(float) * 200) / 200  # in steps of half a percent, like on the page: every press counts by how likely it was a powershield attempt
WHO = np.array([C.index(c) for c in R.defender_character]); N = lambda ix: int(round(LK[np.asarray(ix)].sum()))
def own(ix):
    """each character's own attempts: how many, and its average for the four techniques (empty without attempts)"""
    ix = np.flatnonzero(np.asarray(ix)); w = WHO[ix]; a = LK[ix]; n = np.bincount(w, a, 25); v = V[w, ix][:, IX] * a[:, None]; return n, np.stack([np.where(n >= .5, np.bincount(w, v[:, t], 25) / np.maximum(n, 1e-9), np.nan) for t in range(4)], 1)
def used(n): return n >= 19.999 if (n >= 19.999).any() else n >= .5  # characters with fewer than 20 attempts stay out of the average, unless nobody has more
def mean(ix): n, v = own(ix); return v[used(n)].mean(0)
def many(ix): n = own(ix)[0]; return int(round(n[used(n)].sum()))
def label(ix): k = int(used(own(ix)[0]).sum()); return f"{many(ix):,}" + (f" by {k} character{'s' * (k > 1)}" if k < 25 else "")
pages = []; warnings.filterwarnings("ignore", "Mean of empty slice")
def save(fig, name, foot):
    fig.text(.012, .008, foot, fontsize=9.5, color="#666", va="bottom"); fig.savefig(OUT / f"{name}.png", facecolor="white"); pages.append(fig)
def head(fig, title, sub): fig.text(.012, .985, title, fontsize=20, fontweight="bold", va="top"); fig.text(.012, .985 - .5 / fig.get_figheight(), sub, fontsize=12, color="#555", va="top")
def key(fig, y): fig.legend(handles=[plt.Line2D([], [], marker="o", ls="", ms=9, color=c, label=t) for t, c in zip(TN, COL)], loc="upper left", bbox_to_anchor=(.005, y), ncol=4, frameon=False, handletextpad=.2, columnspacing=1.4)
def dots(ax, rows, ratio=True, fs=11.5, hit=None):
    """hit = ZPS / normal counting only shots that would hit, one per row (None for a heading)"""
    y = 0; at = .885 if hit else 1.0; hit = iter(hit) if hit else None; Y = []; L = []; mx = max(max(r[2]) for r in rows if r[2] is not None)
    for n, sub, v in rows:
        if hit: h = next(hit)
        if v is None and sub is None: ax.text(0, y + .1, n, transform=ax.get_yaxis_transform(), ha="right", va="center", fontweight="bold", fontsize=fs + 1); y -= 1; continue
        Y.append(y); L.append(n + (f"  ({sub})" if sub else ""))
        if v is None: ax.text(.02 * mx, y, "no attempts in the replays yet", va="center", color="#777", fontsize=fs - 1); y -= 1; continue
        ax.plot([min(v), max(v)], [y, y], color="#d5d5d2", lw=2, zorder=1)
        for k in (3, 2, 0, 1): ax.scatter(v[k], y, s=62, color=COL[k], zorder=3, edgecolor="white", linewidth=1)
        if ratio: ax.text(at, y, f"{v[1] / max(v[0], 1e-9):.1f}×", transform=ax.get_yaxis_transform(), ha="right", va="center", fontweight="medium", fontsize=fs)
        if hit: ax.text(1.0, y, f"{h:.1f}×", transform=ax.get_yaxis_transform(), ha="right", va="center", color="#777", fontsize=fs)
        y -= 1
    ax.set_yticks(Y, L, fontsize=fs); ax.set_ylim(y + .4, 1.75 if hit else .7); ax.set_xlim(0, mx * (1.3 if hit else 1.16)); ax.grid(axis="x", color="#ececea"); ax.set_axisbelow(True); ax.tick_params(length=0); ax.spines["left"].set_visible(False); ax.spines["bottom"].set_visible(False)
    if hit: [ax.text(x, .52, n, transform=ax.get_yaxis_transform(), ha="right", va="bottom", color=c, fontsize=fs - 2, linespacing=1.1) for x, n, c in ((at, "with near\nmisses", "#333"), (1.0, "would\nhit only", "#777"))]
REAL = "Working frames = frames you could press on and still reflect it. Real matches, replayed in the simulator. ×: ZPS ÷ normal. Tournament sets and Elo: LuckyStats.gg.\nRanked matches: melee-ranked-replays by erickfm on Hugging Face. Averages leave out characters with fewer than 20 attempts, unless nobody has more."
SIM = "Working frames = frames you could press on and still reflect it. Simulation only, every situation counts the same. ×: ZPS ÷ normal.\nCounts shots that would hit and near misses: shots that would miss, but that ZPS can still reflect. Counting those favors ZPS."
def fig_rows(rows, name, title, sub, foot=REAL, w=11, hit=None): x = .37 if foot == REAL else .33; h = 1.75 + .36 * len(rows) + (.55 if hit else 0); fig = plt.figure(figsize=(w, h)); head(fig, title, sub); key(fig, .985 - .69 / h); ax = fig.add_axes([x, (.8 if hit else .62) / h, .98 - x, 1 - (2.03 if hit else 1.85) / h]); dots(ax, rows, hit=hit); ax.xaxis.tick_bottom(); save(fig, name, foot); return fig
fal = (R.name == "Falco's laser").to_numpy()
BOTH, HIT = [0, 1], [0]
def pool(n, f, g):
    """average working frames over the shots in the chosen groups, for each character and stance. Last axis of both = group"""
    a = n[..., g].sum(-1); return np.divide((np.broadcast_to(n, f.shape)[..., g] * f[..., g]).sum(-1), np.broadcast_to(a, f.shape[:-1]), out=np.full(f.shape[:-1], np.nan), where=np.broadcast_to(a > 25 / 60000, f.shape[:-1]))
def equal(k, g=BOTH, h=0): return pool(W["shots"][k][:, :, None], W["frames"][k][:, :, :, h], g)  # character x stance x technique at one shield health
over = lambda v: v[1] / v[0]
def health(k):  # technique x shield health, all characters and stances
    las = k < len(W["laser_frames"]); f = W["laser_frames"][k] if las else W["frames"][k]; return (np.arange(1, 61) if las else H12), np.nanmean(pool(W["shots"][k][:, :, None, None], f, BOTH), (0, 1))
LG = [("Hits, normal can reflect it", COL[0], 1), ("Hits, only ZPS can", COL[1], 1), ("Hits, nothing can", "#161616", 1), ("Misses, normal can still reach it", COL[0], .32), ("Misses, only ZPS can reach it", COL[1], .32), ("Misses, out of reach", "#161616", .13), ("Stopped by Link's own shield", "#161616", .5)]
def ladder(p):
    """character x laser x how much of each group in LG, and the six totals"""
    hit, shield, near, dps, zps, dn = W["falco_shares"][:, :, p] / 200; g = W["falco_group"][:, p]; can = W["falco_normal_can"][:, p]; m = np.zeros((25, 47, 7)); rest = np.maximum(0, 1 - hit - shield)
    m[..., 0] = hit * (g == 0); m[..., 1] = hit * ((g != 0) & (zps > 0)); m[..., 2] = hit * ((g != 0) & (zps == 0)); m[..., 6] = shield; a = (g == 4) | ((g < 4) & (dn > 0)); b = ~a & ((g == 5) | (near > 0)); m[..., 3] = rest * a; m[..., 4] = rest * b; m[..., 5] = rest * (~a & ~b)
    return m, np.stack([((g >= 4) & (g <= 6)).sum(1), (g < 4).sum(1), (can == 1).sum(1), (can == 0).sum(1), (g == 1).sum(1), (g == 2).sum(1)], 1)
NUM = ["Luigi's fireball", "Dr. Mario's pill", "Samus's homing missile", "Samus's super missile", "Mario's fireball", "Link's bomb", "Yoshi's egg", "Pikachu's Thunder Jolt", "Young Link's bomb", "Ice Climbers' ice block", "Peach's turnip", "Young Link's boomerang", "Link's boomerang", "Samus's Charge Shot", "Falco's laser", "Fox's laser"]  # the number in each sheet's file name, kept the same between versions
if __name__ == "__main__":
    # ---------- simulation: nothing about how often things happen ----------
    SX = "averaged over all eight stances"; FL = HK.index("Falco's laser"); rows = [(n, "", np.nanmean(equal(k), (0, 1)), over(np.nanmean(equal(k, HIT), (0, 1)))) for k, n in enumerate(HK)]; rows.sort(key=lambda r: -over(r[2])); sim = {n: v for n, _, v, _ in rows}
    fig_rows([r[:3] for r in rows], "simulation/sim1_every_projectile", "ZPS has the bigger window against every projectile", f"Average working frames at full shield health, all 25 characters, {SX}.", SIM, hit=[r[3] for r in rows])
    e, e2 = np.nanmean(equal(FL), 1), np.nanmean(equal(FL, HIT), 1); o = np.argsort(-e[:, 1]); fig_rows([(CN(C[i]), "", e[i]) for i in o], "simulation/sim2_characters_falco", "Every defending character against Falco's lasers", f"Average working frames at full shield health, all 47 heights, {SX}.", SIM, hit=[over(e2[i]) for i in o])
    _, hp = health(FL); ad = np.nanmean(pool(W["shots"][FL][:, :, None, None], W["adt_frames"], BOTH), (0, 1)).T
    fig, axs = plt.subplots(1, 2, figsize=(13, 5.9)); fig.subplots_adjust(left=.05, right=.93, top=.8, bottom=.17, wspace=.3); head(fig, "ZPS gains the most from a healthy shield", f"Falco's lasers, all 47 short hop heights and every distance, all 25 characters, {SX}.")
    for k in range(4): axs[0].plot(range(1, 61), hp[k], color=COL[k], lw=2.4)
    ends = sorted([(hp[k][-1], k) for k in range(4)]); last = -9
    for v, k in ends: y = max(v, last + .14); last = y; axs[0].text(61, y, TN[k], va="center", fontsize=12)
    axs[0].set(title="Working frames by shield health", xlabel="Shield health", xlim=(1, 60), ylim=(0, None))
    for j, (h, ls) in enumerate(((60, "-"), (45, (0, (5, 2))), (30, (0, (3, 2))), (15, ":"))): axs[1].plot(range(43, 141), ad[j], color=COL[2], lw=2.4, ls=ls); axs[1].text(141.5, ad[j][-1], f"{h} health", va="center", fontsize=12)
    axs[1].set(title="Every ADT value", xlabel="ADT value (43 = lightest, 140 = fully pressed)", xlim=(43, 140), ylim=(0, 1.6))
    for a in axs: a.grid(color="#ececea"); a.set_axisbelow(True); a.title.set_ha("left"); a.title.set_position((0, 1))
    save(fig, "simulation/sim3_shield_health_and_adt", SIM.replace(" ×: ZPS ÷ normal.", ""))
    FS = [str(x) for x in W["finer_stances"]]; fin = {g: pool(W["finer_shots"][:, :, None], W["finer_frames"][:, :, :, 0], G) for g, G in (("both", BOTH), ("hit", HIT))}; mainf = {"both": equal(FL), "hit": equal(FL, HIT)}; q = lambda p, g: np.nanmean(mainf[g][:, HP.index(p)] if p in HP else fin[g][:, FS.index(p)], 0); L = []; hh = []
    def add(p, n=None): L.append((n or PN[p], "", q(p, "both"))); hh.append(over(q(p, "hit")))
    def group(n): L.append((n, None, None)); hh.append(None)
    for n, l in (("Standing and crouching", "stand_front stand_back crouch_front crouch_back crouch_down stand_up"), ("Walking and turning", "walk_slow_to walk_mid_to walk_fast_to walk_slow_away walk_mid_away walk_fast_away turn_to_face turn_away"), ("Landing and ledge", "landing_front landing_back teeter_front teeter_back"), ("Dashing", "dash_to dash_to_95 dash_to_80 dash_away dash_away_95 dash_away_80"), ("Running", "run_to run_to_95 run_to_65 run_away run_away_95 run_away_65")):
        group(n); [add(p, None if p in PN else f"{PN[p[:-3]].replace(' it', '')}, stick at {p[-2:]}%") for p in l.split()]
    fig_rows(L, "simulation/sim4_stances", "What you are doing changes the window a lot", "Falco's lasers at full shield health. Average working frames, all 47 heights and all 25 characters.", SIM, hit=hh)
    for p, s in enumerate(HP):
        m, tot = ladder(p); fig = plt.figure(figsize=(13, 12.4)); head(fig, f"Falco's short hop lasers: {PN[s][0].lower() + PN[s][1:]}", "One block for each of the 47 heights a short hop laser can come in at, lowest on the left. A block that is only partly solid hits on some frames and misses on others.")
        fig.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c, alpha=a, lw=0, label=n) for n, c, a in LG], loc="upper left", bbox_to_anchor=(.005, .925), ncol=4, frameon=False, handlelength=1, handleheight=1, columnspacing=1.6)
        ax = fig.add_axes([.14, .05, .47, .78]); ax.set(xlim=(0, 47), ylim=(-25.5, 1.1), yticks=[], xticks=[]); [ax.spines[z].set_visible(False) for z in ("left", "bottom")]
        for r, (n, v, k) in enumerate([("All 25, stacked", m.mean(0), tot.mean(0))] + [(CN(C[i]), m[i], tot[i]) for i in range(25)]):
            b = np.zeros(47); H = .95 if r == 0 else .72; y = -r - .36 + (.05 if r == 0 else 0)
            for g, (_, c, a) in enumerate(LG): x = v[::-1, g] * H; on = x > .003; ax.bar(np.arange(47)[on] + .5, x[on], .86, bottom=(y + b)[on], color=c, alpha=a, linewidth=0); b += x
            ax.text(-.6, -r, n, ha="right", va="center", fontsize=11.5, fontweight="bold" if r == 0 else "normal"); [ax.text(53.6 + 5.9 * j, -r, f"{w:.1f}" if r == 0 else f"{w}", ha="right", va="center", fontsize=11.5, fontweight="bold" if r == 0 else "normal") for j, w in enumerate(k)]
        [ax.text(53.6 + 5.9 * j, .85, n, ha="right", va="bottom", fontsize=10, color="#555") for j, n in enumerate(("Overhead", "Hits", "Normal\ncan", "Normal\ncan't", "Hits,\ntoo high", "Hits,\ntoo low"))]
        ax.text(0, .85, f"{W['falco_heights'][-1]:.1f} units up", va="bottom", fontsize=10, color="#555"); ax.text(47, .85, f"{W['falco_heights'][0]:.1f}", ha="right", va="bottom", fontsize=10, color="#555")
        save(fig, f"simulation/falco_heights_{p + 1}_{s}", "Normal can / can't: whether a normal powershield can reflect it. Too high and too low are also for a normal one. Overhead includes the ones it can still reflect.\nSimulation only: full shield, every frame of the stance and every distance.")
    for n, _, r, r2 in rows:
        k = HK.index(n); fig = plt.figure(figsize=(13, 13.4)); head(fig, n, f"Simulated: ZPS works on {r[1]:.2f} frames and a normal powershield on {r[0]:.2f} at full shield health, {SX}.\nThat is {over(r):.1f}×, or {r2:.1f}× counting only shots that would hit."); key(fig, .92); e = equal(k)
        ax = fig.add_axes([.17, .625, .29, .225]); ax.set_title("By what you are doing", loc="left"); dots(ax, [(PN[p], "", np.nanmean(e[:, i], 0)) for i, p in enumerate(HP)])
        ax = fig.add_axes([.07, .355, .36, .19]); ax.set_title("By shield health", loc="left"); x, v = health(k)
        for t in range(4): ax.plot(x, v[t], color=COL[t], lw=2.4, marker="" if len(x) > 20 else "o", ms=5)
        ax.set(xlabel="Shield health", ylim=(0, None), xlim=(0, 61)); ax.grid(color="#ececea"); ax.set_axisbelow(True)
        ax = fig.add_axes([.07, .085, .36, .19]); ax.set_title("By height, in steps of 0.1", loc="left"); a = W["height_shots"][k].sum((0, 1)); f = W["height_frames"][k].sum((1, 2)); x = W["height_from"] + .05; on = np.where(a > a.max() * .004, 1, np.nan)
        for t in range(4): ax.plot(x, f[t] / np.maximum(a, 1e-12) * on, color=COL[t], lw=2)
        lo, hi = W["heights_seen"][k]; ax.set(ylim=(0, None), xlim=(0, 30)); [ax.axvspan(p, q, color="white", alpha=.78, lw=0, zorder=5) for p, q in ((0, lo), (hi, 30)) if q > p]; ax.set_xlabel("Height in game units. Greyed out: " + ("never on flat ground" if n == "Falco's laser" else "rarely seen in replays")); ax.grid(color="#ececea"); ax.set_axisbelow(True)
        pc = np.nanmean(e, 1); ax = fig.add_axes([.63, .07, .35, .78]); ax.set_title("By character", loc="left"); dots(ax, [(CN(C[i]), "", pc[i]) for i in np.argsort(-pc[:, 1])])
        slug = n.lower().replace("'s", "").replace("'", "").replace("& ", "").replace(".", "").replace(" ", "_"); save(fig, f"simulation/projectile{NUM.index(n) + 1:02d}_{slug}", SIM.replace("Simulation only, every situation counts the same.", "Simulation only, full shield unless shown."))
    # ---------- real matches: only moments from replays ----------
    SAME = "Every character counts the same. Number of attempts in brackets."
    cnt = pd.Series({n: N(R.name == n) for n in R.name.unique()}).sort_values(ascending=False); rows = [(n, label(R.name == n), mean(R.name == n)) for n in cnt.index if cnt[n] >= 15]; rows.sort(key=lambda r: -r[2][1] / r[2][0]); res = {n: v for n, _, v in rows}
    fig_rows(rows, "real-matches/match1_every_projectile", "In real matches, ZPS helps most against slower projectiles", "Average working frames. " + SAME)
    T5 = [1800, 2000, 2200, 2500, 2700]; sk = lambda n, ix: (n, label(ix) if N(ix) else "0", mean(ix) if N(ix) else None); de, ae, st = R.defender_elo_at_least.to_numpy(), R.attacker_elo_at_least.to_numpy(), R.major_top_n.to_numpy()
    with np.errstate(invalid="ignore"): rows = [sk("Everyone", fal), ("Defender's Elo", None, None)] + [sk(f"{t}+", fal & (de >= t)) for t in T5] + [sk("Known, under 2500", fal & (de < 2500)), ("Attacker's Elo", None, None)] + [sk(f"{t}+", fal & (ae >= t)) for t in T5] + [("Defender's rank, ranked matches", None, None)] + [sk(k, fal & (R.defender_rank == k).to_numpy()) for k in ("Platinum", "Diamond", "Master")] + [("Majors", None, None)] + [sk(f"Top {t}", fal & (st <= t)) for t in (128, 64, 32, 16)]
    fig_rows(rows, "real-matches/match2_skill_level", "ZPS has the bigger window at every level", "Falco's lasers. Average working frames. " + SAME + " Under 50 is rough.")
    n, o = own(fal); fig_rows([(CN(C[i]), f"{n[i]:,.0f}", o[i]) for i in np.argsort(-o[:, 1])], "real-matches/match3_characters_falco", "Every defending character in real-match situations", "Falco's lasers. Average working frames over each character's own attempts. Number of attempts in brackets.")
    GR = {"Standing": ("stand_front", "stand_back"), "Crouching": ("crouch_front", "crouch_back", "crouch_down", "stand_up"), "Walking": ("walk",), "Turning": ("turn",), "Landing": ("landing",), "Dash toward it": ("dash_to",), "Dash away": ("dash_away",), "Run toward it": ("run_to",), "Run away": ("run_away",)}
    fig_rows([sk(n, fal & R.stance.str.startswith(p).to_numpy()) for n, p in GR.items()], "real-matches/match4_what_defenders_were_doing", "What defenders were doing when Falco's laser came", "Average working frames. " + SAME)
    src = np.where(R.rk, 3, R.source.map({"Swiz's Slippi folder": 0, "Cody Schwab Slippi Replays": 1, "tournament sets": 2}).to_numpy()); fig = plt.figure(figsize=(11, 5.2)); head(fig, "What happened to real powershield attempts", "Normal powershields against Falco's lasers. Failed ones were played again with ZPS on the very same frame."); ax = fig.add_axes([.31, .17, .66, .55]); WENT = [("Worked", COL[0], "white"), ("Failed, ZPS would have worked", COL[1], "#161616"), ("Failed, ZPS fails too", "#cfcfcb", "#161616")]
    for y, (n, m) in enumerate([("Swiz's Slippi folder", src == 0), ("Cody Schwab Slippi Replays", src == 1), ("Tournament sets", src == 2), ("Ranked matches", src == 3), ("All together", src >= 0)]):
        m = m & fal & (R.technique == "normal").to_numpy(); a = LK * m; ok = (R.it_worked == "yes").to_numpy(); z = (R.zps_would_have_worked == "yes").to_numpy(); v = [(a * ok).sum(), (a * (~ok & z)).sum(), (a * (~ok & ~z)).sum()]; x0 = 0
        for q, (_, c, tc) in zip(v, WENT): w = q / sum(v) * 100; ax.barh(-y, w, left=x0, color=c, edgecolor="white", linewidth=2, height=.68); ax.text(x0 + w / 2, -y, f"{w:.0f}%", ha="center", va="center", color=tc, fontweight="medium"); x0 += w
        ax.text(-1.5, -y, f"{n}  ({sum(v):,.0f})", ha="right", va="center", fontsize=11.5); print(n, [round(float(q)) for q in v])
    ax.set(xlim=(0, 100), yticks=[], xticks=[]); [ax.spines[q].set_visible(False) for q in ("left", "bottom")]; fig.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c, label=l) for l, c, _ in WENT], loc="upper left", bbox_to_anchor=(.005, .84), ncol=3, frameon=False, handlelength=1, handleheight=1); save(fig, "real-matches/match5_what_happened", "Number of attempts in brackets. Each press counts by how likely it was a powershield attempt.\nTournament sets: LuckyStats.gg. Ranked matches: erickfm on Hugging Face")
    # by what was pressed. A failed ZPS is a try where Z and the shield button landed on different frames
    fig = plt.figure(figsize=(11, 6.6)); head(fig, "What happened to each kind of powershield attempt", "A failed ZPS is a try where Z and the shield button landed on different frames, up to 6 apart.\nFailed attempts were played again with ZPS on the very same frame."); ax = fig.add_axes([.33, .1, .64, .67]); y = 0; ok = (R.it_worked == "yes").to_numpy(); z = (R.zps_would_have_worked == "yes").to_numpy()
    for g, gm in (("Falco's lasers", fal), ("Everything except lasers", ~R.name.isin(["Falco's laser", "Fox's laser"]).to_numpy())):
        ax.text(-1.5, -y, g, ha="right", va="center", fontsize=12.5, fontweight="bold"); y += 1
        for n, t in (("Normal powershield", "normal"), ("ZPS, same frame", "zps"), ("Failed ZPS", "failed_zps"), ("ADT", "adt")):
            a = LK * gm * (R.technique == t).to_numpy(); v = [(a * ok).sum(), (a * (~ok & z)).sum(), (a * (~ok & ~z)).sum()]; v = [v[0], 0, v[1] + v[2]] if t == "zps" else v; x0 = 0
            for q, (_, c, tc) in zip(v, WENT):
                w = q / sum(v) * 100
                if w: ax.barh(-y, w, left=x0, color=c, edgecolor="white", linewidth=2, height=.68); ax.text(x0 + w / 2, -y, f"{w:.0f}%", ha="center", va="center", color=tc, fontweight="medium", fontsize=None if w > 6 else 9.5); x0 += w
            ax.text(-1.5, -y, f"{n}  ({sum(v):,.0f})", ha="right", va="center", fontsize=11.5); print(g, n, [round(float(q)) for q in v]); y += 1
        y += .4
    ax.set(xlim=(0, 100), ylim=(-y + .6, .6), yticks=[], xticks=[]); [ax.spines[q].set_visible(False) for q in ("left", "bottom")]; fig.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c, label=l) for l, c, _ in WENT], loc="upper left", bbox_to_anchor=(.005, .85), ncol=3, frameon=False, handlelength=1, handleheight=1); save(fig, "real-matches/match6_by_what_was_pressed", "Number of attempts in brackets. ZPS tries always count in full, other presses by how likely they were an attempt.\nMost ZPS tries are from Swiz's Slippi folder.")
    with PdfPages(ROOT / "powershield-windows-every-projectile.pdf") as pdf:
        for f in pages: pdf.savefig(f, facecolor="white")
    L = []
    for q in res:
        n, o = own(R.name == q); L += [dict(projectile=q, character="average", attempts=many(R.name == q), characters=int(used(n).sum()), normal=res[q][0], zps=res[q][1], adt49=res[q][2], adt94=res[q][3])] + [dict(projectile=q, character=CN(c), attempts=int(round(n[i])), characters=1, normal=o[i][0], zps=o[i][1], adt49=o[i][2], adt94=o[i][3]) for i, c in enumerate(C) if n[i] >= .5]
    pd.DataFrame(L).round(3).to_csv(S / "match_weighted_summary.csv", index=False, encoding="utf-8-sig")
    print(len(pages), "pages", {k: [round(float(x), 2) for x in v] for k, v in sim.items()})
