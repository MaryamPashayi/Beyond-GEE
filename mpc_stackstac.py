from common import BBOX, PERIOD, CRS, median_ndvi, save_ndvi
import pystac_client, planetary_computer, stackstac

catalog = pystac_client.Client.open(
    "https://planetarycomputer.microsoft.com/api/stac/v1",
    modifier=planetary_computer.sign_inplace)
items = catalog.search(collections=["sentinel-2-l2a"],
                       bbox=BBOX, datetime=PERIOD).item_collection()
cube = stackstac.stack(items, assets=["B04", "B08", "SCL"],
                       bounds_latlon=BBOX, epsg=32639,
                       resolution=10, rescale=False,
                       xy_coords="center")

ndvi_mpc = median_ndvi(cube.sel(band="B04"), cube.sel(band="B08"),
                       cube.sel(band="SCL")).compute()
save_ndvi(ndvi_mpc, "ndvi_mpc.tif")
