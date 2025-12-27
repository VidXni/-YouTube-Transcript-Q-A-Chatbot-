from langchain_community.document_loaders import YoutubeLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.services.embeddings import EmbeddingService


def fetch_split_and_embed(url: str):
    url = str(url).strip()

    if "youtube.com" in url and "watch?v=" in url:
        video_id = url.split("watch?v=")[-1].split("&")[0]
        url = f"https://youtu.be/{video_id}"

    loader = YoutubeLoader.from_youtube_url(
        url,
        add_video_info=False
    )

    docs = loader.load()
    if not docs:
        raise ValueError("No transcript available")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    split_docs = splitter.split_documents(docs)
    chunks = [doc.page_content for doc in split_docs]

    # Embed
    embedding_service = EmbeddingService()
    embeddings = embedding_service.embed_documents(chunks)

    return chunks, embeddings
