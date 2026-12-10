from typing import Literal, Any
from pydantic import BaseModel, Field

class TestIdea(BaseModel):
    name: str = Field(min_length=3, max_length=120)
    scenario_type: Literal["positive", "negative", "boundary", "security"]
    actor: str = Field(min_length=1, max_length=80)
    action: str = Field(min_length=1, max_length=240)
    expected_result: str = Field(min_length=1, max_length=300)

class ExtractedRequirement(BaseModel):
    requirement_id: str = Field(pattern=r"^REQ-\d{3}$")
    statement: str = Field(min_length=8, max_length=500)
    category: Literal["functional","authorization","validation","data_integrity","security","business_rule"]
    actor: str = Field(min_length=1, max_length=80)
    action: str = Field(min_length=1, max_length=200)
    resource: str = Field(min_length=1, max_length=120)
    expected_behavior: str = Field(min_length=1, max_length=300)
    risk: Literal["low","medium","high","critical"]
    test_ideas: list[TestIdea] = Field(min_length=1, max_length=8)

class RequirementAnalysisRequest(BaseModel):
    requirements_text: str = Field(min_length=20, max_length=12000)

class RequirementAnalysisResponse(BaseModel):
    requirements: list[ExtractedRequirement]
    assumptions: list[str] = []
    clarification_questions: list[str] = []

class VerifyRequest(BaseModel):
    requirements_text: str = Field(min_length=20, max_length=12000)

class TestExecutionResult(BaseModel):
    requirement_id: str
    test_name: str
    status: Literal["PASS","FAIL","UNSUPPORTED"]
    template_id: str | None = None
    evidence: dict[str, Any] | None = None
    message: str | None = None

class VerifyResponse(BaseModel):
    requirements: list[ExtractedRequirement]
    assumptions: list[str]
    clarification_questions: list[str]
    total: int
    passed: int
    failed: int
    unsupported: int
    requirement_coverage: dict[str, int]
    verdict: Literal["BLOCKED","READY WITH WARNINGS","READY"]
    results: list[TestExecutionResult]
