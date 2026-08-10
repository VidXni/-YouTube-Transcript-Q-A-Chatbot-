import tempfile
from langchain_community.document_loaders import YoutubeLoader
from langchain_community.document_loaders.blob_loaders.youtube_audio import YoutubeAudioLoader
from langchain_community.document_loaders.generic import GenericLoader
from langchain_community.document_loaders.parsers.audio import OpenAIWhisperParser
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.services.embeddings import EmbeddingService


def fetch_split_and_embed(url: str):
    url = str(url).strip()

    if "youtube.com" in url and "watch?v=" in url:
        video_id = url.split("watch?v=")[-1].split("&")[0]
        url = f"https://youtu.be/{video_id}"

    docs = []
    try:
        # Try to fetch the transcript directly
        loader = YoutubeLoader.from_youtube_url(
            url,
            add_video_info=False
        )
        docs = loader.load()
    except Exception as e:
        print(f"Transcript fetching with YoutubeLoader failed: {e}. Falling back to audio extraction.")

    if not docs:
        print("No transcript found with YoutubeLoader. Trying audio extraction.")
        try:
            with tempfile.TemporaryDirectory() as save_dir:
                loader = GenericLoader(
                    YoutubeAudioLoader([url], save_dir),
                    OpenAIWhisperParser()
                )
                docs = loader.load()
        except Exception as e:
            # Clean up the error message to be more user-friendly
            error_message = str(e)
            if "OPENAI_API_KEY" in error_message:
                error_message = "OpenAI API key is not set or invalid. Please check your environment variables."
            raise ValueError(f"Audio extraction failed: {error_message}")

    if not docs:
        raise ValueError("Could not retrieve transcript from YouTube. The video may not have a transcript available, or there was an issue with the audio transcription service.")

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
