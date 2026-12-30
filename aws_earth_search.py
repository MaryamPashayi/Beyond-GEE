from common import BBOX, PERIOD, CRS, median_ndvi, save_ndvi
import pystac_client
import odc.stac

catalog = pystac_client.Client.open(
    "https://earth-search.aws.element84.com/v1")
items = catalog.search(collections=["sentinel-2-c1-l2a"],
                       bbox=BBOX, datetime=PERIOD).item_collection()
ds = odc.stac.load(items, bands=["red", "nir", "scl"], bbox=BBOX,
                   crs=CRS, resolution=10, groupby="solar_day",
                   chunks={"x": 1024, "y": 1024})

ndvi_aws = median_ndvi(ds.red, ds.nir, ds.scl).compute()
save_ndvi(ndvi_aws, "ndvi_aws.tif")
