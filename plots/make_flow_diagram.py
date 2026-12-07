"""Flow diagram of the data-center LDES simulation (ldes_main.m), for the report."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams["font.family"] = "DejaVu Sans"
W, H = 16.0, 9.0
fig, ax = plt.subplots(figsize=(W, H), dpi=200)
ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")

C = {  # fill, edge
    "in":   ("#E8F0F8", "#2F5D8A"),
    "proc": ("#FDF0E2", "#B5651D"),
    "rule": ("#FFFFFF", "#7A7A7A"),
    "out":  ("#E9F4E6", "#3C7A35"),
    "loop": ("#FAFAFA", "#9A9A9A"),
}

def box(x, y, w, h, kind, title, body, tsize=11.5, bsize=9.6, pad=0.12):
    f, e = C[kind]
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0.02,rounding_size=0.12",
                                fc=f, ec=e, lw=1.6))
    ax.text(x + pad, y + h - pad, title, ha="left", va="top", fontsize=tsize,
            fontweight="bold", color=e)
    ax.text(x + pad, y + h - pad - 0.36, body, ha="left", va="top", fontsize=bsize,
            color="#222222", linespacing=1.35)

def arrow(x0, y0, x1, y1, color="#444444", lw=1.5, style="-|>", rad=0.0):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle=style, mutation_scale=14,
                                 color=color, lw=lw, connectionstyle=f"arc3,rad={rad}"))

# ---- title
ax.text(W/2, H - 0.25, "Data-center thermal LDES simulation: model structure",
        ha="center", va="top", fontsize=15, fontweight="bold", color="#222222")

# ---- column 1: inputs
x1, w1, h1 = 0.25, 3.75, 1.55
ys = [6.55, 4.80, 3.05, 1.30]
box(x1, ys[0], w1, h1, "in", "Data center load",
    "15-min steps, 1 year\n1,000 MW IT, PUE 1.2\nAverage 907 MW, peak 970 MW")
box(x1, ys[1], w1, h1, "in", "Electricity price",
    "15-min series calibrated to\nPJM 2025 real-time prices\nPmax = $38.11/MWh (2025 median)")
box(x1, ys[2], w1, h1, "in", "Outage scenarios",
    "Median 0.473 h | Bad 0.605 h |\nCatastrophic 70.3 h per outage\n1.408 outages/yr, random timing\n100 Monte Carlo years each", bsize=9.2)
box(x1, ys[3], w1, h1, "in", "Block model",
    "Reduced-order model from the 3D\nsimulation: TPV power, coolant heat\nand insulation loss vs. stored energy")

# bus collecting the inputs
bx = 4.45
ax.plot([bx, bx], [ys[3] + h1/2, ys[0] + h1/2], color="#2F5D8A", lw=2.2, solid_capstyle="round")
for y in ys:
    arrow(x1 + w1 + 0.04, y + h1/2, bx, y + h1/2, color="#2F5D8A", style="-")

# ---- column 2: operating strategy and sizing
x2, w2 = 4.95, 3.30
box(x2, 6.25, w2, 1.85, "proc", "Operating strategy",
    "(the variable compared)\nArbitrage: no charge reserved,\ntrades on price\nBackup-only: blocks held full,\ndischarge only in outages")
box(x2, 1.30, w2, 2.55, "proc", "Battery sizing",
    "Fewest blocks that carry the\n970 MW peak through one\nmedian outage from full charge\n\n→ N = 606 blocks\n→ 21.4 GWh thermal storage\n→ charging capped at 970 MW")
arrow(bx, 2.58, x2 - 0.03, 2.58, color="#2F5D8A")           # inputs -> sizing

# ---- column 3: 15-min dispatch loop
x3, y3, w3, h3 = 9.05, 0.75, 4.25, 7.55
ax.add_patch(FancyBboxPatch((x3, y3), w3, h3, boxstyle="round,pad=0.02,rounding_size=0.15",
                            fc=C["loop"][0], ec=C["loop"][1], lw=1.4, ls=(0, (5, 3))))
ax.text(x3 + w3/2, y3 + h3 - 0.15, "Every 15-min step (35,040 per year)",
        ha="center", va="top", fontsize=11.5, fontweight="bold", color="#555555")

rx, rw, rh = x3 + 0.22, w3 - 0.85, 0.98
rules = [
    ("1. Grid out?",            "Blocks supply the load;\nshortfall = unserved load"),
    ("2. Price > Pmax?",        "Discharge to offset load\n(only above the reserve)"),
    ("3. Price < Pmax?",        "Charge from grid (≤ 970 MW)"),
    ("4. Otherwise",            "Hold: shutters closed,\nonly insulation loss"),
]
ry = [6.55, 5.30, 4.05, 2.80]
for (t, b), y in zip(rules, ry):
    box(rx, y, rw, rh, "rule", t, b, tsize=10.5, bsize=9.3, pad=0.12)
for ya, yb in zip(ry[:-1], ry[1:]):
    ax.text(rx + rw/2, (ya + yb + rh)/2, "if no ↓", ha="center", va="center",
            fontsize=8.5, color="#777777", style="italic")
box(rx, 1.05, rw, 1.30, "proc", "Update stored energy",
    "E(t+Δt) = E(t) + (P_charge − P_TPV\n   − P_coolant − P_insulation)·Δt", tsize=10.5, bsize=9.0)
# loop-back arrow, routed in the gutter right of the rule boxes
lx = rx + rw + 0.22
ax.plot([rx + rw + 0.02, lx, lx], [1.70, 1.70, 7.05], color="#9A9A9A", lw=1.3)
arrow(lx, 7.05, rx + rw + 0.04, 7.05, color="#9A9A9A", lw=1.3)
ax.text(lx + 0.17, 4.4, "next step", rotation=90, ha="center", va="center",
        fontsize=8.5, color="#777777", style="italic")
arrow(rx + rw/2, ry[-1] - 0.02, rx + rw/2, 2.42, color="#7A7A7A", lw=1.2)

# feeds into the loop
arrow(bx, 5.55, x3 - 0.03, 5.55, color="#2F5D8A")              # inputs -> dispatch
arrow(x2 + w2 + 0.03, 7.15, x3 - 0.03, 7.15, color="#B5651D")  # strategy -> dispatch
arrow(x2 + w2 + 0.03, 2.58, x3 - 0.03, 2.58, color="#B5651D")  # sizing -> dispatch
ax.text((x2 + w2 + x3)/2, 7.32, "reserve", ha="center", va="bottom", fontsize=8.5, color="#B5651D")
ax.text((x2 + w2 + x3)/2, 2.75, "N blocks", ha="center", va="bottom", fontsize=8.5, color="#B5651D")
ax.text((bx + x3)/2 + 0.2, 5.72, "load, price,\noutages, block model", ha="center", va="bottom",
        fontsize=8.5, color="#2F5D8A")

# ---- column 4: outputs
x4, w4 = 13.7, 2.15
box(x4, 2.15, w4, 4.75, "out", "Outputs",
    "for each strategy\nand scenario\n(mean of 100 years)\n\n"
    "• Unserved load\n   (kWh/yr, %)\n• Round-trip\n   efficiency\n• Self-discharge\n   (%/day)\n"
    "• Charging cost\n• Charging CO₂\n• Capex", tsize=11.5, bsize=9.4)
arrow(x3 + w3 + 0.03, 4.5, x4 - 0.03, 4.5, color="#3C7A35", lw=1.8)

fig.savefig("model_flow_diagram.png", dpi=200, bbox_inches="tight", facecolor="white")
print("saved")
