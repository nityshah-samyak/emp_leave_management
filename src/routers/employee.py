from datetime import date, datetime, time, timezone
from typing import List
from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, status
#from src.db.database import employees_collection
from src.schemas.employe import EmployeeCreate, EmployeeResponse, EmployeeUpdate
from src.security import  hash_password
from typing import Annotated
from src.dependency import get_current_user,get_db,require_role
from pymongo.database import Database

router = APIRouter(
    prefix="/employees",
    tags=["Employees"],
    dependencies=[Depends(get_current_user)],
)


def validate_object_id(id_str: str) -> ObjectId | None:
    """Validate and convert a string ID into a BSON ObjectId."""
    if not ObjectId.is_valid(id_str):
        return None
    return ObjectId(id_str)


def prepare_for_mongo(data: dict) -> dict:
    """Convert datetime.date objects into datetime.datetime so MongoDB stores them as BSON Date."""
    for key, value in data.items():
        if isinstance(value, date) and not isinstance(value, datetime):
            data[key] = datetime.combine(value, time.min, tzinfo=timezone.utc)
    return data


def serialize_doc(doc: dict) -> dict:
    """Convert MongoDB ObjectId (_id) to string (id), strip password hash, and normalize dates."""
    doc["id"] = str(doc.pop("_id"))
    doc.pop("hashed_password", None)

    jd = doc.get("joining_date")
    if isinstance(jd, datetime):
        doc["joining_date"] = jd.date()
    elif isinstance(jd, str) and "-" in jd:
        parts = jd.split("-")
        if len(parts) == 3:
            # Handle DD-MM-YYYY or D-M-YYYY (e.g., '12-5-2024' or '14-12-2024' -> '2024-05-12')
            if len(parts[2]) == 4:
                day, month, year = int(parts[0]), int(parts[1]), int(parts[2])
                doc["joining_date"] = f"{year:04d}-{month:02d}-{day:02d}"
            # Handle YY-MM-DD (e.g., '26-11-10' -> '2026-11-10')
            elif len(parts[0]) == 2:
                year, month, day = int(parts[0]), int(parts[1]), int(parts[2])
                doc["joining_date"] = f"20{year:02d}-{month:02d}-{day:02d}"

    return doc


@router.post("/", response_model=EmployeeResponse, status_code=status.HTTP_201_CREATED)
def create_employee(employee: EmployeeCreate,db:Annotated[Database,Depends(get_db)],current_user:Annotated[dict,Depends(require_role(["admin","manager"]))],):
    if db["employees"].find_one({"email": employee.email}):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Employee with this email already exists",
        )

    emp_dict = employee.model_dump()
    raw_password = emp_dict.pop("password", None)
    if raw_password:
        emp_dict["hashed_password"] = hash_password(raw_password)

    emp_dict = prepare_for_mongo(emp_dict)
    result = db["employees"].insert_one(emp_dict)
    created_emp = db["employees"].find_one({"_id": result.inserted_id})
    return serialize_doc(created_emp)


@router.get("/", response_model=List[EmployeeResponse])
def get_all_employees(db:Annotated[Database,Depends(get_db)],current_user:Annotated[dict,Depends(get_current_user)],):

    employees = db["employees"].find()
    return [serialize_doc(emp) for emp in employees]


@router.get("/{employee_id}", response_model=EmployeeResponse)
def get_employee(employee_id: str,db:Annotated[Database,Depends(get_db)],):
    obj_id = validate_object_id(employee_id)
    if not obj_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid employee ID format")

    emp = db["employees"].find_one({"_id": obj_id})
    if not emp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")

    return serialize_doc(emp)


@router.put("/{employee_id}", response_model=EmployeeResponse)
def update_employee(employee_id: str, employee: EmployeeUpdate,db:Annotated[dict,Depends(require_role(["admin","manager"]))],):
    obj_id = validate_object_id(employee_id)
    if not obj_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid employee ID format")

    raw_updates=employee.model_dump(exclude_unset=True,mode="json")
    if employee.joining_date is not None:
        raw_updates[""]
    update_data = prepare_for_mongo(employee.model_dump())

    result = db["employees"].update_one({"_id": obj_id}, {"$set": update_data})
    if result.matched_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")

    updated_emp = db["employees"].find_one({"_id": obj_id})
    return serialize_doc(updated_emp)


@router.delete("/{employee_id}", status_code=status.HTTP_200_OK)
def delete_employee(employee_id: str,db:Annotated[Database,Depends(get_db)],current_user:Annotated[dict,Depends(require_role(["admin"]))],):
    obj_id = validate_object_id(employee_id)
    if not obj_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid employee ID format")

    result = db["employees"].delete_one({"_id": obj_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")

    return {"message": "Employee deleted successfully"}

def initialize_leave_balance(db:Database, employee_id: str):
    db["leave_balances"].insert_one({
        "employee_id": employee_id,
        "sick": 5.0,
        "casual": 7.0,
        "earned": 12.0,
    })


