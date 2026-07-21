from pydantic import BaseModel, Field, model_validator


class PolicyGeneration(BaseModel):
    message: str = Field(
        default="",
        description="A concise answer derived only from the supplied policy context.",
    )
    supported: bool = Field(
        description="Whether the supplied context directly supports the requested policy topic."
    )

    @model_validator(mode="after")
    def supported_answer_must_have_content(self) -> "PolicyGeneration":
        self.message = self.message.strip()
        if self.supported and not self.message:
            raise ValueError("A supported policy answer cannot be empty")
        return self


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
