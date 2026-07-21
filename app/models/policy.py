from pydantic import BaseModel, Field


class PolicySource(BaseModel):
    section: str
    excerpt: str
    source: str
    score: float = Field(ge=0, le=1)


class PolicyAnswer(BaseModel):
    message: str
    sources: list[PolicySource] = Field(default_factory=list)
    is_fallback: bool = False
    error: bool = False
