from pydantic import BaseModel


class DashboardStats(BaseModel):
    total_employees: int
    total_present_today: int
    total_absent_today: int
    department_counts: dict[str, int]
