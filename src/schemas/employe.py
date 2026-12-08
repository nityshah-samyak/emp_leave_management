

from pydantic import BaseModel,Field,EmailStr
from typing import Optional

class EmployeeBase(BaseModel):
    name: str=Field(...,examples=["nity shah"])
    email: EmailStr=Field(...,examples=["nityshah@gmail.com"])
    department: str=Field(...,examples=["TECH"])
    role: str=Field(...,examples=["softwear intern"])
    leave_balance: int
    phone: str=Field(...,pattern=r"^\+[1-9]\d{1,14}$",example=("+916558542120"))
    

class EmployeeCreate(EmployeeBase):
    pass

class EmployeeUpdate(EmployeeBase):
    pass

class EmployeeResponse(EmployeeBase):
    id: int

