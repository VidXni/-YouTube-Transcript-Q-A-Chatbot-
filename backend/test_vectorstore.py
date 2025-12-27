from app.services.vector_store import add_chunks, get_vectorstore

texts = [
    "This is chunk one",
    "This is chunk two",
    "This is chunk three",
]

metadatas = [{"id": i} for i in range(len(texts))]

add_chunks(texts, metadatas)

vs = get_vectorstore()

results = vs.similarity_search("chunk two", k=1)

print("Retrieved text:", results[0].page_content)
print("Metadata:", results[0].metadata)
