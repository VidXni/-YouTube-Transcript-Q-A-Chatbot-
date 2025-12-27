from app.services.embeddings import get_embedding_service
from langchain_core.vectorstores import InMemoryVectorStore

# Create vector store once (in-memory)
vectorstore = InMemoryVectorStore(
    embedding=get_embedding_service()
)

def add_chunks(texts: list[str], metadatas: list[dict]):
    """
    Add texts with metadata to the in-memory vector store.
    """
    if len(texts) != len(metadatas):
        raise ValueError("texts and metadatas must be the same length")

    vectorstore.add_texts(
        texts=texts,
        metadatas=metadatas
    )

    print(f"[VectorStore] Stored {len(texts)} chunks")
    print(f"[VectorStore] Total chunks: {len(vectorstore.store)}")
    print("[VectorStore] Sample metadata:", metadatas[0])


def retrieve_similar_chunks(
    query: str,
    k: int = 4,
    filters: dict | None = None
):
    """
    Retrieve relevant chunks from the in-memory vector store.
    """

    filter_fn = None
    if filters:
        filter_fn = lambda doc: all(
            doc.metadata.get(k) == v
            for k, v in filters.items()
        )

    docs = vectorstore.similarity_search(
        query=query,
        k=k,
        filter=filter_fn
    )

    print(f"[VectorStore] Retrieved {len(docs)} chunks")
    return docs
