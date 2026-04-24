# Text Summarizer API

A lightweight FastAPI service that takes a block of text and returns an AI-generated summary with 3 concrete action items — all in structured JSON.

## What I Built

A small **analysis pipeline** exposed as a REST API:

```
POST /analyze  →  { summary, action_items, word_count, model_used }
```

The project is structured as a 4-layer pipeline rather than a single file, even at this scale:

| File | Responsibility |
|---|---|
| `models.py` | Pydantic request/response schemas — the API contract |
| `prompts.py` | Prompt templates as a first-class module |
| `analyzer.py` | LLM interaction and output parsing — the core pipeline |
| `main.py` | HTTP routing only — stays thin on purpose |

This separation means you can swap the LLM backend, tweak prompts, or change the response schema independently — the same kind of modularity you'd want in a real production service.

## Running It

**1. Install dependencies**
```bash
pip install -r requirements.txt
```

**2. Set your API key**
```bash
cp .env.example .env
# Add your Gemini API key to .env
# Get one free at https://aistudio.google.com/apikey
```

**3. Start the server**
```bash
uvicorn main:app --reload
```

**4. Try it**
```bash
# curl
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "Our Q3 planning covered three things: shipping the mobile onboarding flow, migrating to PostgreSQL, and evaluating AI code review tools."}'

# or run the included smoke test
python test_api.py
```

**5. Interactive docs**  
FastAPI auto-generates docs at [http://localhost:8000/docs](http://localhost:8000/docs).

## Sample Response

```json
{
  "summary": "The Q3 planning session identified three key initiatives: improving mobile onboarding to address a 42% drop-off rate, migrating the user-service database to PostgreSQL, and piloting an AI-assisted code review tool. Engineering leads will evaluate available options and present a recommendation at the next all-hands.",
  "action_items": [
    "Ship the redesigned mobile onboarding flow before the end of the month to reduce the 42% drop-off rate.",
    "Migrate the user-service primary data store from Redis to PostgreSQL before the next sprint begins.",
    "Evaluate CodeRabbit, Cursor, and a custom Claude integration and present a code review tool recommendation at the next all-hands."
  ],
  "word_count": 98,
  "model_used": "gemini-2.5-flash"
}
```
