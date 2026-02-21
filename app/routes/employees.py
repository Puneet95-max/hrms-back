from fastapi import APIRouter, HTTPException
from datetime import datetime

from app.database import get_db
from app.models.employee import COLLECTION as EMPLOYEES_COLLECTION
from app.models.attendance import COLLECTION as ATTENDANCE_COLLECTION
from app.schemas.employee import EmployeeCreate, EmployeeResponse
from app.utils.helpers import serialize_doc

router = APIRouter(prefix="/api/employees", tags=["employees"])


@router.get("")
async def list_employees():
    db = get_db()
    cursor = db[EMPLOYEES_COLLECTION].find().sort("created_at", -1)
    employees = []
    async for doc in cursor:
        employees.append(serialize_doc(doc))
    return {"message": "Success", "data": employees}


@router.get("/{employee_id}")
async def get_employee(employee_id: str):
    db = get_db()
    doc = await db[EMPLOYEES_COLLECTION].find_one({"employee_id": employee_id})
    if not doc:
        raise HTTPException(status_code=404, detail="Employee not found")
    return {"message": "Success", "data": serialize_doc(doc)}


@router.post("")
async def add_employee(payload: EmployeeCreate):
    db = get_db()
    existing = await db[EMPLOYEES_COLLECTION].find_one(
        {"$or": [{"employee_id": payload.employee_id}, {"email": payload.email}]}
    )
    if existing:
        if existing.get("employee_id") == payload.employee_id:
            raise HTTPException(status_code=400, detail="Employee ID already exists")
        raise HTTPException(status_code=400, detail="Email already exists")
    doc = {
        "employee_id": payload.employee_id,
        "full_name": payload.full_name,
        "email": payload.email,
        "department": payload.department,
        "created_at": datetime.utcnow(),
    }
    result = await db[EMPLOYEES_COLLECTION].insert_one(doc)
    doc["_id"] = result.inserted_id
    return {"message": "Employee added successfully", "data": serialize_doc(doc)}


@router.delete("/{employee_id}")
async def delete_employee(employee_id: str):
    db = get_db()
    emp = await db[EMPLOYEES_COLLECTION].find_one({"employee_id": employee_id})
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    await db[ATTENDANCE_COLLECTION].delete_many({"employee_id": employee_id})
    await db[EMPLOYEES_COLLECTION].delete_one({"employee_id": employee_id})
    return {"message": "Employee and related attendance records deleted successfully", "data": None}
