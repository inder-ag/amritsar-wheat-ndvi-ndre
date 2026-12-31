from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parent.parent
csv_path = root / "data" / "processed" / "plots_veg_stats_20260225.csv"
out_path = root / "data" / "processed" / "farmer_walk_list_20260225.csv"

df = pd.read_csv(csv_path)
df["plot_id"] = df["plot_id"].str.strip().str.upper()
df["block_id"] = df["block_id"].str.strip().str.upper()


def assign_action(row: pd.Series) -> tuple[int, str]:
    low_ndre = row["ndre_mean"] < 0.60
    patchy = row["ndre_stdev"] > 0.030

    if low_ndre and patchy:
        return (1, "Walk first: low NDRE + uneven patches (check moisture, lodging, N)")
    if low_ndre:
        return (2, "Walk second: low NDRE (check leaf N, sowing date, or variety)")
    if patchy:
        return (3, "Walk third: uneven edges/spots inside plot")
    return (4, "Skip extra input: rich and even canopy")


tags = df.apply(assign_action, axis=1)
df["priority"] = [t[0] for t in tags]
df["action"] = [t[1] for t in tags]

walk_list = df.sort_values(
    by=["priority", "ndre_mean", "ndre_stdev"],
    ascending=[True, True, False],
)

cols = ["priority", "plot_id", "block_id", "area_ha", "ndre_mean", "ndre_stdev", "action"]
walk_list[cols].round(3).to_csv(out_path, index=False)

print(walk_list[cols].round(3).to_string(index=False))
print(f"\nSaved farmer walk list to: {out_path}")