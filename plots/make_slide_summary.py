"""Compact summary chart for the one-slide Mathematical Model results (fits the right ~half of a 16:9 slide).
Numbers: ldes_results_by_case.csv from the MATLAB run (100 outage years per scenario)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.family"] = "DejaVu Sans"
scen = ["Median\n(0.47 h)", "Bad\n(0.61 h)", "Catastrophic\n(70.3 h)"]
arb  = {"lcoe": [266, 266, 310],       "uns": [67.3, 67.5, 98.5], "co2": [878, 878, 871]}
bak  = {"lcoe": [20771, 16300, 6534],  "uns": [0.1, 0.3, 95.9],  "co2": [44, 45, 56]}
dsl  = {"co2": [1.7, 1.9, 72.8]}       # diesel baseline: AP-42 factor x (outage load + monthly NFPA tests)
C_ARB, C_BAK, C_DSL = "#0072BD", "#D95319", "#737373"   # MATLAB default blue / orange + grey, as in the report figures

panels = [("uns",  "Outage load unserved (%)",               lambda v: f"{v:.1f}%" if v < 1 else f"{v:.0f}%", (0, 112),   False),
          ("lcoe", "LCOE incl. downtime ($/MWh, log scale)",  lambda v: f"${v:,.0f}",                          (100, 3e5),  True),
          ("co2",  "Annual CO$_2$ (kt, log scale)",          lambda v: f"{v:.1f} kt" if v < 10 else f"{v:.0f} kt", (0.5, 2e4), True)]

fig, axes = plt.subplots(3, 1, figsize=(6.8, 5.9), dpi=300, gridspec_kw={"height_ratios": [1, 1, 1.45]})
y = np.arange(len(scen))[::-1]
h = 0.36
for ax, (key, title, lab, xl, islog) in zip(axes, panels):
    three = key == "co2"
    hh = 0.28 if three else h
    off = [hh, 0, -hh] if three else [h/2, -h/2]
    ax.barh(y + off[0], arb[key], hh, color=C_ARB, label="Arbitrage")
    ax.barh(y + off[1], bak[key], hh, color=C_BAK, label="Backup-only")
    series = [(arb[key], off[0], "normal"), (bak[key], off[1], "bold")]
    if three:
        ax.barh(y + off[2], dsl[key], hh, color=C_DSL, label="Diesel baseline")
        series.append((dsl[key], off[2], "normal"))
    if islog: ax.set_xscale("log")
    for vals, o, fw in series:
        for yy, v in zip(y, vals):
            xt = v*1.12 if islog else v + (xl[1]-xl[0])*0.012
            ax.text(xt, yy + o, lab(v), va="center", fontsize=8 if three else 9.5, color="#222222", fontweight=fw)
    ax.set_yticks(y); ax.set_yticklabels(scen, fontsize=9.5)
    ax.set_xlim(*xl); ax.tick_params(axis="x", labelsize=9)
    if key == "uns": ax.set_xticks(range(0, 101, 20))
    ax.set_title(title, fontsize=12, fontweight="bold", loc="left", pad=4)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    ax.grid(axis="x", color="#CCCCCC", lw=0.6); ax.set_axisbelow(True)
    ax.set_facecolor("none")

handles, labels = axes[2].get_legend_handles_labels()
fig.legend(handles, labels, loc="upper right", ncol=3, fontsize=10.5, frameon=False, bbox_to_anchor=(0.99, 1.0))
fig.text(0.01, 0.005, "606 blocks, 1,000 MW data center; mean of 100 simulated years per scenario",
         fontsize=8, color="#555555", ha="left", va="bottom")
fig.tight_layout(rect=(0, 0.02, 1, 0.97), h_pad=1.2)
fig.savefig("slide_summary.png", dpi=300, transparent=True)
print("saved")
