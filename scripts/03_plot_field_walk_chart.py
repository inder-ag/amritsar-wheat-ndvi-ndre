from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

root = Path(__file__).resolve().parent.parent
csv_path = root / "data" / "processed" / "farmer_walk_list_20260225.csv"
out_png = root / "outputs" / "farmer_walk_list_20260225.png"
out_png.parent.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(csv_path).iloc[::-1]

color_map = {
    1: "#c0392b",
    2: "#e67e22",
    3: "#d4ac0d",
    4: "#2d6a4f",
}
label_map = {
    1: "Priority 1: Walk first (low NDRE + patchy)",
    2: "Priority 2: Walk second (low NDRE)",
    4: "Priority 4: Skip extra input (rich & even)",
}

colors = [color_map[p] for p in df["priority"]]

fig, ax = plt.subplots(figsize=(8.5, 5.2), dpi=300)
ax.barh(
    df["plot_id"],
    df["ndre_mean"],
    xerr=df["ndre_stdev"],
    color=colors,
    edgecolor="#1f2933",
    linewidth=0.5,
    capsize=3,
    ecolor="#1f2933",
)

ax.axvline(0.60, color="#7f8c8d", linestyle="--", linewidth=1.0)
ax.text(0.602, -0.4, "NDRE cutoff (0.60)", fontsize=7.5, color="#555555")

ax.set_xlim(0.45, 0.75)
ax.set_xlabel("Plot-Core Mean NDRE (±1 SD) — Sentinel-2C, 25 Feb 2026")
ax.set_title("Amritsar Wheat Farmer Walk List Ranked by Field Priority", fontsize=11.5, fontweight="bold")

handles = [
    plt.Rectangle((0, 0), 1, 1, color=color_map[p], label=label_map[p])
    for p in (1, 2, 4)
]
ax.legend(handles=handles, loc="lower right", fontsize=7.5, frameon=True)
ax.grid(axis="x", linestyle=":", alpha=0.5)
ax.set_axisbelow(True)
ax.text(0.602, 11.35, "NDRE cutoff (0.60)", fontsize=7.5, color="#555555")
fig.tight_layout()
fig.savefig(out_png, dpi=300, bbox_inches="tight")
print(f"Saved PNG to: {out_png}")
