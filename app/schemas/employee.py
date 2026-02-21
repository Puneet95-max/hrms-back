from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class EmployeeCreate(BaseModel):
    employee_id: str = Field(
        ...,
        min_length=2,
        max_length=20,
        description="Unique employee ID (letters, numbers, - or _)",
    )
    full_name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Full name",
    )
    email: EmailStr
    department: str = Field(..., min_length=1, description="Department")


class EmployeeResponse(BaseModel):
    _id: str
    employee_id: str
    full_name: str
    email: str
    department: str
    created_at: datetime
