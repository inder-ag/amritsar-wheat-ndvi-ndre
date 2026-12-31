from pathlib import Path
import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.mask import mask

root = Path(__file__).resolve().parent.parent
proc = root / "data" / "processed"
gpkg = proc / "amritsar_plots.gpkg"

plots = gpd.read_file(gpkg, layer="plots_core_10m").to_crs("EPSG:32643")
print(f"Loaded {len(plots)} core polygons | CRS: {plots.crs}\n")

def read_reflectance(tif_path: Path, geom: list) -> np.ndarray:
    with rasterio.open(tif_path) as src:
        arr, _ = mask(src, geom, crop=True, nodata=0)
    dn = arr[0].astype("float32")
    return np.where(dn > 0, (dn - 1000.0) / 10000.0, np.nan)

rows = []
for _, row in plots.iterrows():
    geom = [row.geometry.__geo_interface__]
    b04 = read_reflectance(proc / "B04_clean.tif", geom)
    b05 = read_reflectance(proc / "B05_clean.tif", geom)
    b08 = read_reflectance(proc / "B08_clean.tif", geom)

    ndvi = (b08 - b04) / (b08 + b04)
    ndre = (b08 - b05) / (b08 + b05)
    rows.append({
        "plot_id": row["plot_id"],
        "n_px": int(np.sum(~np.isnan(ndvi))),
        "py_ndvi_mean": round(float(np.nanmean(ndvi)), 4),
        "py_ndre_mean": round(float(np.nanmean(ndre)), 4),
    })

out_df = pd.DataFrame(rows).sort_values("plot_id")
print(out_df.to_string(index=False))