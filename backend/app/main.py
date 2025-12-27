from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.transcript import router as transcript_router
from app.api.chat import router as chat_router
from dotenv import load_dotenv
import os

load_dotenv()
print("OPENAI_API_KEY loaded:", bool(os.getenv("OPENAI_API_KEY")))

app = FastAPI(title="YouTube Transcript API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(transcript_router, prefix="/api")
app.include_router(chat_router, prefix="/api")

@app.get("/")
def health():
    return {"status": "ok"}
