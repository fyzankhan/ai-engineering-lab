from pydantic import BaseModel, ConfigDict, Field, field_validator


class GroqStatusResponse(BaseModel):
    configured: bool
    model: str
    provider: str = "Groq"
    message: str


class GroqModelsResponse(BaseModel):
    models: list[str]
    default_model: str


class GroqGenerateRequest(BaseModel):
    model: str | None = None
    system_prompt: str = Field(default="You are a helpful assistant.", max_length=20_000)
    user_prompt: str = Field(min_length=1, max_length=100_000)
    temperature: float = Field(default=0.0, ge=0.0, le=2.0)
    max_tokens: int = Field(default=512, ge=1, le=8192)

    @field_validator("system_prompt", "user_prompt")
    @classmethod
    def trim_prompts(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Prompt must not be empty")
        return value


class GroqGenerateResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    request_id: str
    response: str
    model: str
    input_tokens: int | None
    output_tokens: int | None
    total_tokens: int | None
    latency_ms: float
    finish_reason: str | None
    response_metadata: dict[str, object]

