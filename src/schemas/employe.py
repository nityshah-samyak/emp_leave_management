<<<<<<< HEAD
from datetime import date
from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class EmployeeBase(BaseModel):
    name: str
    email: EmailStr 
    department: str
    designation: str
    joining_date: date 
    manager_id: Optional[str] = None
    role: str = "employee"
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
    role: Optional[str] = None
    is_active: Optional[bool] = None

    
=======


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
>>>>>>> bb9d44a6fd69a9dad345c1d7073cfa02f072aa1c


class EmployeeResponse(EmployeeBase):
    id: str
<<<<<<< HEAD
=======

    



>>>>>>> bb9d44a6fd69a9dad345c1d7073cfa02f072aa1c
