from fastapi import APIRouter
from pydantic import BaseModel
from app.services.chat import chat_with_video

router = APIRouter()

class ChatRequest(BaseModel):
    video_id: str
    message: str

class ChatResponse(BaseModel):
    answer: str

@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    answer = chat_with_video(
        user_query=req.message,
        video_id=req.video_id
    )
    return {"answer": answer}
