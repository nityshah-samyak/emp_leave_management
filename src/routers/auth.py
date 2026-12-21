from datetime import date,datetime,time,timezone
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from typing import Annotated
#from src.db.database import employees_collection
from src.schemas.auth import EmployeeRegister, EmployeeResponse, Token
from src.security import (
    create_access_token,
    hash_password,
    verify_password,
)
from pymongo.database import Database
from src.dependency import get_current_user,get_db

router = APIRouter(prefix="/auth", tags=["Authentication"])

def prepare_for_mongo(data: dict) -> dict:
    """Convert datetime.date objects into datetime.datetime so MongoDB stores them as BSON Date."""
    for key, value in data.items():
        if isinstance(value, date) and not isinstance(value, datetime):
            data[key] = datetime.combine(value, time.min, tzinfo=timezone.utc)
    return data


@router.post("/register", response_model=EmployeeResponse, status_code=status.HTTP_201_CREATED)
def register_employee(payload: EmployeeRegister,db:Annotated[Database,Depends(get_db)],):
    # 1. Prevent duplicate emails in MongoDB
    if db["employees"].find_one({"email": payload.email}):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is already registered",
        )

    emp_dict = payload.model_dump()

    # 2. Hash the password and remove plain-text password before saving
    raw_password = emp_dict.pop("password")
    emp_dict["hashed_password"] = hash_password(raw_password)

  # 2. Convert date objects to UTC datetime so MongoDB stores BSON Date (ISO format)
    emp_dict = prepare_for_mongo(emp_dict)

    # 3. Insert employee & initialize leave balance
    result = db["employees"].insert_one(emp_dict)
    employee_id = str(result.inserted_id)
    initialize_leave_balance(db, employee_id)

    created_emp = db["employees"].find_one({"_id": result.inserted_id})
    created_emp["id"] = employee_id
    created_emp.pop("hashed_password", None)
    if isinstance(created_emp.get("joining_date"), datetime):
        created_emp["joining_date"] = created_emp["joining_date"].date()

    return created_emp

@router.post("/login", response_model=Token)
def login_employee(form_data:Annotated[OAuth2PasswordRequestForm,Depends()],db:Annotated[Database,Depends(get_db)],):
    user = db["employees"].find_one({"email": form_data.username})

    if not user or "hashed_password" not in user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Store str(user["_id"]) in 'sub' so get_current_user() can look up ObjectId(user_id)
    access_token = create_access_token(data={"sub": str(user["_id"]), "role": user.get("role")})
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=EmployeeResponse)
def get_me(current_user:Annotated[dict,Depends(get_current_user)]):
    """Return the profile of the currently authenticated employee."""
    if isinstance(current_user.get("joining_date"),datetime):
        current_user["joining_date"]=current_user["joining_date"].date()
    return current_user

def initialize_leave_balance(db:Database, employee_id: str)->None:
    db.leave_balances.insert_one({
        "employee_id": employee_id,
        "sick": 5.0,
        "casual": 7.0,
        "earned": 12.0,
    })
