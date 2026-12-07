"""Slide version of the cost results (same size/style as slide_summary.png): annual cost breakdown
and cost per MWh_e of capacity, both incl. downtime. Reads ldes_results_by_case.csv from the folder
given as the first argument (default: current folder); writes plots/slide_cost.png (transparent)."""
import csv, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np

root = sys.argv[1] if len(sys.argv) > 1 else "."
DOWNTIME_USD_PER_MIN = 1900          # [TEAM]
MEAN_LOAD_KW = 906.6136457087814e3   # mean facility load (total_MW)
COST_PER_KWH_E = 50                  # capex basis [TEA], recovers electric capacity

rows = list(csv.reader(open(os.path.join(root, "ldes_results_by_case.csv"))))
d = {r[0]: np.array([float(v) for v in r[1:]]) for r in rows[1:]}
capex = d["Annualized capex ($/yr)"] / 1e6
charge = d["Annual cost of charging elec. ($)"] / 1e6
down = DOWNTIME_USD_PER_MIN * 60 * d["Unserved load (kWh/yr)"] / MEAN_LOAD_KW / 1e6
cap = d["Capex ($)"][0] / COST_PER_KWH_E / 1e3                  # MWh_e
total = capex + charge + down
percap = 1e6 * total / cap

plt.rcParams["font.family"] = "DejaVu Sans"
C = {"Arbitrage": "#0072BD", "Backup-only": "#D95319"}
idx = {"Arbitrage": [0, 1, 2], "Backup-only": [3, 4, 5]}
scen = ["Median\n(0.47 h)", "Bad\n(0.61 h)", "Catastrophic\n(70.3 h)"]
y = np.arange(3)[::-1]; h = 0.36
off = {"Arbitrage": h/2, "Backup-only": -h/2}
alphas = [1.0, 0.55, 0.25]                                   # capex, charging, downtime

fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.8, 5.9), dpi=300)

# (a) annual cost, stacked
for case in ("Arbitrage", "Backup-only"):
    left = np.zeros(3)
    for vals, a in zip((capex, charge, down), alphas):
        v = vals[idx[case]]
        a1.barh(y + off[case], v, h, left=left, color=C[case], alpha=a, edgecolor="white", lw=0.5)
        left += v
    for yy, t in zip(y, left):
        a1.text(t + 1.2, yy + off[case], f"${t:.1f}M", va="center", fontsize=9.5, color="#222222",
                fontweight="bold" if case == "Backup-only" else "normal")
a1.set_xlim(0, 165)
a1.set_title("Annual cost incl. downtime ($M/yr)", fontsize=12, fontweight="bold", loc="left", pad=4)
grey = "#555555"
a1.legend(handles=[Patch(color=grey, alpha=a, label=l) for a, l in
                   zip(alphas, ["Capex (annualized)", "Charging electricity", "Downtime @ $1,900/min"])],
          fontsize=8, loc="lower right", frameon=False)

# (b) cost per MWh_e of capacity
for case in ("Arbitrage", "Backup-only"):
    v = percap[idx[case]]
    a2.barh(y + off[case], v, h, color=C[case], label=case)
    for yy, t in zip(y, v):
        a2.text(t + 500, yy + off[case], f"${t:,.0f}", va="center", fontsize=9.5, color="#222222",
                fontweight="bold" if case == "Backup-only" else "normal")
a2.set_xlim(0, 1.22 * percap.max())
a2.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
a2.set_title(r"Cost per MWh$_\mathrm{e}$ of capacity incl. downtime (\$/yr)", fontsize=12,
             fontweight="bold", loc="left", pad=4)

for ax in (a1, a2):
    ax.set_yticks(y); ax.set_yticklabels(scen, fontsize=9.5); ax.tick_params(axis="x", labelsize=9)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    ax.grid(axis="x", color="#CCCCCC", lw=0.6); ax.set_axisbelow(True); ax.set_facecolor("none")

handles, labels = a2.get_legend_handles_labels()
fig.legend(handles, labels, loc="upper right", ncol=2, fontsize=10.5, frameon=False, bbox_to_anchor=(0.99, 1.0))
fig.text(0.01, 0.005, f"606 blocks ({cap:,.0f} MWh$_\\mathrm{{e}}$), 1,000 MW data center; mean of 100 simulated years per scenario",
         fontsize=8, color="#555555", ha="left", va="bottom")
fig.tight_layout(rect=(0, 0.02, 1, 0.96), h_pad=1.6)
os.makedirs(os.path.join(root, "plots"), exist_ok=True)
out = os.path.join(root, "plots", "slide_cost.png")
fig.savefig(out, dpi=300, transparent=True)
print("saved", out)
