from pydantic import BaseModel, EmailStr
from datetime import date
# Add these at the bottom of src/schemas/auth.py



class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str
    department: str
    designation: str
    joining_date: date
    manager_id: str | None = None
    role: str = "employee"
    is_active: bool = True


class EmployeeResponse(BaseModel):
    id: str
    name: str
    email: EmailStr
    department: str
    designation: str
    joining_date: date
    manager_id: str | None = None
    role: str
    is_active: bool


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

EmployeeRegister = RegisterRequest
Token = TokenResponse