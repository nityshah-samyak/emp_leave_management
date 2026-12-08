
from fastapi import APIRouter, HTTPException, status
from typing import List
from src.schemas.employe import EmployeeCreate, EmployeeUpdate, EmployeeResponse
from src.db.memory import employees_db

router = APIRouter(prefix="/employees", tags=["Employees"])

employees_db: List[dict]=[]
current_id = 1

@router.post("/", response_model=EmployeeResponse, status_code=status.HTTP_201_CREATED)
def create_employee(employee: EmployeeCreate):
    global current_id
    new_employee = employee.model_dump()
    new_employee["id"] = current_id
    employees_db.append(new_employee)
    current_id += 1
    return new_employee

@router.get("/", response_model=List[EmployeeResponse])
def get_all_employees():
    return employees_db

@router.get("/{employee_id}", response_model=EmployeeResponse)
def get_employee(employee_id: int):
    for emp in employees_db:
        if emp["id"] == employee_id:
            return emp
    raise HTTPException(status_code=404, detail="Employee not found")

@router.put("/{employee_id}", response_model=EmployeeResponse)
def update_employee(employee_id: int, updated_data: EmployeeUpdate):
    for index, emp in enumerate(employees_db):
        if emp["id"] == employee_id:
            updated_emp = {"id": employee_id, **updated_data.model_dump()}
            employees_db[index] = updated_emp
            return updated_emp
    raise HTTPException(status_code=404, detail="Employee not found")

@router.delete("/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(employee_id: int):
    for index, emp in enumerate(employees_db):
        if emp["id"] == employee_id:
            employees_db.pop(index)
            return
    raise HTTPException(status_code=404, detail="Employee not found")

