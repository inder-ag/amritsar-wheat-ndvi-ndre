# Multi-Date Rabi Wheat Canopy Saturation: NDVI vs. Red-Edge NDRE (Amritsar)

Reproducible QGIS and Python (`geopandas`, `rasterio`, `WarpedVRT`, `scipy`, `matplotlib`) workflow comparing broadband **NDVI** and Red-Edge **NDRE** across 12 contiguous irrigated winter wheat plots (`6.783 ha`, blocks `BLK_A`, `BLK_B`, `BLK_C`) in Amritsar / Verka, Punjab, India across four 2025–2026 Sentinel-2C Level-2A scenes (tile `T43SDR`).

![4-date Rabi wheat NDVI vs NDRE trajectory](outputs/rabi_ndvi_vs_ndre_curve.png)

## 4-Date Seasonal Summary (`n = 12` Core Plots)

| Date | Plots | NDVI Mean (Range) | NDVI Span | NDRE Mean (Range) | NDRE Span |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `2025-12-07` | 12 | `0.469` (`0.155–0.849`) | `0.694` | `0.250` (`0.110–0.553`) | `0.443` |
| `2026-01-21` | 12 | `0.858` (`0.720–0.948`) | `0.228` | `0.532` (`0.402–0.593`) | `0.191` |
| `2026-02-25` | 12 | `0.884` (`0.838–0.912`) | `0.073` | `0.626` (`0.563–0.703`) | `0.141` |
| `2026-03-27` | 12 | `0.704` (`0.427–0.962`) | `0.535` | `0.425` (`0.203–0.642`) | `0.439` |

At peak canopy closure (`2026-02-25`), broadband NDVI compressed nearly tenfold from its December spread (`0.694` down to `0.073`; Pearson `r = 0.18`, `R² = 0.03`, `p = 0.572` with NDRE), whereas Red-Edge NDRE retained nearly twice the spread (`0.141`), separated plots with matching NDVI (`AMR_02` vs. `AMR_06`), and highlighted internal plot heterogeneity (`AMR_01` SD `0.053`, `AMR_12` SD `0.037`).

![Dual-panel NDVI vs NDRE peak-canopy map](outputs/amritsar_ndvi_vs_ndre_20260225.png)

![Farmer walk-list priority ranking](outputs/farmer_walk_list_20260225.png)

## Methods & Processing

* **Plot geometry:** Digitized in `EPSG:32643` (WGS 84 / UTM zone 43N), topology-validated (zero overlaps or invalid geometries), and buffered inward by `-10 m` with miter joins (`plots_core_10m`, `15–46` valid pixels per core polygon) to exclude bunds, roads, and adjacent buildings.
* **Sentinel-2C L2A preprocessing:** Bands `B04` (`10 m`), `B05` (`20 m`, bilinearly resampled to `10 m`), `B08` (`10 m`), and `SCL` (`20 m`, nearest-neighbour resampled to `10 m`) aligned via `rasterio.vrt.WarpedVRT`, masked to `SCL` classes `4` (vegetation) and `5` (bare soil), and scaled with baseline `N0512` reflectance offset `(DN - 1000) / 10000`.

## Repository Structure

```text
amritsar-wheat-ndvi-ndre/
├── scripts/
│   ├── 01_validate_and_correlate.py
│   ├── 02_extract_band_reflectance.py
│   ├── 03_rank_field_walk_priority.py
│   ├── 04_plot_field_walk_chart.py
│   └── 05_multidate_rabi_trajectory.py
└── outputs/
    ├── amritsar_ndvi_vs_ndre_20260225.pdf
    ├── amritsar_ndvi_vs_ndre_20260225.png
    ├── farmer_walk_list_20260225.png
    └── rabi_ndvi_vs_ndre_curve.png
```

## Scope & Caveats

* Satellite-only pilot without destructive tissue-nitrogen or grain-yield calibration.
* Resampling `20 m` `B05` pixels onto a `10 m` grid aligns arrays for band math without adding native sub-20 m detail.
*
