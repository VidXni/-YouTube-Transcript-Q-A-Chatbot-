from pydantic import BaseModel, HttpUrl
from typing import List


class TranscriptRequest(BaseModel):
    url: HttpUrl

class TranscriptChunk(BaseModel):
    text: str
    embedding: List[float]

class TranscriptResponse(BaseModel):
    chunks: List[TranscriptChunk]

class ChatRequest(BaseModel):
    video_id: str
    query: str


class ChatResponse(BaseModel):
    answer: str