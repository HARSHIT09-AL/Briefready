
from pydantic import BaseModel, ConfigDict, Field


class AnalysisRequest(BaseModel):
    client_request: str = Field(
        min_length=10,
        description="Original client project request"
    )


class Requirement(BaseModel):
    text: str
    status: str
    evidence: str


class AnalysisResponse(BaseModel):
    confirmed: list[Requirement]
    unclear: list[Requirement]
    missing: list[str]
    questions: list[str]


class ProjectBrief(BaseModel):
    model_config = ConfigDict(extra="ignore")

    project_title: str
    project_overview: str
    original_request: str
    confirmed_scope: list[Requirement]
    unclear_requirements: list[Requirement]
    missing_information: list[str]
    clarification_questions: list[str]
    timeline: str = "To be confirmed"
    responsibilities: str = "To be confirmed"
    acceptance_criteria: list[str] = Field(
        default_factory=lambda: [
            "To be confirmed with the client"
        ]
    )


class UserCreate(BaseModel):
    email: str
    password: str = Field(min_length=8)


class UserResponse(BaseModel):
    id: int
    email: str

    model_config = ConfigDict(from_attributes=True)


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
