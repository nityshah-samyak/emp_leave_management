from datetime import date, datetime
from enum import Enum
from pydantic import BaseModel, Field, model_validator
from typing import Optional

class LeaveType(str, Enum):
    CASUAL = "casual"
    SICK = "sick"
    EARNED = "earned"


class LeaveStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"

class LeaveDuration(str,Enum):
    FULL_DAY = "full_day"
    FIRST_HALF = "first_half"
    SECOND_HALF = "second_half"


class LeaveCreate(BaseModel):
    leave_type: LeaveType
    start_date: date
    end_date: date
    reason: str = Field(..., min_length=3, max_length=500)
    duration:LeaveDuration = LeaveDuration.FULL_DAY

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("end_date cannot be earlier than start_date")
        if self.duration != LeaveDuration.FULL_DAY and self.start_date != self.end_date:
            raise ValueError("Half-day leaves (first_half or second_half) can only be applied for a single day.")
        return self

class LeaveRejectRequest(BaseModel):
    rejection_reason:str = Field(...,min_length=3,max_length=500)

class LeaveResponse(BaseModel):
    id: str
    employee_id: str
    leave_type: LeaveType
    start_date: date
    end_date: date
    duration:LeaveDuration= LeaveDuration.FULL_DAY
    total_days: float
    reason: Optional[str]
    status: LeaveStatus
    rejection_reason: Optional[str] = None
    reviewed_by: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    created_at: datetime



class LeaveBalanceResponse(BaseModel):
    employee_id:str
    sick: float
    casual:float
    earned:float
