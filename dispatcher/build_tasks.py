import json

from google.cloud.tasks_v2.types import Task, HttpRequest, OAuthToken, HttpMethod


def build_workflow_task(
    *,
    workflow_exec_url: str,
    workflow_oauth_sa_email: str,
    workflow_input: dict,
) -> Task:

    request_body = {
        "argument": json.dumps(workflow_input, ensure_ascii=False)
    }

    return Task(
        http_request=HttpRequest(
            http_method=HttpMethod.POST,
            url=workflow_exec_url,
            headers={"Content-Type": "application/json"},
            body=json.dumps(request_body, ensure_ascii=False).encode("utf-8"),
            oauth_token=OAuthToken(
                service_account_email=workflow_oauth_sa_email,
                scope="https://www.googleapis.com/auth/cloud-platform",
            ),
        )
    )