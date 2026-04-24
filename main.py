"""
FastAPI application — the routing layer.

Intentionally thin: all logic lives in analyzer.py, all schemas in models.py.
main.py only handles HTTP concerns (routing, error mapping, startup).
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

from analyzer import analyze
from models import AnalyzeRequest, AnalysisResult

app = FastAPI(
    title="Text Summarizer API",
    description=(
        "Accepts a block of text and returns an AI-generated summary "
        "and 3 concrete action items in structured JSON."
    ),
    version="1.0.0",
)


@app.get("/health")
def health_check():
    """Liveness probe — confirms the server is running."""
    return {"status": "ok"}


@app.post("/analyze", response_model=AnalysisResult)
def analyze_text(request: AnalyzeRequest):
    """
    Analyze a block of text.

    Returns a structured response containing:
    - **summary**: 2–3 sentence overview of the text.
    - **action_items**: 3 concrete, actionable next steps.
    - **word_count**: Word count of the original input.
    - **model_used**: The AI model that produced the result.
    """
    try:
        result = analyze(request.text)
    except RuntimeError as exc:
        # Config error (missing API key) — 500 with a clear message
        raise HTTPException(status_code=500, detail=str(exc))
    except ValueError as exc:
        # LLM returned unparseable output — surface as 502 (bad gateway)
        raise HTTPException(status_code=502, detail=str(exc))

    return result


@app.exception_handler(Exception)
async def generic_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected error occurred.", "error": str(exc)},
    )
