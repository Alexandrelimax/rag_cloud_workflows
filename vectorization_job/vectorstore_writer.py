from langchain_google_community import BigQueryVectorStore
from langchain_google_genai import GoogleGenerativeAIEmbeddings
# from langchain_google_vertexai import VertexAIEmbeddings
# embedding = VertexAIEmbeddings(model_name=embedding_model_name)


def add_chunks_to_bigquery_vectorstore(
    *,
    project_id: str,
    dataset_name: str,
    table_name: str,
    location: str,
    embedding_model_name: str,
    texts: list[str],
    metadatas: list[dict],
) -> int:
    # Embeddings via LangChain (usa ADC/IAM do serviço)
    embedding = GoogleGenerativeAIEmbeddings(model=embedding_model_name, vertexai=True)

    # BigQuery Vector Store via LangChain
    vector_store = BigQueryVectorStore(
        project_id=project_id,
        dataset_name=dataset_name,
        table_name=table_name,
        location=location,
        embedding=embedding,
    )

    # add_texts gera embeddings e persiste (por isso é o “motor” que você quer)
    vector_store.add_texts(texts=texts, metadatas=metadatas)

    return len(texts)
