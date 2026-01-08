import json
import os

from functions_framework import http
from google.cloud.tasks import CloudTasksClient

from build_task import build_workflow_task


@http
def dispatch_backfill(request):
    body = request.get_json(silent=True) or {}

    run_id = body["run_id"]
    documents = body["documents"]  # lista de {doc_id, gcs_uri, ...}

    project_id = os.environ["PROJECT_ID"]
    location = os.environ["TASKS_LOCATION"]      # ex: us-central1
    queue_id = os.environ["TASKS_QUEUE_ID"]      # ex: rag-ingest-queue

    # Workflow alvo (executions.create)
    workflow_exec_url = os.environ["WORKFLOW_EXEC_URL"]
    # ex: https://workflowexecutions.googleapis.com/v1/projects/<proj>/locations/<loc>/workflows/<wf>/executions

    # Service Account usada pelo Cloud Tasks para pegar OAuth token e chamar Workflows API
    workflow_oauth_sa_email = os.environ["WORKFLOW_OAUTH_SA_EMAIL"]

    tasks_client = CloudTasksClient()
    queue_path = tasks_client.queue_path(project_id, location, queue_id)

    tasks_created = 0

    for doc in documents:
        workflow_input = {
            "run_id": run_id,
            "doc_id": doc["doc_id"],
            "gcs_uri": doc["gcs_uri"],
            # opcionais (se você quiser)
            "bucket": doc.get("bucket"),
            "object_name": doc.get("object_name"),
            "generation": doc.get("generation"),
            "correlation_id": doc.get("correlation_id"),
        }

        task = build_workflow_task(
            workflow_exec_url=workflow_exec_url,
            workflow_oauth_sa_email=workflow_oauth_sa_email,
            workflow_input=workflow_input,
        )

        tasks_client.create_task(parent=queue_path, task=task)
        tasks_created += 1

    response_body = json.dumps(
        {"status": "OK", "run_id": run_id, "tasks_created": tasks_created},
        ensure_ascii=False,
    )
    return (response_body, 200)