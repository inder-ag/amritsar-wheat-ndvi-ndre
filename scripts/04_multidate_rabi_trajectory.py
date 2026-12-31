from pathlib import Path
import geopandas as gpd
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
from rasterio.enums import Resampling
from rasterio.mask import mask
from rasterio.vrt import WarpedVRT

root = Path(__file__).resolve().parent.parent
scenes_dir = root / "data" / "raw"
proc = root / "data" / "processed"
out_csv = proc / "rabi_multidate_stats.csv"
out_png = root / "outputs" / "rabi_ndvi_vs_ndre_curve.png"

plots = gpd.read_file(proc / "amritsar_plots.gpkg", layer="plots_core_10m").to_crs("EPSG:32643")
plots["plot_id"] = plots["plot_id"].str.strip().str.upper()

def find_band(folder: Path, token: str) -> Path:
    t = token.lower()
    matches = [p for p in folder.rglob("*.jp2") if t in p.name.lower()]
    if not matches:
        raise FileNotFoundError(f"Missing {token} band in {folder} (found: {[p.name for p in folder.glob('*.jp2')]})")
    return matches[0]

def clip_aligned(band_path: Path, ref_src, geom: list, method: Resampling) -> np.ndarray:
    with rasterio.open(band_path) as src:
        with WarpedVRT(
            src,
            crs=ref_src.crs,
            transform=ref_src.transform,
            width=ref_src.width,
            height=ref_src.height,
            resampling=method,
        ) as vrt:
            arr, _ = mask(vrt, geom, crop=True, nodata=0)
    return arr[0]

records = []
scene_folders = sorted(p for p in scenes_dir.iterdir() if p.is_dir())
assert scene_folders, f"No date folders found inside {scenes_dir}"

for folder in scene_folders:
    obs_date = folder.name
    b04_path = find_band(folder, "B04")
    b05_path = find_band(folder, "B05")
    b08_path = find_band(folder, "B08")
    scl_path = find_band(folder, "SCL")

    with rasterio.open(b04_path) as ref_src:
        for _, row in plots.iterrows():
            geom = [row.geometry.__geo_interface__]
            b04_dn = clip_aligned(b04_path, ref_src, geom, Resampling.nearest).astype("float32")
            b05_dn = clip_aligned(b05_path, ref_src, geom, Resampling.bilinear).astype("float32")
            b08_dn = clip_aligned(b08_path, ref_src, geom, Resampling.nearest).astype("float32")
            scl = clip_aligned(scl_path, ref_src, geom, Resampling.nearest)

            clear = np.isin(scl, [4, 5]) & (b04_dn > 0) & (b05_dn > 0) & (b08_dn > 0)
            b04 = np.where(clear, (b04_dn - 1000.0) / 10000.0, np.nan)
            b05 = np.where(clear, (b05_dn - 1000.0) / 10000.0, np.nan)
            b08 = np.where(clear, (b08_dn - 1000.0) / 10000.0, np.nan)

            ndvi = (b08 - b04) / (b08 + b04)
            ndre = (b08 - b05) / (b08 + b05)
            n_px = int(np.sum(~np.isnan(ndvi)))
            if n_px == 0:
                continue

            records.append({
                "obs_date": obs_date,
                "plot_id": row["plot_id"],
                "block_id": row["block_id"],
                "n_px": n_px,
                "ndvi_mean": float(np.nanmean(ndvi)),
                "ndre_mean": float(np.nanmean(ndre)),
            })
    print(f"Processed scene: {obs_date}")

ts = pd.DataFrame(records)
ts["obs_date"] = pd.to_datetime(ts["obs_date"])
ts = ts.sort_values(["obs_date", "plot_id"])
ts.to_csv(out_csv, index=False)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.4), dpi=300, sharex=True)
highlight = {"AMR_01": "#c0392b", "AMR_06": "#2d6a4f", "AMR_12": "#e67e22"}

for pid, grp in ts.groupby("plot_id"):
    color = highlight.get(pid, "#9aa5b1")
    lw = 2.0 if pid in highlight else 0.9
    alpha = 0.95 if pid in highlight else 0.55
    label = pid if pid in highlight else None
    ax1.plot(grp["obs_date"], grp["ndvi_mean"], marker="o", ms=3.5, color=color, lw=lw, alpha=alpha, label=label)
    ax2.plot(grp["obs_date"], grp["ndre_mean"], marker="o", ms=3.5, color=color, lw=lw, alpha=alpha, label=label)

for ax, title, ylabel in [
    (ax1, "NDVI Trajectory (Saturates Mid-Season)", "Plot-Core Mean NDVI"),
    (ax2, "Red-Edge NDRE Trajectory (Separates Plots)", "Plot-Core Mean NDRE"),
]:
    ax.set_title(title, fontsize=10, fontweight="bold")
    ax.set_ylabel(ylabel)
    ax.grid(linestyle=":", alpha=0.5)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))

ax2.legend(title="Key plots (grey = other 9)", fontsize=7.5, title_fontsize=7.5, frameon=True)
fig.suptitle("Rabi Wheat Seasonal Growth Curve — Amritsar Core Plots (T43SDR)", fontsize=11.5, fontweight="bold")
fig.tight_layout()
fig.savefig(out_png, dpi=300, bbox_inches="tight")
print(f"Saved CSV: {out_csv}\nSaved PNG: {out_png}")
from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parent.parent
ts = pd.read_csv(root / "data" / "processed" / "rabi_multidate_stats.csv")

summary = (
    ts.groupby("obs_date")
    .agg(
        n_plots=("plot_id", "count"),
        ndvi_mean=("ndvi_mean", "mean"),
        ndvi_min=("ndvi_mean", "min"),
        ndvi_max=("ndvi_mean", "max"),
        ndre_mean=("ndre_mean", "mean"),
        ndre_min=("ndre_mean", "min"),
        ndre_max=("ndre_mean", "max"),
    )
    .reset_index()
)
summary["ndvi_span"] = summary["ndvi_max"] - summary["ndvi_min"]
summary["ndre_span"] = summary["ndre_max"] - summary["ndre_min"]

print("| Date | Plots | NDVI Mean (Range) | NDVI Span | NDRE Mean (Range) | NDRE Span |")
print("| :--- | :---: | :---: | :---: | :---: | :---: |")
for _, r in summary.iterrows():
    print(
        f"| {r['obs_date']} | {int(r['n_plots'])} "
        f"| {r['ndvi_mean']:.3f} ({r['ndvi_min']:.3f}–{r['ndvi_max']:.3f}) "
        f"| {r['ndvi_span']:.3f} "
        f"| {r['ndre_mean']:.3f} ({r['ndre_min']:.3f}–{r['ndre_max']:.3f}) "
        f"| {r['ndre_span']:.3f} |"
    )