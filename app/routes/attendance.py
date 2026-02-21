from datetime import datetime
from fastapi import APIRouter, HTTPException, Query

from app.database import get_db
from app.models.employee import COLLECTION as EMPLOYEES_COLLECTION
from app.models.attendance import COLLECTION as ATTENDANCE_COLLECTION
from app.schemas.attendance import AttendanceCreate
from app.utils.helpers import serialize_doc

router = APIRouter(prefix="/api/attendance", tags=["attendance"])


@router.post("")
async def mark_attendance(payload: AttendanceCreate):
    db = get_db()
    emp = await db[EMPLOYEES_COLLECTION].find_one({"employee_id": payload.employee_id})
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    existing = await db[ATTENDANCE_COLLECTION].find_one(
        {"employee_id": payload.employee_id, "date": payload.date}
    )
    if existing:
        raise HTTPException(
            status_code=400,
            detail="Attendance already marked for this employee on this date",
        )
    doc = {
        "employee_id": payload.employee_id,
        "date": payload.date,
        "status": payload.status,
        "created_at": datetime.utcnow(),
    }
    result = await db[ATTENDANCE_COLLECTION].insert_one(doc)
    doc["_id"] = result.inserted_id
    return {"message": "Attendance marked successfully", "data": serialize_doc(doc)}


@router.get("/{employee_id}")
async def get_attendance(
    employee_id: str,
    date: str | None = Query(None, pattern=r"^\d{4}-\d{2}-\d{2}$"),
):
    db = get_db()
    emp = await db[EMPLOYEES_COLLECTION].find_one({"employee_id": employee_id})
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    query: dict = {"employee_id": employee_id}
    if date:
        query["date"] = date
    cursor = db[ATTENDANCE_COLLECTION].find(query).sort("date", -1)
    records = []
    async for doc in cursor:
        records.append(serialize_doc(doc))
    return {"message": "Success", "data": records}
