"""The four charts in the Substack post, as static PNGs in charts/.

    charts.py

Reads data/requests.csv.gz, data/budget_vs_requests_by_year.csv, the expense and capital files from
pull_budget.py, and topic names from data/topics.csv. Colors follow a colorblind-checked categorical
palette in a fixed order, and each agency keeps its color across charts. The two FY2027 comparisons are
scatter plots on equal linear axes with a parity line.
"""
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
D, OUT = os.path.join(HERE, "data"), os.path.join(HERE, "charts")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch
INK, INK2, GRID, BASE, SURF = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#ffffff"
BLUE, ORANGE, GRAY = "#257de0", "#f47230", "#c9c9c9"
SLOTS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
def px_to_x(ax, px):
    ax.figure.canvas.draw(); (a, b) = ax.get_xlim(); return px * (b - a) / ax.get_window_extent().width
plt.rcParams.update({"font.family": ["Arial", "DejaVu Sans"], "font.size": 10, "text.color": INK,
                     "axes.edgecolor": BASE, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK, "figure.facecolor": SURF, "axes.facecolor": SURF})
def rounded_hbar(ax, y, x0, x1, h, color, r_px=5, round_end=True):
    """A horizontal bar square at the baseline (x0) with rounded corners at the data end (x1)."""
    fig = ax.figure; fig.canvas.draw()
    bb = ax.get_window_extent(); (a, b), (c, d) = ax.get_xlim(), ax.get_ylim()
    rx, ry = r_px * abs(b - a) / bb.width, r_px * abs(d - c) / bb.height
    rx = min(rx, abs(x1 - x0) / 2); ry = min(ry, h / 2); k = 0.5523
    if not round_end: rx = ry = 0.0
    y0, y1 = y - h / 2, y + h / 2
    v = [(x0, y0), (x1 - rx, y0), (x1 - rx + k * rx, y0), (x1, y0 + ry - k * ry), (x1, y0 + ry), (x1, y1 - ry),
         (x1, y1 - ry + k * ry), (x1 - rx + k * rx, y1), (x1 - rx, y1), (x0, y1), (x0, y0)]
    codes = [Path.MOVETO, Path.LINETO, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.LINETO, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.LINETO, Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(v, codes), facecolor=color, edgecolor="none", zorder=3))
def header(fig, title, sub, source):
    fig.text(0.012, 0.975, title, fontsize=14, fontweight="bold", color=INK, va="top")
    fig.text(0.012, 0.915, sub, fontsize=10, color=INK2, va="top")
    fig.text(0.012, 0.02, source, fontsize=8, color=INK2, va="bottom")
AGENCY_COLOR = {"Parks": "#257de0", "Transportation": "#f47230", "Sanitation": "#00b894", "Environmental Protection": "#f2a600",
                "Aging": "#ee7fac", "Education (DOE + SCA)": "#008a17", "Housing Preservation (HPD)": "#6a4ce2", "Police": "#ec4647"}
OTHER = "#b3b3b3"
SHORT = {"Environmental Protection": "Environmental Protection", "Housing Preservation (HPD)": "Housing (HPD)", "Education (DOE + SCA)": "Education (DOE + SCA)",
         "Small Business + EDC": "Small Business + EDC", "Health & Mental Hygiene": "Health (DOHMH)", "Social services (HRA + DHS)": "Social services (HRA + DHS)",
         "Pensions, debt service and central costs": "Pensions, debt service, central costs", "Unallocated citywide costs": "Reserves, MTA subsidies, other", "MTA / NYC Transit": "MTA (City capital)", "NYCHA": "NYCHA (City capital)",
         "Correction": "Correction", "Health + Hospitals": "Health + Hospitals", "Citywide Admin. Services": "Citywide Admin. Services"}
NAME_S = {"Environmental Protection": "Env. Protection", "Education (DOE + SCA)": "Education", "Social services (HRA + DHS)": "Social services",
          "Unallocated citywide costs": "Reserves, MTA subsidies", "Health & Mental Hygiene": "Health (DOHMH)", "Housing Preservation (HPD)": "Housing (HPD)",
          "Public libraries": "Libraries", "MTA / NYC Transit": "MTA"}
def scatter(rows, xlab, ylab, title, sub, source, path, hi, box, detail_w, prefer=None, callouts=None):
    """rows: (group, share of requests, share of the money). Plain percent axes on the same scale, so the dashed
    parity line runs at 45 degrees. The crowded corner near zero (x up to box[0], y up to box[1]) is enlarged
    in a second panel, on the same kind of scale, where those agencies are labeled. Labels sit next to their
    points, or farther out with a leader line; prefer maps an agency to a label spot by hand. callouts maps
    an agency inside the box to a spot (x, y in data units) in the main panel for a label with an arrow."""
    from matplotlib.transforms import Bbox
    from matplotlib.patches import Rectangle
    import matplotlib.patheffects as pe
    halo = [pe.withStroke(linewidth=3.5, foreground=SURF)]
    bx, by = box
    W_IN, L_IN, SIDE, T_IN, G_IN, DT_IN, B_IN = 7.6, 1.15, 4.75, 1.75, 0.8, 0.35, 1.05
    DW = detail_w; DH = DW * by / bx
    H_IN = T_IN + SIDE + G_IN + DT_IN + DH + B_IN
    fig = plt.figure(figsize=(W_IN, H_IN), dpi=200)
    ax = fig.add_axes([L_IN / W_IN, (B_IN + DH + DT_IN + G_IN) / H_IN, SIDE / W_IN, SIDE / H_IN])
    dx_ = fig.add_axes([L_IN / W_IN, B_IN / H_IN, DW / W_IN, DH / H_IN])
    def frame(a, x1, y1, major, label_every):
        a.set_xlim(0, x1); a.set_ylim(0, y1)
        for sp in a.spines.values(): sp.set_visible(False)
        for v in np.arange(0, x1 + 1e-9, major): a.axvline(v, color=BASE if v == 0 else GRID, lw=0.8, zorder=0)
        for v in np.arange(0, y1 + 1e-9, major): a.axhline(v, color=BASE if v == 0 else GRID, lw=0.8, zorder=0)
        xt = np.arange(0, x1 + 1e-9, label_every); yt = np.arange(0, y1 + 1e-9, label_every)
        a.set_xticks(xt); a.set_yticks(yt); a.tick_params(length=0, pad=6)
        a.set_xticklabels([f"{v:g}%" for v in xt], fontsize=10, color=INK2); a.set_yticklabels([f"{v:g}%" for v in yt], fontsize=10, color=INK2)
        a.set_xlabel(xlab, fontsize=11, color=INK2, labelpad=8); a.set_ylabel(ylab, fontsize=11, color=INK2, labelpad=8)
        m = min(x1, y1); a.plot([0, m], [0, m], color=INK2, lw=1.2, ls=(0, (4, 3)), zorder=2)
    frame(ax, hi, hi, 5, 5)
    frame(dx_, bx, by, 1, 1 if bx <= 8 else 2)
    ax.add_patch(Rectangle((0, 0), bx, by, fill=False, edgecolor=INK2, lw=1.0, ls=(0, (3, 2)), zorder=3))
    inside = lambda x, y: x <= bx and y <= by
    for grp, x, y in rows:
        col = AGENCY_COLOR.get(grp, OTHER)
        ax.scatter([x], [y], s=60 if inside(x, y) else 95, color=col, edgecolors=SURF, linewidths=1.2, zorder=4, clip_on=False)
        if inside(x, y): dx_.scatter([x], [y], s=95, color=col, edgecolors=SURF, linewidths=1.6, zorder=4, clip_on=False)
    fig.canvas.draw(); R = fig.canvas.get_renderer()
    fig.text(L_IN / W_IN, (B_IN + DH + 0.08) / H_IN, "The dashed box near zero, enlarged", fontsize=10.5, fontweight="bold", color=INK, va="bottom")
    D8 = {"r": (1, 0, "left", "center"), "l": (-1, 0, "right", "center"), "a": (0, 1, "center", "bottom"), "b": (0, -1, "center", "top"),
          "ur": (0.8, 0.8, "left", "bottom"), "ul": (-0.8, 0.8, "right", "bottom"), "lr": (0.8, -0.8, "left", "top"), "ll": (-0.8, -0.8, "right", "top")}
    C = {k + s: (ux * d, uy * d, ha, va) for k, (ux, uy, ha, va) in D8.items() for s, d in (("", 9), ("2", 26), ("3", 46))}
    prefer = prefer or {}
    def label_axes(a, pts, notes):
        taken = []
        for t in a.get_xticklabels() + a.get_yticklabels() + [a.xaxis.label, a.yaxis.label]: taken.append(("axis text", t.get_window_extent(R)))
        for grp, x, y in pts:
            px, py = a.transData.transform((x, y)); taken.append(("point: " + grp, Bbox.from_extents(px - 9, py - 9, px + 9, py + 9)))
        x1, y1 = a.get_xlim()[1], a.get_ylim()[1]; m = min(x1, y1)
        line = [a.transData.transform((v, v)) for v in np.linspace(0, m, 400)]
        crosses = lambda bb: any(bb.contains(px, py) for px, py in line)
        for text, spots, kw in notes:
            for sx, sy, ha, va in spots:
                t = a.text(sx * x1, sy * y1, text, ha=ha, va=va, color=INK2, path_effects=halo, **kw)
                bb = t.get_window_extent(R).expanded(1.04, 1.1)
                if not any(bb.overlaps(o) for _, o in taken) and (kw.get("rotation") or not crosses(bb)):
                    taken.append(("note", bb)); break
                t.remove()
            else:
                raise AssertionError("no free spot for the note: " + text)
        ab = a.get_window_extent(); lo_x, hi_x, lo_y, hi_y = 6, fig.bbox.width - 6, ab.y0 - 4, ab.y1 + 4
        for grp, x, y in sorted(pts, key=lambda p: (p[0] not in prefer, -abs(p[2] - p[1]))):
            base = ["l", "ul", "a", "ll", "b", "r", "ur", "lr"] if y > x else ["r", "lr", "b", "ur", "a", "l", "ll", "ul"]
            order = [k + s for s in ("", "2", "3") for k in base]
            keep, why = None, []
            tries = [(prefer[grp], False)] if grp in prefer else []
            for key, strict in tries + [(k_, s_) for s_ in (True, False) for k_ in order]:
                if keep: break
                ox, oy, ha, va = C[key]
                lead = dict(arrowstyle="-", color=INK2, lw=0.7, shrinkA=1, shrinkB=6) if key[-1].isdigit() else None
                t = a.annotate(NAME_S.get(grp, SHORT.get(grp, grp)), (x, y), xytext=(ox, oy), textcoords="offset points", ha=ha, va=va, fontsize=10.5, color=INK,
                               fontweight="bold" if grp in AGENCY_COLOR else "normal", zorder=5, annotation_clip=False, path_effects=halo, arrowprops=lead)
                t.get_window_extent(R)  # places the text
                bb = matplotlib.text.Text.get_window_extent(t, R).expanded(1.04, 1.12)  # the text alone, without its leader line
                ok_in = bb.x0 > lo_x and bb.x1 < hi_x and bb.y0 > lo_y and bb.y1 < hi_y
                hits = [n for n, o in taken if bb.overlaps(o)]
                if ok_in and not hits and not (strict and crosses(bb)):
                    keep = (t, bb)
                else:
                    why.append(f"{key}: " + ("outside" if not ok_in else ", ".join(hits) if hits else "crosses the line"))
                    t.remove()
            if keep is None:
                raise AssertionError(f"no free spot for the {grp} label: " + "; ".join(dict.fromkeys(why)))
            taken.append(("label: " + grp, keep[1]))
    big = [r for r in rows if not inside(r[1], r[2])]; small = [r for r in rows if inside(r[1], r[2])]
    eq = ("Equal shares", [(0.78, 0.8, "center", "bottom"), (0.6, 0.62, "center", "bottom"), (0.45, 0.47, "center", "bottom")], dict(rotation=45, rotation_mode="anchor", fontsize=10))
    label_axes(ax, big, [("Bigger share of the money\nthan of the requests", [(0.03, 0.97, "left", "top"), (0.03, 0.8, "left", "top"), (0.25, 0.97, "left", "top")], dict(fontsize=10.5)),
                         ("Bigger share of the requests\nthan of the money", [(0.97, 0.03, "right", "bottom"), (0.97, 0.18, "right", "bottom"), (0.97, 0.33, "right", "bottom")], dict(fontsize=10.5)),
                         eq])
    for grp, (lx, ly) in (callouts or {}).items():
        x, y = next((r[1], r[2]) for r in rows if r[0] == grp)
        ax.annotate(NAME_S.get(grp, SHORT.get(grp, grp)), (x, y), xytext=(lx, ly), textcoords="data", ha="left", va="center", fontsize=10.5, color=INK,
                    fontweight="bold" if grp in AGENCY_COLOR else "normal", zorder=5, path_effects=halo,
                    arrowprops=dict(arrowstyle="-|>", mutation_scale=9, color=INK2, lw=0.9, shrinkA=3, shrinkB=5))
    m = min(bx, by)
    label_axes(dx_, small, [("Equal shares", [(0.62 * m / bx, 0.64 * m / by, "center", "bottom"), (0.4 * m / bx, 0.42 * m / by, "center", "bottom")], dict(rotation=45, rotation_mode="anchor", fontsize=10))])
    fig.text(0.015, 1 - 0.16 / H_IN, title, fontsize=14, fontweight="bold", color=INK, va="top", linespacing=1.25)
    fig.text(0.015, 1 - 0.84 / H_IN, sub, fontsize=10, color=INK2, va="top", linespacing=1.3)
    fig.text(0.015, 0.1 / H_IN, source, fontsize=8.5, color=INK2, va="bottom", linespacing=1.3)
    fig.savefig(path, dpi=200)

REQ = pd.read_csv(os.path.join(D, "requests.csv.gz"), dtype=str)
REQ["fy"] = REQ.fy.astype(int)
T = pd.read_csv(os.path.join(D, "budget_vs_requests_by_year.csv"))
CAP = pd.read_csv(os.path.join(D, "capital_plan_by_project_type.csv"), dtype={"agency_number": str})
EXP_TOT = pd.read_csv(os.path.join(D, "expense_by_agency.csv")).groupby("fy").all_funds_net_intra_city.sum()
os.makedirs(OUT, exist_ok=True)

# ---- 1. Top 20 topics, grouped and colored by agency ----------------------------------------------
name = pd.read_csv(os.path.join(D, "topics.csv")).set_index("topic")["name"].to_dict()
SHORT_T = {"Police officers, precincts and equipment": "Police officers and precincts"}
SHORT_A = {"Environmental Protection": "Env. Protection", "Housing Preservation (HPD)": "Housing (HPD)", "Education (DOE + SCA)": "Education",
           "Health & Mental Hygiene": "Health (DOHMH)", "Youth & Community Development": "Youth (DYCD)", "MTA / NYC Transit": "MTA"}
TOP, SPLIT = 20, "#e3e3e3"
g = REQ[REQ.fy == 2027].assign(tname=lambda x: x.topic.map(name)); N = len(g)
vc = g.tname.value_counts()
vc = vc[vc >= vc.iloc[TOP - 1]]  # keep every topic tied with the 20th
rows = []
for t, n in vc.items():
    s = g[g.tname == t].group.value_counts()
    rows.append(dict(topic=t, main=s.index[0], total=100 * n / N, main_share=100 * s.iloc[0] / N))
df = pd.DataFrame(rows)
order = df.groupby("main").total.sum().sort_values(ascending=False).index.tolist()
color = {a: AGENCY_COLOR.get(a, OTHER) for a in order}
units = len(df) + 0.5 * (len(order) - 1) + 0.7
UNIT, TOP_IN, BOT_IN = 0.27, 1.25, 0.62
H = units * UNIT + TOP_IN + BOT_IN
fig = plt.figure(figsize=(9, H), dpi=200)
ax = fig.add_axes([0.50, BOT_IN / H, 0.44, units * UNIT / H])
pos, ys, groups = 0.0, [], []
for a in order:
    sub = df[df.main == a].sort_values("total", ascending=False); top_y = pos
    for _, r in sub.iterrows(): ys.append((pos, r)); pos -= 1
    groups.append((a, top_y, pos + 1)); pos -= 0.5
ax.set_xlim(0, 14.5); ax.set_ylim(pos + 0.5 - 0.1, 0.6)
gap = px_to_x(ax, 2)
labels = []
for y, r in ys:
    other = r.total - r.main_share
    if other > px_to_x(ax, 4):
        rounded_hbar(ax, y, 0, r.main_share, 0.62, color[r.main], round_end=False)
        rounded_hbar(ax, y, r.main_share + gap, r.total, 0.62, SPLIT)
    else:
        rounded_hbar(ax, y, 0, r.total, 0.62, color[r.main])
    ax.text(r.total + 0.18, y, f"{r.total:.1f}%", va="center", fontsize=9.5, color=INK)
    labels.append(ax.text(-0.012, y, SHORT_T.get(r.topic, r.topic), transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=10, color=INK))
ax.set_yticks([]); ax.set_xticks([])
for sp in ("top", "right", "bottom"): ax.spines[sp].set_visible(False)
ax.spines["left"].set_color(BASE)
from matplotlib.transforms import blended_transform_factory
fig.canvas.draw(); R = fig.canvas.get_renderer(); W = fig.bbox.width
left_px = min(t.get_window_extent(R).x0 for t in labels)
bx, nx = (left_px - 16) / W, (left_px - 26) / W
tr = blended_transform_factory(fig.transFigure, ax.transData)
names = []
for a, y0, y1 in groups:
    ax.plot([bx, bx], [y0 + 0.3, y1 - 0.3], transform=tr, color=color[a], lw=2.5, solid_capstyle="round", clip_on=False)
    names.append(ax.text(nx, (y0 + y1) / 2, SHORT_A.get(a, a), transform=tr, ha="right", va="center", fontsize=10, fontweight="bold", color=INK))
fig.canvas.draw()
assert min(t.get_window_extent(R).x0 for t in names) > 0, "agency names run off the left edge"
WORD = {2: "two", 3: "three", 4: "four", 5: "five"}
tie = f" ({len(df)} bars, since {WORD.get(len(df) - TOP + 1, len(df) - TOP + 1)} tie for {TOP}th)" if len(df) > TOP else ""
fig.text(0.012, 1 - 0.18 / H, "Park repairs and upgrades top what Community Boards ask for", fontsize=14, fontweight="bold", color=INK, va="top")
fig.text(0.012, 1 - 0.55 / H, f"Share of all {N:,} FY2027 budget requests, for the top {TOP} of {len(name)} topics{tie}.\n"
         "Each topic sits under the agency that gets most of its requests. Agencies outside the eight with colors are gray,\n"
         "and light gray is the part of a topic sent to other agencies.", fontsize=10, color=INK2, va="top")
fig.text(0.012, 0.12 / H, "Source: Community Board budget requests, FY2027 (NYC DCP and OMB). Topics assigned by an LLM (Claude Sonnet 5.5);\n"
         "a second run by Claude Opus 5.5 on a random sample of 200 requests gave the same topics about 94% of the time.", fontsize=8, color=INK2, va="bottom")
fig.savefig(os.path.join(OUT, "1_top_topics_fy2027.png"), dpi=200)

# ---- 2 and 3. FY2027 butterflies: share of requests vs share of the money -----------------------
k = T[T.fy == 2027].set_index("group")
g = REQ[REQ.fy == 2027]
n_exp, n_cap = int((g.type == "Expense").sum()), int((g.type == "Capital").sum())
k.loc["Social services (HRA + DHS)"] = k.loc[["Social Services (HRA)", "Homeless Services"]].sum()
c = CAP[CAP.fy == 2027]
exp_bn = EXP_TOT[2027] / 1e9; cap_bn = c.amount.sum() / 1e9
k.loc["Correction", ["cap_req_share", "cap_share"]] = [0.0, 100 * c[c.agency_number == "072"].amount.sum() / c.amount.sum()]
EXP = ["Parks", "Aging", "Transportation", "Public libraries", "Sanitation", "Housing Preservation (HPD)", "Health & Mental Hygiene",
       "Environmental Protection", "Police", "Fire", "Social services (HRA + DHS)", "Education (DOE + SCA)", "Unallocated citywide costs"]
rows = [(gr, float(k.loc[gr, "exp_req_share"]), float(k.loc[gr, "exp_full_share"])) for gr in EXP]
scatter(rows, "Share of expense requests", "Share of the expense budget",
        "Parks and streets draw a far bigger share of requests\nthan of the expense budget",
        f"FY2027. Each point is an agency, placed by its share of the {n_exp:,} expense requests (across)\n"
        f"and its share of the ${exp_bn:.0f} billion adopted expense budget (up), counting the pensions, fringe\n"
        "benefits, and debt service the City budgets centrally for it, as OMB allocates them. The dashed\n"
        "line marks equal shares.",
        "Sources: Community Board budget requests (NYC DCP and OMB); OMB adopted expense budget and\nAdditional Costs Allocation (NYC Open Data).",
        os.path.join(OUT, "2_expense_fy2027.png"), hi=36, box=(13.5, 5.2), detail_w=6.2,
        prefer={"Education (DOE + SCA)": "r", "Social services (HRA + DHS)": "r"}, callouts={"Transportation": (15.4, 8.2), "Parks": (17.2, 5.0)})
CAP = ["Parks", "Police", "Public libraries", "Transportation", "Sanitation", "Fire", "MTA / NYC Transit", "NYCHA", "Small Business + EDC",
       "Education (DOE + SCA)", "Environmental Protection", "Housing Preservation (HPD)", "Health + Hospitals", "Correction"]
rows = [(gr, float(k.loc[gr, "cap_req_share"]), float(k.loc[gr, "cap_share"])) for gr in CAP]
scatter(rows, "Share of capital requests", "Share of the capital commitment plan",
        "Parks and streets also draw a bigger share of capital requests\nthan of the capital plan",
        f"FY2027. Each point is an agency, placed by its share of the {n_cap:,} capital requests (across)\n"
        f"and its share of the ${cap_bn:.1f} billion in commitments the City planned for FY2027 (up).\n"
        "The dashed line marks equal shares.",
        "Sources: Community Board budget requests (NYC DCP and OMB); OMB Capital Commitment Plan,\nSeptember 2026 (NYC Open Data).",
        os.path.join(OUT, "3_capital_fy2027.png"), hi=32, box=(5.6, 5.0), detail_w=4.3,
        prefer={"Housing Preservation (HPD)": "b", "Correction": "r", "Education (DOE + SCA)": "r", "Environmental Protection": "l", "Health + Hospitals": "r"})

# ---- 4. Capital trends, one agency per panel ---------------------------------------------------
P = ["Parks", "Transportation", "Environmental Protection", "Education (DOE + SCA)", "Housing Preservation (HPD)"]
NAME = {"Education (DOE + SCA)": "Education (DOE + SCA)", "Housing Preservation (HPD)": "Housing (HPD)"}
fig = plt.figure(figsize=(9, 6.2), dpi=200)
W, H, X0, Y0, GX, GY = 0.27, 0.30, 0.07, 0.10, 0.045, 0.12
cells = [(0, 1), (1, 1), (2, 1), (0, 0), (1, 0)]
for (cx, cy), grp in zip(cells, P):
    ax = fig.add_axes([X0 + cx * (W + GX), Y0 + cy * (H + GY), W, H])
    s = T[T.group == grp].set_index("fy").sort_index()
    ax.set_ylim(0, 33); ax.set_xlim(2019.6, 2027.4)
    for yv in (0, 10, 20, 30): ax.axhline(yv, color=GRID, lw=0.8, zorder=0)
    ax.set_yticks([0, 10, 20, 30]); ax.set_yticklabels(["0%", "10%", "20%", "30%"] if cx == 0 else [], fontsize=8.5, color=INK2)
    ax.set_xticks([2020, 2027]); ax.set_xticklabels(["FY2020", "FY2027"], fontsize=8.5, color=INK2)
    ax.tick_params(length=0); ax.tick_params(axis="y", pad=7)
    for lbl, ha in zip(ax.get_xticklabels(), ("left", "right")): lbl.set_ha(ha)
    for sp in ax.spines.values(): sp.set_visible(False)
    col = AGENCY_COLOR[grp]
    xs = np.arange(2023.3, 2027.01, 0.05)
    dense = [np.interp(xs, s.index, s[cn]) for cn in ("cap_share", "cap_req_share")]
    taken = []
    for colname, c_, lab in (("cap_share", INK2, "Plan"), ("cap_req_share", col, "Requests")):
        ax.plot(s.index, s[colname], color=c_, lw=2, solid_capstyle="round", solid_joinstyle="round", zorder=3)
        ax.scatter([2027], [s.loc[2027, colname]], s=22, color=c_, zorder=4, edgecolors=SURF, linewidths=1.2)
        y = s.loc[2027, colname]; h = 2.3
        def clear(lo, hi):
            return all(((v < lo - 0.4) | (v > hi + 0.4)).all() for v in dense) and all(hi < a or lo > b for a, b in taken)
        cands = [b for off in (1.2, 2.5, 4.0, 5.5, 7.0, 8.5) for b in ((y + off, y + off + h), (y - off - h, y - off)) if b[0] > 0.3 and b[1] < 32.5]
        lo, hi = next((b for b in cands if clear(*b)), cands[0])
        taken.append((lo, hi))
        ax.text(2027.0, lo, f"{lab} {y:.1f}%", ha="right", va="bottom", fontsize=8.5, color=INK)
    ax.text(2019.6, 35.0, NAME.get(grp, grp), fontsize=10.5, fontweight="bold", color=INK, va="bottom")
lx = X0 + 2 * (W + GX); ly = Y0 + H * 0.35
fig.text(lx, ly + 0.11, "How to read each panel", fontsize=9.5, fontweight="bold", color=INK)
SEG, SGAP = 0.011, 0.003  # the requests key shows every panel's color, one short segment each
for j, grp in enumerate(P):
    fig.add_artist(plt.Line2D([lx + j * (SEG + SGAP), lx + j * (SEG + SGAP) + SEG], [ly + 0.07, ly + 0.07], color=AGENCY_COLOR[grp], lw=2, solid_capstyle="butt", transform=fig.transFigure))
KW = len(P) * SEG + (len(P) - 1) * SGAP
fig.add_artist(plt.Line2D([lx, lx + KW], [ly - 0.02, ly - 0.02], color=INK2, lw=2, solid_capstyle="butt", transform=fig.transFigure))
fig.text(lx + KW + 0.012, ly + 0.07, "Share of capital requests,\nin each panel's agency color", fontsize=9, color=INK, va="center")
fig.text(lx + KW + 0.012, ly - 0.02, "Share of the capital\ncommitment plan", fontsize=9, color=INK, va="center")
header(fig, "Boards' capital requests barely moved while the capital plan shifted toward housing and water",
       "Each agency's share of all capital requests and of the City's capital commitment plan, FY2020 to FY2027.",
       "Sources: Community Board budget requests (NYC DCP and OMB); OMB Capital Commitment Plans, September of each fiscal year (NYC Open Data).")
fig.savefig(os.path.join(OUT, "4_capital_trends.png"), dpi=200)
