from google.cloud.documentai import (
    DocumentProcessorServiceClient,
    ProcessRequest,
    GcsDocument,
)


def call_documentai_layout_parser(
    project_id: str,
    location: str,
    processor_id: str,
    processor_version: str,
    gcs_uri: str,
):
    api_endpoint = f"{location}-documentai.googleapis.com"

    client = DocumentProcessorServiceClient(client_options={"api_endpoint": api_endpoint})

    processor_name = client.processor_version_path(project_id, location, processor_id, processor_version)

    gcs_document = GcsDocument(gcs_uri=gcs_uri, mime_type="application/pdf")

    request = ProcessRequest(name=processor_name, gcs_document=gcs_document)
    
    result = client.process_document(request=request)
    return result.document