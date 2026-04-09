from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional


# ── Auth ──────────────────────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, examples=["Alice Smith"])
    email: EmailStr = Field(..., examples=["alice@example.com"])
    password: str = Field(..., min_length=6, examples=["secret123"])
    role: Optional[str] = Field("student", examples=["student"])


class LoginRequest(BaseModel):
    email: EmailStr = Field(..., examples=["alice@example.com"])
    password: str = Field(..., examples=["secret123"])


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ── User ──────────────────────────────────────────────────────────────────────

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    role: str


# ── Profile ───────────────────────────────────────────────────────────────────

class ProfileCreate(BaseModel):
    bio: Optional[str] = Field(None, examples=["Passionate about ML and education tech."])
    education: Optional[str] = Field(None, examples=["B.Tech Computer Science, IIT Delhi"])
    experience_level: Optional[str] = Field(None, examples=["intermediate"])


class ProfileOut(ProfileCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int


# ── Skills ────────────────────────────────────────────────────────────────────

class UserSkillCreate(BaseModel):
    skill_name: str = Field(..., min_length=1, examples=["Python"])
    level: int = Field(..., ge=1, le=5, description="1 = Beginner, 5 = Expert", examples=[3])


class UserSkillOut(UserSkillCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
