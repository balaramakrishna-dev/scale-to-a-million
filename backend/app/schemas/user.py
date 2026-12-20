from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    """Request body for registering."""

    email: EmailStr
    name: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=8, max_length=128)


class UserOut(BaseModel):
    """A user as returned by the API. Never includes the password hash."""

    id: int
    email: str
    name: str
    created_at: datetime
