from pydantic import BaseModel, Field


class QuestionRequest(BaseModel):
    role: str = Field(default="Frontend Engineer", min_length=2)
    topics: list[str] = Field(default_factory=list)
    difficulty: str = "mid"
    count: int = Field(default=5, ge=1, le=10)


class InterviewQuestion(BaseModel):
    id: str
    question: str
    topic: str
    difficulty: str


class AnswerSubmission(BaseModel):
    question: str
    answer: str = Field(min_length=5)
    topic: str = "General"
    difficulty: str = "mid"


class EvaluationResponse(BaseModel):
    valid: bool = True
    score: int
    feedback: str
    strengths: list[str]
    improvements: list[str]
    topic: str
    relevance: float | None = None
    coherence: float | None = None
    category_scores: dict[str, int] | None = None


class InterviewSession(BaseModel):
    id: str
    role: str
    score: int
    topics: list[str]
    feedback: str
    created_at: str
