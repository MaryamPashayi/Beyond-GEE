import pystac_client

def lambda_handler(event, context):
    catalog = pystac_client.Client.open(
        "https://earth-search.aws.element84.com/v1")
    search = catalog.search(collections=["sentinel-2-c1-l2a"],
                            bbox=event["bbox"],
                            datetime=event["period"])
    return {"scene_ids": [item.id for item in search.items()]}
