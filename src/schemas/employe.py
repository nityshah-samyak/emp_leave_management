

from pydantic import BaseModel,Field,EmailStr
from typing import Optional
from datetime import date



class EmployeeBase(BaseModel):
    name: str = Field(..., examples=["Nitya Shah"])
    email: EmailStr = Field(..., examples=["nityashah@gmail.com"])
    department: str = Field(..., examples=["TECH"])
    designation: str = Field(..., examples=["Software Intern"])
    joining_date: date = Field(..., examples=["2026-12-07"])
    manager_id: Optional[str] = Field(default=None, examples=["67541a2b9f1c2e0012345678"])
    role: str = Field(default="employee", examples=["employee"])
    is_active: bool = Field(default=True, examples=[True])


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeUpdate(EmployeeBase):
    pass


class EmployeeResponse(EmployeeBase):
    id: str

    



