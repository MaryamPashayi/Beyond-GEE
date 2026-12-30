from common import BBOX, PERIOD, CRS, median_ndvi, save_ndvi
from datacube import Datacube

dc = Datacube(app="chapter5")
ds = dc.load(product="sentinel_2_c1_l2a",   # name in the YAML
             measurements=["red", "nir", "scl"],
             x=(BBOX[0], BBOX[2]), y=(BBOX[1], BBOX[3]),
             time=("2025-06-01", "2025-06-30"),
             output_crs=CRS, resolution=(-10, 10),
             group_by="solar_day",
             dask_chunks={"x": 1024, "y": 1024})
ndvi_odc = median_ndvi(ds.red, ds.nir, ds.scl).compute()
save_ndvi(ndvi_odc, "ndvi_odc.tif")
