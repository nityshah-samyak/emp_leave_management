from fastapi import APIRouter, HTTPException, status
from typing import List
from src.schemas.employe import EmployeeCreate, EmployeeUpdate, EmployeeResponse
from src.db.database import employees_collection
from bson import ObjectId

router = APIRouter(prefix="/employees", tags=["Employees"])


def serialize_doc(doc: dict) -> dict:
    """Convert MongoDB ObjectId (_id) to a JSON-serializable string (id)."""
    doc["id"] = str(doc.pop("_id"))
    return doc


def validate_object_id(id_str: str) -> ObjectId:
    """Validate and convert a string ID into a BSON ObjectId."""
    if not ObjectId.is_valid(id_str):
        return None
    return ObjectId(id_str)



@router.post("/", response_model=EmployeeResponse, status_code=status.HTTP_201_CREATED)
def create_employee(employee: EmployeeCreate):
    emp_dict = employee.model_dump()
    # Convert Python date object to ISO string so PyMongo can store it
    emp_dict["joining_date"] = emp_dict["joining_date"].isoformat()

    result = employees_collection.insert_one(emp_dict)
    created_emp = employees_collection.find_one({"_id": result.inserted_id})
    return serialize_doc(created_emp)


@router.get("/", response_model=List[EmployeeResponse])
def get_all_employees():
    employees = employees_collection.find()
    return [serialize_doc(emp) for emp in employees]


@router.get("/{employee_id}", response_model=EmployeeResponse)
def get_employee(employee_id: str):
    obj_id = validate_object_id(employee_id)
    if not obj_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid employee ID format")

    emp = employees_collection.find_one({"_id": obj_id})
    if not emp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")

    return serialize_doc(emp)


@router.put("/{employee_id}", response_model=EmployeeResponse)
def update_employee(employee_id: str, employee: EmployeeUpdate):
    obj_id = validate_object_id(employee_id)
    if not obj_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid employee ID format")

    update_data = employee.model_dump()
    update_data["joining_date"] = update_data["joining_date"].isoformat()

    result = employees_collection.update_one({"_id": obj_id}, {"$set": update_data})
    if result.matched_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")

    updated_emp = employees_collection.find_one({"_id": obj_id})
    return serialize_doc(updated_emp)


@router.delete("/{employee_id}", status_code=status.HTTP_200_OK)
def delete_employee(employee_id: str):
    obj_id = validate_object_id(employee_id)
    if not obj_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid employee ID format")

    result = employees_collection.delete_one({"_id": obj_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")

    return {"message": "Employee deleted successfully"}
