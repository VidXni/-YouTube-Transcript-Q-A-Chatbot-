# YouTube Transcript Q&A Chatbot

**Paste a YouTube link, get a transcript-grounded chatbot in seconds.**

This project fetches a YouTube video's transcript, splits and embeds it, stores it in a vector store, and lets you chat with the video — asking questions and getting answers pulled directly from what was actually said, not a generic LLM guess.

---

## Table of Contents

- [Overview](#overview)
- [How It Works](#how-it-works)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Backend Setup](#backend-setup)
  - [Frontend Setup](#frontend-setup)
- [Environment Variables](#environment-variables)
- [API Reference](#api-reference)
- [Usage](#usage)
- [Known Limitations](#known-limitations)
- [Roadmap](#roadmap)
- [License](#license)

---

## Overview

The app has two parts:

- A **FastAPI backend** that pulls a YouTube video's transcript, chunks it, embeds the chunks with OpenAI, stores them in an in-memory vector store, and answers questions by retrieving the most relevant chunks and passing them to an LLM.
- A lightweight **vanilla HTML/CSS/JS frontend** — no framework, no build step — where you paste a video URL, load its transcript, and chat with it directly in the browser.

## How It Works

1. **Submit a URL** — the frontend sends a YouTube URL to `POST /api/transcript`.
2. **Fetch & chunk** — the backend loads the transcript via `YoutubeLoader`, and splits it into overlapping chunks (`chunk_size=1000`, `chunk_overlap=200`) using LangChain's `RecursiveCharacterTextSplitter`.
3. **Embed & store** — each chunk is embedded with OpenAI's `text-embedding-3-small` and stored in an in-memory vector store, tagged with metadata (`video_id`, `video_url`, `chunk_index`).
4. **Ask a question** — the frontend sends a question and the current `video_id` to `POST /api/chat`.
5. **Retrieve & answer** — the backend retrieves the top-*k* (default 4) most similar chunks *for that specific video*, builds a context-grounded prompt, and calls `gpt-4o-mini` to produce a friendly, transcript-based answer.

## Tech Stack

**Backend**
- [FastAPI](https://fastapi.tiangolo.com/) — REST API
- [LangChain](https://www.langchain.com/) — `YoutubeLoader`, `RecursiveCharacterTextSplitter`, `InMemoryVectorStore`
- [OpenAI](https://platform.openai.com/) — `gpt-4o-mini` for chat, `text-embedding-3-small` for embeddings
- [youtube-transcript-api](https://pypi.org/project/youtube-transcript-api/) / [pytube](https://pypi.org/project/pytube/) — transcript fetching
- [uv](https://docs.astral.sh/uv/) — Python package/dependency management

**Frontend**
- Vanilla HTML, CSS, and JavaScript (no build tooling required)

## Project Structure

```
YouTube-Transcript-Q-A-Chatbot/
├── backend/
│   ├── app/
│   │   ├── main.py                   # FastAPI app, CORS, router registration
│   │   ├── config.py                 # Loads OPENAI_API_KEY from .env
│   │   ├── api/
│   │   │   ├── transcript.py         # POST /api/transcript
│   │   │   └── chat.py               # POST /api/chat
│   │   ├── schemas/
│   │   │   └── models.py             # Pydantic request/response models
│   │   └── services/
│   │       ├── youtube.py            # Fetch, chunk, and embed a transcript
│   │       ├── embeddings.py         # OpenAI embedding wrapper
│   │       ├── vector_store.py       # In-memory vector store (add/retrieve)
│   │       └── chat.py               # Retrieval + prompt + LLM call
│   ├── test_embeddings.py
│   ├── test_vectorstore.py
│   ├── main.py
│   └── pyproject.toml
└── frontend/
    ├── index.html                    # Two-column UI: chat + raw transcript output
    ├── script.js                     # Fetch calls to the backend API
    └── style.css
```

## Getting Started

### Prerequisites

- Python 3.10+
- An [OpenAI API key](https://platform.openai.com/api-keys)
- [uv](https://docs.astral.sh/uv/getting-started/installation/) (Python package manager)
- A modern web browser (frontend has no build step)

### Backend Setup

```bash
# Clone the repo
git clone https://github.com/VidXni/-YouTube-Transcript-Q-A-Chatbot-.git
cd -YouTube-Transcript-Q-A-Chatbot-/backend

# Install dependencies
uv sync

# Configure environment variables (see below)
echo "OPENAI_API_KEY=your-openai-api-key-here" > .env

# Run the development server
uv run uvicorn app.main:app --reload
```

The API runs at `http://localhost:8000`, with interactive docs at `/docs`.

### Frontend Setup

The frontend is static — no build step needed. From the `frontend/` directory, either:

```bash
# Option 1: open directly
open index.html          # macOS
# or just double-click index.html

# Option 2: serve it (avoids any local file/CORS quirks)
npx serve .
```

The frontend calls the backend at `http://localhost:8000` (hardcoded in `script.js`), so make sure the backend is running first.

## Environment Variables

Create a `.env` file inside `backend/`:

| Variable | Required | Description |
|---|---|---|
| `OPENAI_API_KEY` | ✅ | OpenAI API key used for embeddings and chat completion |

The app will refuse to start if `OPENAI_API_KEY` is missing.

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Health check |
| `POST` | `/api/transcript` | Fetch, chunk, embed, and store a video's transcript |
| `POST` | `/api/chat` | Ask a question about a previously indexed video |

**`POST /api/transcript`**

```jsonc
// Request
{ "url": "https://www.youtube.com/watch?v=VIDEO_ID" }

// Response
{
  "chunks": [
    { "text": "...", "embedding": [0.01, -0.02, "..."] }
  ]
}
```

**`POST /api/chat`**

```jsonc
// Request
{ "video_id": "VIDEO_ID", "message": "What does the speaker say about X?" }

// Response
{ "answer": "..." }
```

## Usage

1. Start the backend (`uvicorn app.main:app --reload`) and open the frontend.
2. Paste a YouTube URL and click **Get Transcript** — the video is fetched, chunked, embedded, and stored, and the raw chunks appear in the output panel.
3. Type a question in the chat box and click **Send** — the answer comes back grounded in that video's transcript.

## Known Limitations

- The vector store is **in-memory only** — all indexed transcripts are lost on backend restart, and the app currently isn't designed for multiple concurrent users sharing the same store.
- Videos without an available transcript/captions can't be indexed.
- The frontend's API base URL is hardcoded to `http://localhost:8000`, so deploying the frontend elsewhere requires updating `script.js`.
- No conversation history — each question is answered independently.

## Roadmap

- [ ] Persistent vector store (e.g. Chroma on disk, or a hosted vector DB)
- [ ] Multi-turn conversation memory
- [ ] Configurable frontend API base URL (env-driven instead of hardcoded)
- [ ] Support playlists / multiple videos per session

## License

No license has been specified for this project yet. Add a `LICENSE` file (e.g. MIT) to make the terms of use explicit for others.

---

Built by [Viduni](https://github.com/VidXni) as part of a portfolio of applied AI/ML and full-stack engineering projects.
