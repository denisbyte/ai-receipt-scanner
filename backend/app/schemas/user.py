from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.user import UserRole


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserStatusUpdate(BaseModel):
    active: bool


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    role: UserRole
    active: bool

    # Permet la conversion directe des objets SQLAlchemy.
    model_config = ConfigDict(from_attributes=True)

