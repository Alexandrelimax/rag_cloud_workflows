import json
from functions_framework import http
from google.cloud.storage import Client as StorageClient
from datetime import datetime, timezone

from call_documentai import call_documentai_layout_parser
from extract_chunks import extract_chunks, parse_gcs_uri


@http
def docai_chunk(request):
    payload = request.get_json(silent=True) or {}

    project_id = payload["project_id"]
    location = payload["location"]
    processor_id = payload["processor_id"]
    processor_version = payload["processor_version"]

    run_id = payload["run_id"]
    document_id = payload["doc_id"]
    source_pdf_gcs_uri = payload["gcs_uri"]
    artifact_base = payload["artifact_base"]

    # 1) Document AI
    document = call_documentai_layout_parser(
        project_id=project_id,
        location=location,
        processor_id=processor_id,
        processor_version=processor_version,
        gcs_uri=source_pdf_gcs_uri,
    )

    # 2) Chunking
    chunks = extract_chunks(document)

    # 3) Persistência
    output_bucket, output_prefix = parse_gcs_uri(artifact_base)
    output_blob_path = f"{output_prefix}/chunks.jsonl"

    created_at = datetime.now(timezone.utc).isoformat()
    lines = []

    for chunk in chunks:
        chunk_id = f"{document_id}#{chunk['chunk_index']}"

        lines.append(
            json.dumps(
                {
                    "run_id": run_id,
                    "doc_id": document_id,
                    "chunk_id": chunk_id,
                    "source_pdf_gcs_uri": source_pdf_gcs_uri,
                    "chunk_index": chunk["chunk_index"],
                    "reading_order": chunk["reading_order"],
                    "content_type": chunk["content_type"],
                    "page_number": chunk["page_number"],
                    "chunk_text": chunk["chunk_text"],
                    "meta": chunk["meta"],
                    "created_at": created_at,
                    "chunking_strategy": "docai_layout_parser_v1",
                },
                ensure_ascii=False,
            )
        )

    storage_client = StorageClient()
    bucket = storage_client.bucket(output_bucket)
    blob = bucket.blob(output_blob_path)

    jsonl_content = "\n".join(lines)
    if jsonl_content:
        jsonl_content += "\n"

    blob.upload_from_string(jsonl_content, content_type="application/x-ndjson")

    response_body = json.dumps(
        {
            "status": "OK",
            "chunks_gcs_uri": f"gs://{output_bucket}/{output_blob_path}",
            "chunks_count": len(chunks),
        },
        ensure_ascii=False,
    )

    return (response_body, 200)