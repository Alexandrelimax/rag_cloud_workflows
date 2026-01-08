import json
import os
from functions_framework import http

from gcs_io import read_jsonl_from_gcs
from vectorstore_writer import add_chunks_to_bigquery_vectorstore


@http
def embed_and_write(request):
    request_json = request.get_json(silent=True) or {}

    run_id = request_json["run_id"]
    doc_id = request_json["doc_id"]
    chunks_gcs_uri = request_json["chunks_gcs_uri"]

    target = request_json["target"]
    project_id = target["project_id"]
    dataset_name = target["dataset"]
    table_name = target["table"]
    location = target["location"]  # ex: "us-central1"

    embedding_model_name = os.getenv("EMBEDDING_MODEL_NAME")

    # Lê chunks gerados pelo chunker
    chunk_rows = read_jsonl_from_gcs(chunks_gcs_uri)

    if not chunk_rows:
        response_body = json.dumps(
            {"status": "OK", "inserted_chunks": 0, "note": "No chunks found"},
            ensure_ascii=False,
        )
        return (response_body, 200)

    # Converte chunks para (texts, metadatas)
    texts = []
    metadatas = []

    for row in chunk_rows:
        texts.append(row["chunk_text"])

        metadatas.append(
            {
                "run_id": run_id,
                "doc_id": doc_id,
                "chunk_id": row["chunk_id"],
                "chunk_index": row["chunk_index"],
                "reading_order": row["reading_order"],
                "content_type": row["content_type"],
                "page_number": row["page_number"],
                "source_pdf_gcs_uri": row.get("source_pdf_gcs_uri"),
                "chunking_strategy": row.get("chunking_strategy"),
            }
        )

    inserted = add_chunks_to_bigquery_vectorstore(
        project_id=project_id,
        dataset_name=dataset_name,
        table_name=table_name,
        location=location,
        embedding_model_name=embedding_model_name,
        texts=texts,
        metadatas=metadatas,
    )

    response_body = json.dumps(
        {
            "status": "OK",
            "inserted_chunks": inserted,
            "total_chunks": len(chunk_rows),
            "embedding_model": embedding_model_name,
            "chunks_gcs_uri": chunks_gcs_uri,
        },
        ensure_ascii=False,
    )

    return (response_body, 200)
