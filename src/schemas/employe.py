from datetime import date
from typing import Optional
from pydantic import BaseModel, EmailStr, Field
from enum import Enum
class Role(str,Enum):
    EMPLOYEE = "employee"
    MANAGER = "manager"
    ADMIN = "admin"

class EmployeeBase(BaseModel):
    name: str
    email: EmailStr 
    department: str
    designation: str
    joining_date: date 
    manager_id: Optional[str] = None
    role:Role = Role.EMPLOYEE
    is_active: bool = True


class EmployeeCreate(EmployeeBase):
    password: Optional[str] = Field(default=None, examples=["StrongPass@123"])


class EmployeeUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    department: Optional[str] = None
    designation: Optional[str] = None
    joining_date: Optional[date] = None
    manager_id: Optional[str] = None
    role: Optional[Role] = None
    is_active: Optional[bool] = None

class EmployeeResponse(EmployeeBase):
    id: str


