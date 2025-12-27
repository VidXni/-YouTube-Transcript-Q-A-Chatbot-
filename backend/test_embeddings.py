from app.services.embeddings import get_embedding_service

embedder = get_embedding_service()

vec = embedder.embed_query("Hello world")

print("Embedding length:", len(vec))
print("First 5 values:", vec[:])
