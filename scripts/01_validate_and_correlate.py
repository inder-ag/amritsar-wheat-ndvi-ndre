from pathlib import Path
import pandas as pd
from scipy.stats import pearsonr

root = Path(__file__).resolve().parent.parent
csv_path = root / "data" / "processed" / "plots_veg_stats_20260225.csv"

df = pd.read_csv(csv_path)
df["plot_id"] = df["plot_id"].str.strip().str.upper()
df["block_id"] = df["block_id"].str.strip().str.upper()

assert df["plot_id"].is_unique, "Duplicate plot_id found!"
assert df[["ndvi_mean", "ndre_mean"]].isna().sum().sum() == 0, "Missing values found!"
assert (df["ndvi_count"] == df["ndre_count"]).all(), "Pixel counts do not match!"

print(f"Loaded {len(df)} plots | Total core area: {df['area_ha'].sum():.3f} ha\n")

block_summary = (
    df.groupby("block_id")
    .agg(
        n_plots=("plot_id", "count"),
        area_ha=("area_ha", "sum"),
        ndvi_mean=("ndvi_mean", "mean"),
        ndre_mean=("ndre_mean", "mean"),
        ndre_sd_mean=("ndre_stdev", "mean"),
    )
    .round(3)
)
print("Block summary:")
print(block_summary, "\n")

r_val, p_val = pearsonr(df["ndvi_mean"], df["ndre_mean"])
print(f"NDVI vs NDRE -> Pearson r = {r_val:.2f}, R^2 = {r_val**2:.2f}, p = {p_val:.3f}")
print(f"NDVI span = {df['ndvi_mean'].max() - df['ndvi_mean'].min():.3f}")
print(f"NDRE span = {df['ndre_mean'].max() - df['ndre_mean'].min():.3f}")

large_plots = df[df["area_ha"] > 0.50].sort_values("ndre_mean", ascending=False)
print(f"\nPlots > 0.50 ha ({len(large_plots)} of {len(df)} plots, sorted by NDRE):")
print(large_plots[["plot_id", "block_id", "area_ha", "ndre_mean"]].round(3).to_string(index=False))