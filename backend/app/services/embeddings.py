from langchain_openai import OpenAIEmbeddings
from app.config import OPENAI_API_KEY

class EmbeddingService:
    def __init__(self):
        self.embedder = OpenAIEmbeddings(
            model="text-embedding-3-small",
            openai_api_key=OPENAI_API_KEY,
        )

    def embed_documents(self, texts):
        return self.embedder.embed_documents(texts)

    def embed_query(self, query):
        return self.embedder.embed_query(query)

_embedding_service = EmbeddingService()

def get_embedding_service() -> EmbeddingService:
    return _embedding_service