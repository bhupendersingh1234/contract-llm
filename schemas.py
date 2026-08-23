"""All request/response/LLM-output contracts for the service."""
from typing import Annotated, Dict, List, Literal, Optional, Union

from pydantic import BaseModel, ConfigDict, Field, computed_field, model_validator

# --- reusable constrained types -------------------------------------------
SessionId = Annotated[str, Field(min_length=8, max_length=36, pattern=r"^[a-zA-Z0-9_-]+$")]
Prompt = Annotated[str, Field(min_length=1, max_length=8000)]
Temperature = Annotated[float, Field(ge=0.0, le=2.0)]
Score = Annotated[int, Field(ge=0, le=100)]


# --- API request/response --------------------------------------------------
class ReviewRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    session_id: SessionId
    resume_text: Prompt
    role: str = Field("AI Engineer", max_length=120)
    temperature: Temperature = 0.2

    @model_validator(mode="after")
    def enough_content(self):
        if len(self.resume_text.split()) < 20:
            raise ValueError("resume_text must contain at least 20 words")
        return self


# --- LLM structured output -------------------------------------------------
class ResumeReview(BaseModel):
    model_config = ConfigDict(extra="forbid")

    overall_score: Score
    strengths: Annotated[List[str], Field(min_length=1, max_length=5)]
    weaknesses: Annotated[List[str], Field(min_length=1, max_length=5)]
    verdict: Literal["strong_hire", "hire", "borderline", "no_hire"]


class Usage(BaseModel):
    prompt_tokens: int
    completion_tokens: int
    price_per_1k_prompt: float = 0.15
    price_per_1k_completion: float = 0.60

    @computed_field
    @property
    def total_tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens

    @computed_field
    @property
    def cost_usd(self) -> float:
        p = self.prompt_tokens / 1000 * self.price_per_1k_prompt
        c = self.completion_tokens / 1000 * self.price_per_1k_completion
        return round(p + c, 6)


class ReviewResponse(BaseModel):
    session_id: str
    review: ResumeReview
    usage: Usage
    attempts: int = Field(..., description="How many LLM calls were needed to get valid output")


# --- agent event stream (discriminated union) ------------------------------
class TextEvent(BaseModel):
    type: Literal["text"]
    content: str


class ToolCallEvent(BaseModel):
    type: Literal["tool_call"]
    tool_name: str
    arguments: Dict[str, object]


class ErrorEvent(BaseModel):
    type: Literal["error"]
    code: int
    detail: str


AgentEvent = Annotated[Union[TextEvent, ToolCallEvent, ErrorEvent], Field(discriminator="type")]
