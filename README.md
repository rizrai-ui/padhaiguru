# PadhaiGuru

Voice-first doubt solver for school students in India. Tap the mic, speak a doubt in Hindi, English or a mix,
and get a simple explanation, an everyday example, a spoken answer and a quick voice quiz.

Built for the Scaler x Wispr Flow "Build for Bharat" hackathon (Round 2).

## Quick start (no keys needed)

1. git clone https://github.com/rizrai-ui/padhaiguru.git
2. cd padhaiguru
3. docker compose up --build
4. Open http://localhost:8000 in Chrome

Live demo: https://padhaiguru.onrender.com (may take about a minute to wake up on the first visit)

## Run it (no keys needed)

    docker compose up --build

Open http://localhost:8000 for the app (API health check: /api/health). Without keys the app runs in demo mode: answers come from the built-in
study notes and the browser's own speech recognition and voice are used.

## Optional keys

Copy `.env.example` to `.env` and set `SARVAM_API_KEY` (speech-to-text, text-to-speech and the chat model).
`OPENAI_API_KEY` can be used for the explanation step instead. `GET /api/health` shows what is configured.

## Backend layout (backend/app)

| File | Job |
|---|---|
| `main.py` | FastAPI endpoints: health, transcribe, ask, tts, quiz-check |
| `stt.py`, `tts.py` | Sarvam speech APIs behind small adapters; "key not set" falls back to the browser |
| `llm.py` | Explanation step on any OpenAI-compatible endpoint, answering only from retrieved notes |
| `rag.py` | Keyword retrieval over `data/knowledge.json` (English, Hindi and Hinglish keywords) |
| `demo.py` | Answers from the notes when there is no model key |

## Tests

    cd backend && pip install -r requirements-dev.txt && pytest
