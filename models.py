# Файл с Pydantic-моделями данных
from pydantic import BaseModel, EmailStr, Field
from typing import Optional


class LoginRequest(BaseModel):
    username: Optional[str] = Field(default="user123")
    password: Optional[str] = Field(default="password123")



class UserCreate(BaseModel):
    name: str
    email: EmailStr
    age: Optional[int] = Field(default=None, gt=0)
    is_subscribed: Optional[bool] = None