"""
Pydantic schemas for the text summarizer API.

Separating models from logic allows the response contract to evolve
independently — swap the LLM backend without changing what callers receive.
"""

from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    text: str = Field(
        ...,
        min_length=20,
        description="The block of text to analyze.",
        examples=["Our Q3 planning meeting covered..."],
    )


class AnalysisResult(BaseModel):
    summary: str = Field(description="A concise 2–3 sentence summary of the text.")
    action_items: list[str] = Field(
        description="Exactly 3 concrete, actionable next steps extracted from the text.",
        min_length=3,
        max_length=3,
    )
    word_count: int = Field(description="Word count of the original input.")
    model_used: str = Field(description="The AI model that produced this result.")
