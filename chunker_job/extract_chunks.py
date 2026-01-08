
from google.cloud.documentai import Document



def parse_gcs_uri(gcs_uri: str):
    gcs_uri = gcs_uri[5:]
    bucket_name, _, blob_path = gcs_uri.partition("/")
    return bucket_name, blob_path


def extract_text_from_anchor(document_text: str, text_anchor) -> str:
    extracted_parts = []

    for segment in text_anchor.text_segments:
        start_index = int(segment.start_index or 0)
        end_index = int(segment.end_index or 0)

        if end_index > start_index:
            extracted_parts.append(document_text[start_index:end_index])

    return "".join(extracted_parts).strip()





def extract_chunks(document: Document) -> list:
    document_text = document.text
    chunks = []
    chunk_index = 0

    # 1) Tabelas
    for page in document.pages:
        page_number = page.page_number

        for table_index, table in enumerate(page.tables):
            table_lines = []

            for row in table.body_rows:
                row_cells = []
                for cell in row.cells:
                    cell_text = extract_text_from_anchor(
                        document_text,
                        cell.layout.text_anchor,
                    )
                    row_cells.append(cell_text)

                if any(row_cells):
                    table_lines.append(" | ".join(row_cells))

            table_text = "\n".join(table_lines).strip()
            if not table_text:
                continue

            chunks.append(
                {
                    "chunk_index": chunk_index,
                    "reading_order": chunk_index,
                    "content_type": "table",
                    "page_number": page_number,
                    "chunk_text": table_text,
                    "meta": {"source": "pages.tables", "table_index": table_index},
                }
            )
            chunk_index += 1

    # 2) Parágrafos
    for page in document.pages:
        page_number = page.page_number

        for paragraph_index, paragraph in enumerate(page.paragraphs):
            paragraph_text = extract_text_from_anchor(
                document_text,
                paragraph.layout.text_anchor,
            )

            if not paragraph_text:
                continue

            content_type = (
                "title"
                if len(paragraph_text) <= 80 and paragraph_text.isupper()
                else "paragraph"
            )

            chunks.append(
                {
                    "chunk_index": chunk_index,
                    "reading_order": chunk_index,
                    "content_type": content_type,
                    "page_number": page_number,
                    "chunk_text": paragraph_text,
                    "meta": {"source": "pages.paragraphs", "paragraph_index": paragraph_index},
                }
            )
            chunk_index += 1

    return chunks
