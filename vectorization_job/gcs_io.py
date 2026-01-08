import json
from google.cloud.storage import Client as StorageClient


def parse_gcs_uri(gcs_uri: str):
    gcs_uri = gcs_uri[5:]
    bucket_name, _, blob_path = gcs_uri.partition("/")
    return bucket_name, blob_path


def read_jsonl_from_gcs(chunks_gcs_uri: str) -> list:
    bucket_name, blob_path = parse_gcs_uri(chunks_gcs_uri)

    storage_client = StorageClient()
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(blob_path)

    raw_text = blob.download_as_text(encoding="utf-8")

    rows = []
    for line in raw_text.splitlines():
        line = line.strip()
        if not line:
            continue
        rows.append(json.loads(line))

    return rows
