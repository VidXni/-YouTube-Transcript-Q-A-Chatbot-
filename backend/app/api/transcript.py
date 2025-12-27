from fastapi import APIRouter, HTTPException
from app.schemas.models import (
    TranscriptRequest,
    TranscriptResponse,
    TranscriptChunk,
)
from app.services.youtube import fetch_split_and_embed
from app.services.vector_store import add_chunks 
router = APIRouter()

def extract_video_id(url: str) -> str:
    if "v=" in url:
        return url.split("v=")[-1].split("&")[0]
    elif "youtu.be/" in url:
        return url.split("youtu.be/")[-1].split("?")[0]
    else:
        raise ValueError("Invalid YouTube URL")

@router.post("/transcript", response_model=TranscriptResponse)
def get_transcript(payload: TranscriptRequest):
    try:
        # Existing behavior (unchanged)
        chunks, embeddings = fetch_split_and_embed(str(payload.url))
        video_id = extract_video_id(str(payload.url))
        # ---- NEW: store in Chroma (in-memory) ----
        metadatas = [
            {
                "video_id": video_id,
                "source": "youtube",
                "video_url": str(payload.url),
                "chunk_index": i,
            }
            for i in range(len(chunks))
        ]

        add_chunks(chunks, metadatas)
        # -----------------------------------------

        # Existing response format (unchanged)
        response_chunks = [
            TranscriptChunk(text=chunk, embedding=emb)
            for chunk, emb in zip(chunks, embeddings)
        ]

        return {"chunks": response_chunks}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
