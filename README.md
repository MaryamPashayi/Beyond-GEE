# Chapter 5. Beyond GEE: Platforms and Pipelines

Companion code for the chapter in *Geospatial Big Data Analysis in the Cloud with Google Earth Engine: Learning to Map Our World Pixel by Pixel*, by Maryam Pashaei, Saeid Amini and Saeid Homayouni.

Each example computes a cloud-masked median NDVI from Sentinel-2 Level-2A for an area east of Rasht, Gilan, Iran (49.72–49.82° E, 37.22–37.29° N), 1–30 June 2025, on a 10 m grid in UTM zone 39N (EPSG:32639).

The examples are for teaching. They are not a benchmark or an operational pipeline.

## Files

| File | Purpose | Account needed | Output |
|---|---|---|---|
| `common.py` | Area, dates, CRS, NDVI and saving functions | None | None |
| `aws_earth_search.py` | AWS open data through Earth Search | None | `ndvi_aws.tif` |
| `aws_lambda.py` | AWS Lambda handler that lists scenes | AWS | List of scene IDs |
| `mpc_stackstac.py` | Microsoft Planetary Computer and Stackstac | None | `ndvi_mpc.tif` |
| `sentinel_hub_cdse.py` | Sentinel Hub API on Copernicus Data Space | Copernicus Data Space | `ndvi_sentinelhub.tif` |
| `odc_index_example.sh`, `s2_product.odc-product.yaml` | Set up and index Open Data Cube | PostgreSQL database | Indexed datasets |
| `odc_load.py` | Load from Open Data Cube | PostgreSQL database | `ndvi_odc.tif` |

## Installation

Python 3.12 is recommended.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Running the examples

### AWS and Planetary Computer

```bash
python aws_earth_search.py
python mpc_stackstac.py
```

### Sentinel Hub

Create an OAuth client in your Copernicus Data Space account, then:

```bash
export SH_CLIENT_ID="your-client-id"
export SH_CLIENT_SECRET="your-client-secret"
python sentinel_hub_cdse.py
```

Never put these values in the code or commit them to a repository.

### Open Data Cube

You need a running PostgreSQL server (version 15 or later) and an empty database. The shell script needs Bash (on Windows, use WSL).

```bash
export ODC_DEFAULT_DB_URL="postgresql+psycopg2://USER:PASSWORD@localhost:5432/odc"
bash odc_index_example.sh
python odc_load.py
```

### AWS Lambda

Deploy `aws_lambda.py` with the `pystac-client` package, set the handler to `aws_lambda.lambda_handler`, and test with:

```json
{"bbox": [49.72, 37.22, 49.82, 37.29], "period": "2025-06-01/2025-06-30"}
```

## Notes on comparing results

Outputs will not be identical across platforms.

- Scale and offset: the Python examples convert raw values with (DN − 1000) / 10000, which applies to processing baseline 04.00 and later. Check the metadata before changing the dates or collection, and do not apply the offset twice.
- Compositing: the AWS and ODC examples mosaic by solar day, Sentinel Hub mosaics by orbit, and the Stackstac example takes the median of all tiles.
- Catalogs may hold different scenes or processing versions. Record item IDs and processing baselines.
- A median NDVI is not an accuracy assessment. Validate against independent reference data before using it for decisions.

## License

MIT. See `LICENSE`. The license covers the code only. Satellite data remain subject to each provider's terms.
