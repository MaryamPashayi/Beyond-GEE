import os

import numpy as np
import xarray as xr
from pyproj import Transformer

from common import BBOX, CRS, save_ndvi
from sentinelhub import (SHConfig, SentinelHubRequest, DataCollection,
    MimeType, BBox, CRS as SHCRS)

config = SHConfig()
config.sh_client_id = os.environ["SH_CLIENT_ID"]
config.sh_client_secret = os.environ["SH_CLIENT_SECRET"]
config.sh_base_url = "https://sh.dataspace.copernicus.eu"
config.sh_token_url = ("https://identity.dataspace.copernicus.eu/auth/"
    "realms/CDSE/protocol/openid-connect/token")

evalscript = """
//VERSION=3
function setup() {
  return {input: ["B04", "B08", "SCL", "dataMask"],
          output: {bands: 1, sampleType: "FLOAT32"},
          mosaicking: "ORBIT"};
}
function evaluatePixel(samples) {
  let v = samples.filter(s => s.dataMask == 1 &&
                         [4, 5, 6].includes(s.SCL) && s.B04 > 0 && s.B08 > 0)
    .map(s => (s.B08 - s.B04) / (s.B08 + s.B04))
    .sort((a, b) => a - b);
  if (v.length == 0) return [NaN];
  let m = Math.floor(v.length / 2);
  return [v.length % 2 ? v[m] : (v[m - 1] + v[m]) / 2];
}
"""

# Same 10 m UTM grid as the other examples
to_utm = Transformer.from_crs("EPSG:4326", CRS, always_xy=True)
xmin, ymin, xmax, ymax = to_utm.transform_bounds(*BBOX)
xmin, ymin = np.floor(xmin / 10) * 10, np.floor(ymin / 10) * 10
xmax, ymax = np.ceil(xmax / 10) * 10, np.ceil(ymax / 10) * 10
width, height = int((xmax - xmin) / 10), int((ymax - ymin) / 10)
roi = BBox((xmin, ymin, xmax, ymax), crs=SHCRS("32639"))
s2 = DataCollection.SENTINEL2_L2A.define_from(
    "s2l2a_cdse", service_url=config.sh_base_url)
request = SentinelHubRequest(
    evalscript=evalscript,
    input_data=[SentinelHubRequest.input_data(
        data_collection=s2,
        time_interval=("2025-06-01", "2025-06-30"))],
    responses=[SentinelHubRequest.output_response(
        "default", MimeType.TIFF)],
    bbox=roi, size=(width, height),
    config=config)
ndvi_sh = request.get_data()[0]

# Attach pixel-centre coordinates and save
ndvi_grid = xr.DataArray(
    ndvi_sh, dims=("y", "x"),
    coords={"y": ymax - 5 - 10 * np.arange(height),
            "x": xmin + 5 + 10 * np.arange(width)})
save_ndvi(ndvi_grid, "ndvi_sentinelhub.tif")
