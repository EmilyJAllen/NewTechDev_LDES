"""Four-metric slide chart (same footprint as slide_summary.png): unserved load, LCOE incl. downtime,
cost per MWh_e of capacity incl. downtime, and CO2 vs the diesel baseline.
Reads ldes_results_by_case.csv from the folder given as the first argument (default: current
folder); writes plots/slide_all.png with a transparent background."""
import csv, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np

root = sys.argv[1] if len(sys.argv) > 1 else "."
DOWNTIME_USD_PER_MIN = 1900                       # [TEAM]
MEAN_LOAD_KW = 906.6136457087814e3                # mean facility load (total_MW)
PEAK_LOAD_KW = 969.7e3
COST_PER_KWH_E = 50                               # capex basis [TEA], recovers electric capacity
EF_DIESEL = 1.16 * 0.45359237e-3 / 0.745699872    # [AP42] t CO2/kWh
DIESEL_TEST_KWH = 12 * 0.5 * 0.30 * PEAK_LOAD_KW  # [NFPA] monthly 30-min tests at 30 % of nameplate

rows = list(csv.reader(open(os.path.join(root, "ldes_results_by_case.csv"))))
d = {r[0]: np.array([float(v) for v in r[1:]]) for r in rows[1:]}
uns_kwh  = d["Unserved load (kWh/yr)"]
uns_pct  = 100 * uns_kwh / d["Load during outages (kWh/yr)"]
down     = DOWNTIME_USD_PER_MIN * 60 * uns_kwh / MEAN_LOAD_KW
annual   = d["Annualized capex ($/yr)"] + d["Annual cost of charging elec. ($)"] + down
eel      = d["TPV electricity, backup (kWh/yr)"] + d["TPV electricity, price-driven (kWh/yr)"]
lcoe     = 1000 * annual / eel
cap      = d["Capex ($)"][0] / COST_PER_KWH_E / 1e3   # MWh_e
percap   = annual / cap
co2      = d["Annual CO2 from charging elec. (t)"] / 1e3
diesel   = EF_DIESEL * (d["Load during outages (kWh/yr)"][:3] + DIESEL_TEST_KWH) / 1e3

A, B = [0, 1, 2], [3, 4, 5]
plt.rcParams["font.family"] = "DejaVu Sans"
C_ARB, C_BAK, C_DSL = "#0072BD", "#D95319", "#737373"
scen = ["Median\n(0.47 h)", "Bad\n(0.61 h)", "Catastr.\n(70.3 h)"]
y = np.arange(3)[::-1]

def pct(v):  return f"{v:.1f}%" if v < 1 else f"{v:.0f}%"
def usd(v):  return f"${v:,.0f}"
def kt(v):   return f"{v:.1f}" if v < 10 else f"{v:.0f}"

panels = [  # title, [(values, colour, label)], formatter, xlim, log
    ("Outage load unserved (%)",                     [(uns_pct[A], C_ARB), (uns_pct[B], C_BAK)],                    pct, (0, 125),   False),
    (r"LCOE incl. downtime (\$/MWh, log)",           [(lcoe[A], C_ARB), (lcoe[B], C_BAK)],                          usd, (100, 1e6), True),
    (r"Cost per MWh$_\mathrm{e}$ capacity (\$/yr)",  [(percap[A], C_ARB), (percap[B], C_BAK)],                      usd, (0, 46000), False),
    (r"Annual CO$_2$ (kt, log)",                     [(co2[A], C_ARB), (co2[B], C_BAK), (diesel, C_DSL)],           kt,  (0.5, 4e4), True),
]

fig, axes = plt.subplots(2, 2, figsize=(6.8, 5.9), dpi=300)
for k, (ax, (title, series, f, xl, islog)) in enumerate(zip(axes.flat, panels)):
    n = len(series); hh = 0.8 / n
    for j, (vals, colr) in enumerate(series):
        o = (n - 1) / 2 * hh - j * hh
        ax.barh(y + o, vals, hh, color=colr)
        for yy, v in zip(y, vals):
            xt = v * 1.15 if islog else v + (xl[1] - xl[0]) * 0.015
            ax.text(xt, yy + o, f(v), va="center", fontsize=6.8 if n == 3 else 7.5, color="#222222",
                    fontweight="bold" if colr == C_BAK else "normal")
    if islog:
        ax.set_xscale("log")
        ax.xaxis.set_major_locator(matplotlib.ticker.LogLocator(base=10, numticks=6))
    else:
        ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
        if xl[1] > 1000: ax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(10000))
    ax.set_xlim(*xl)
    ax.set_yticks(y); ax.set_yticklabels(scen if k % 2 == 0 else [], fontsize=8)
    ax.tick_params(axis="x", labelsize=7.5); ax.tick_params(axis="y", length=0)
    ax.set_title(title, fontsize=9.5, fontweight="bold", loc="left", pad=3)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    ax.grid(axis="x", color="#CCCCCC", lw=0.5); ax.set_axisbelow(True); ax.set_facecolor("none")

from matplotlib.patches import Patch
fig.legend(handles=[Patch(color=C_ARB, label="Arbitrage"), Patch(color=C_BAK, label="Backup-only"),
                    Patch(color=C_DSL, label="Diesel baseline")],
           loc="upper right", ncol=3, fontsize=9.5, frameon=False, bbox_to_anchor=(0.99, 1.0))
fig.text(0.01, 0.005, f"606 blocks ({cap:,.0f} MWh$_\\mathrm{{e}}$), 1,000 MW data center; mean of 100 simulated years. "
         "Downtime at \\$1,900/min.", fontsize=7, color="#555555", ha="left", va="bottom")
fig.tight_layout(rect=(0, 0.025, 1, 0.955), h_pad=1.4, w_pad=1.0)
os.makedirs(os.path.join(root, "plots"), exist_ok=True)
out = os.path.join(root, "plots", "slide_all.png")
fig.savefig(out, dpi=300, transparent=True)
print("saved", out)
