from datetime import datetime
from fastapi import APIRouter

from app.database import get_db
from app.models.employee import COLLECTION as EMPLOYEES_COLLECTION
from app.models.attendance import COLLECTION as ATTENDANCE_COLLECTION

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("")
async def get_dashboard():
    db = get_db()
    today = datetime.utcnow().strftime("%Y-%m-%d")
    total_employees = await db[EMPLOYEES_COLLECTION].count_documents({})
    present_today = await db[ATTENDANCE_COLLECTION].count_documents(
        {"date": today, "status": "Present"}
    )
    absent_today = await db[ATTENDANCE_COLLECTION].count_documents(
        {"date": today, "status": "Absent"}
    )
    pipeline = [
        {"$group": {"_id": "$department", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
    ]
    dept_counts: dict[str, int] = {}
    async for doc in db[EMPLOYEES_COLLECTION].aggregate(pipeline):
        dept_counts[doc["_id"]] = doc["count"]
    return {
        "message": "Success",
        "data": {
            "total_employees": total_employees,
            "total_present_today": present_today,
            "total_absent_today": absent_today,
            "department_counts": dept_counts,
        },
    }
