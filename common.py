"""Shared settings and functions used by the examples."""
import numpy as np
import rioxarray  # noqa: F401  (adds the .rio accessor)
import xarray as xr

BBOX = [49.72, 37.22, 49.82, 37.29]   # lon/lat, EPSG:4326
PERIOD = "2025-06-01/2025-06-30"
CRS = "EPSG:32639"                    # UTM zone 39N

def median_ndvi(red, nir, scl):
    # Keep vegetation (4), bare soil (5), and water (6) pixels
    clear = scl.isin([4, 5, 6]) & (red > 0) & (nir > 0)
    # Raw digital numbers to reflectance (processing baseline 04.00+)
    r = (red.astype("float32") - 1000) / 10000
    n = (nir.astype("float32") - 1000) / 10000
    ndvi = ((n - r) / (n + r)).where(clear & ((n + r) > 0))
    return ndvi.median("time")


def save_ndvi(ndvi, path, crs=CRS):
    """Save a 2-D NDVI array (dims y, x) as a GeoTIFF and print a summary."""
    out = xr.DataArray(ndvi.values.astype("float32"), dims=("y", "x"),
                       coords={"y": ndvi.y.values, "x": ndvi.x.values})
    out = out.rio.write_crs(crs).rio.write_nodata(np.nan)
    out.rio.to_raster(path)

    valid = int(np.isfinite(out.values).sum())
    print(f"Saved {path}: {out.sizes['x']} x {out.sizes['y']} pixels")
    print(f"Valid pixels: {valid} of {out.size}")
    if valid:
        print(f"Mean NDVI: {float(out.mean()):.3f}")
    else:
        print("No clear pixels found: check the dates, area and mask.")
