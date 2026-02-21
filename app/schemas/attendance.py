from datetime import datetime
from pydantic import BaseModel, Field
from typing import Literal


class AttendanceCreate(BaseModel):
    employee_id: str = Field(..., min_length=1)
    date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$", description="YYYY-MM-DD")
    status: Literal["Present", "Absent"]


class AttendanceResponse(BaseModel):
    _id: str
    employee_id: str
    date: str
    status: Literal["Present", "Absent"]
    created_at: datetime
