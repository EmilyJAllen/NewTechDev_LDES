"""Annual cost breakdown (capex, charging, downtime) and cost per MWh_e of capacity, by strategy
and outage scenario. Reads ldes_results_by_case.csv (MATLAB run) from the folder given as the
first argument (default: current folder) and writes plots/cost_downtime.png."""
import csv, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np

root = sys.argv[1] if len(sys.argv) > 1 else "."
DOWNTIME_USD_PER_MIN = 1900          # [TEAM]
MEAN_LOAD_KW = 906.6136457087814e3   # mean facility load from the load CSV (total_MW)
COST_PER_KWH_E = 50                  # capex basis [TEA], used to recover electric capacity

rows = list(csv.reader(open(os.path.join(root, "ldes_results_by_case.csv"))))
cols = rows[0][1:]
d = {r[0]: np.array([float(v) for v in r[1:]]) for r in rows[1:]}
capex_ann = d["Annualized capex ($/yr)"]
charging  = d["Annual cost of charging elec. ($)"]
down_min  = 60 * d["Unserved load (kWh/yr)"] / MEAN_LOAD_KW
downtime  = DOWNTIME_USD_PER_MIN * down_min
cap_MWh_e = d["Capex ($)"][0] / COST_PER_KWH_E / 1e3
total     = capex_ann + charging + downtime
per_cap   = total / cap_MWh_e

plt.rcParams["font.family"] = "DejaVu Sans"
C_ARB, C_BAK = "#0072BD", "#D95319"
scen = ["Median\n(0.47 h)", "Bad\n(0.61 h)", "Catastrophic\n(70.3 h)"]
case = [c.split(":")[0] for c in cols]
idx = {"Arbitrage": [0, 1, 2], "Backup-only": [3, 4, 5]}

fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.4), dpi=250)
x = np.arange(3); w = 0.36

# (a) stacked annual cost
parts = [(capex_ann, "Annualized capex", 1.0), (charging, "Charging electricity", 0.55), (downtime, "Downtime @ $1,900/min", 0.25)]
for k, (cname, off, colr) in enumerate([("Arbitrage", -w/2, C_ARB), ("Backup-only", w/2, C_BAK)]):
    bottom = np.zeros(3)
    for j, (vals, lab, alpha) in enumerate(parts):
        v = vals[idx[cname]] / 1e6
        a1.bar(x + off, v, w, bottom=bottom, color=colr, alpha=alpha, edgecolor="white", lw=0.6,
               label=f"{cname}: {lab}")
        bottom += v
    for xi, b in zip(x + off, bottom):
        a1.text(xi, b + 1.2, f"${b:.1f}M", ha="center", va="bottom", fontsize=8.5, fontweight="bold" if cname == "Backup-only" else "normal")
a1.set_xticks(x); a1.set_xticklabels(scen, fontsize=9.5)
a1.set_ylabel("$M per year", fontsize=10); a1.set_ylim(0, 1.25 * total.max() / 1e6)
a1.set_title("(a) Annual cost breakdown", fontsize=11.5, fontweight="bold", loc="left")
a1.legend(fontsize=7.2, loc="upper left", ncol=2, frameon=False)

# (b) cost per MWh_e of capacity, incl. downtime
for cname, off, colr in [("Arbitrage", -w/2, C_ARB), ("Backup-only", w/2, C_BAK)]:
    v = per_cap[idx[cname]]
    a2.bar(x + off, v, w, color=colr, label=cname)
    for xi, vi in zip(x + off, v):
        a2.text(xi, vi + 400, f"${vi:,.0f}", ha="center", va="bottom", fontsize=8.5, fontweight="bold" if cname == "Backup-only" else "normal")
a2.set_xticks(x); a2.set_xticklabels(scen, fontsize=9.5)
a2.set_ylabel(r"\$ per MWh$_\mathrm{e}$ of capacity, per year", fontsize=10)
a2.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}")); a2.set_ylim(0, 1.2 * per_cap.max())
a2.set_title(r"(b) Cost per MWh$_\mathrm{e}$ of capacity, incl. downtime", fontsize=11.5, fontweight="bold", loc="left")
a2.text(0.99, 0.97, f"capacity = {cap_MWh_e:,.0f} MWh$_\\mathrm{{e}}$", transform=a2.transAxes, ha="right", va="top", fontsize=8.5, color="#555555")
a2.legend(fontsize=8.5, loc="upper left", frameon=False)

for ax in (a1, a2):
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    ax.grid(axis="y", color="#DDDDDD", lw=0.6); ax.set_axisbelow(True)
fig.text(0.01, 0.005, "606 blocks, 1,000 MW data center; mean of 100 simulated years per scenario. "
         "Downtime = unserved energy / mean facility load.", fontsize=7.5, color="#555555")
fig.tight_layout(rect=(0, 0.03, 1, 1))
os.makedirs(os.path.join(root, "plots"), exist_ok=True)
out = os.path.join(root, "plots", "cost_downtime.png")
fig.savefig(out, dpi=250, facecolor="white")
print("saved", out)
for c, t, p, dm in zip(cols, total, per_cap, down_min): print(f"{c:28s} total ${t/1e6:6.1f}M  per-cap ${p:8,.0f}  downtime {dm:7.1f} min")
