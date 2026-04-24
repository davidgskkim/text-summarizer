"""
Core analysis pipeline.

Encapsulates the LLM interaction so main.py stays a thin routing layer.
The pipeline is intentionally structured as discrete steps so individual
stages (preprocess → call → parse → validate) can be extended independently.
"""

import json
import os

from google import genai
from google.genai import types
from dotenv import load_dotenv

from models import AnalysisResult
from prompts import SYSTEM_PROMPT, build_user_prompt

load_dotenv()

# ---------------------------------------------------------------------------
# Model config — externalised so it's easy to swap or A/B test models
# ---------------------------------------------------------------------------
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
MAX_TOKENS = 512  # Summaries are short; cap tokens to keep responses fast


def _get_client() -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is not set. "
            "Copy .env.example to .env and add your key."
        )
    return genai.Client(api_key=api_key)


def _call_llm(client: genai.Client, text: str) -> str:
    """
    Single LLM call. Returns raw text content from the model.

    Using a system prompt + user turn (rather than cramming everything into
    one message) gives the model a cleaner role context and tends to produce
    more consistent structured output.
    """
    response = client.models.generate_content(
        model=MODEL,
        contents=build_user_prompt(text),
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            max_output_tokens=MAX_TOKENS,
            temperature=0.2,  # Low temp for deterministic structured output
        ),
    )
    return response.text


def _parse_response(raw: str) -> dict:
    """
    Parse and lightly validate the model's JSON output.

    LLMs occasionally wrap JSON in markdown fences even when instructed not to;
    this strips them as a defensive measure before parsing.
    """
    cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Model returned non-JSON output: {raw!r}") from exc


def analyze(text: str) -> AnalysisResult:
    """
    Full analysis pipeline:
      1. Call the LLM with structured prompts
      2. Parse the JSON response
      3. Validate and return a typed result

    Raises ValueError if the model output can't be parsed.
    Raises RuntimeError if the API key is missing.
    """
    client = _get_client()
    raw = _call_llm(client, text)
    data = _parse_response(raw)

    return AnalysisResult(
        summary=data["summary"],
        action_items=data["action_items"],
        word_count=len(text.split()),
        model_used=MODEL,
    )
