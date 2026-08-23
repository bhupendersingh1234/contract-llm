"""Contract tests -- no network, no server, milliseconds to run."""
import pytest
from pydantic import ValidationError

from schemas import ResumeReview, ReviewRequest, Usage


def test_valid_request():
    req = ReviewRequest(
        session_id="abc12345",
        resume_text=" ".join(["word"] * 30),
        role="AI Engineer",
    )
    assert req.temperature == 0.2


def test_rejects_short_resume():
    with pytest.raises(ValidationError) as exc:
        ReviewRequest(session_id="abc12345", resume_text="too short")
    assert "at least 20 words" in str(exc.value)


def test_rejects_unknown_field():
    with pytest.raises(ValidationError) as exc:
        ReviewRequest(
            session_id="abc12345",
            resume_text=" ".join(["word"] * 30),
            temprature=0.9,
        )
    assert exc.value.errors()[0]["type"] == "extra_forbidden"


def test_rejects_bad_session_id():
    with pytest.raises(ValidationError):
        ReviewRequest(session_id="bad id!!!!", resume_text=" ".join(["word"] * 30))


def test_llm_output_score_bounds():
    with pytest.raises(ValidationError):
        ResumeReview(
            overall_score=130,
            strengths=["a"],
            weaknesses=["b"],
            verdict="hire",
        )


def test_llm_output_rejects_hallucinated_verdict():
    with pytest.raises(ValidationError):
        ResumeReview(
            overall_score=80,
            strengths=["a"],
            weaknesses=["b"],
            verdict="definitely_hire",
        )


def test_usage_computed_fields():
    u = Usage(prompt_tokens=1000, completion_tokens=1000)
    assert u.total_tokens == 2000
    assert u.cost_usd == pytest.approx(0.75)
    assert "cost_usd" in u.model_dump()
