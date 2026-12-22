from datetime import date,datetime,timezone,time,timezone
from typing import Annotated,List
from bson import ObjectId
from fastapi import APIRouter,Depends,HTTPException, status
from pymongo.database import Database
from src.dependency import get_db,get_current_user
from src.schemas.leave import LeaveCreate,LeaveResponse,LeaveStatus,LeaveDuration,LeaveBalanceResponse
from src.dependency import get_current_user,require_role
router= APIRouter(
    prefix="/leaves",
    tags=["Leaves"],
    dependencies=[Depends(get_current_user)],
) 


def to_utc_datetime(d: date) -> datetime:
    """Convert a Python date object into UTC midnight datetime for MongoDB BSON Date storage."""
    return datetime.combine(d, time.min, tzinfo=timezone.utc)

def validate_object_id(id_str: str) -> ObjectId | None:
    """Validate and convert a string ID into a BSON ObjectId."""
    if not ObjectId.is_valid(id_str):
        return None
    return ObjectId(id_str)

def serialize_leave(doc: dict) -> dict:
    """Convert MongoDB ObjectId (_id) to string (id) and normalize BSON Date fields back to date."""
    doc["id"] = str(doc.pop("_id"))
    if isinstance(doc.get("start_date"), datetime):
        doc["start_date"] = doc["start_date"].date()
    if isinstance(doc.get("end_date"), datetime):
        doc["end_date"] = doc["end_date"].date()
    return doc

def calculate_leave_days(start_date: date, end_date: date, duration: LeaveDuration) -> float:
    if duration in (LeaveDuration.FIRST_HALF, LeaveDuration.SECOND_HALF):
        return 0.5
    return float((end_date - start_date).days + 1)

def has_leave_overlap(
    db: Database,
    employee_id: str,
    start_dt: datetime,
    end_dt: datetime,
    duration: LeaveDuration,
) -> bool:
    """Check if the requested leave conflicts with existing pending or approved leaves."""
    overlapping_candidates = db["leave_requests"].find(
        {
            "employee_id": employee_id,
            "status": {"$in": [LeaveStatus.PENDING.value, LeaveStatus.APPROVED.value]},
            "start_date": {"$lte": end_dt},
            "end_date": {"$gte": start_dt},
        }
    )

    for existing in overlapping_candidates:
        existing_duration = existing.get("duration", LeaveDuration.FULL_DAY.value)

        # If either request is a full day, any date intersection is a conflict
        if duration == LeaveDuration.FULL_DAY or existing_duration == LeaveDuration.FULL_DAY.value:
            return True

        # If both are half-days on the same date, conflict only if it's the exact same half
        if duration.value == existing_duration:
            return True

    return False


@router.post("/", response_model=LeaveResponse, status_code=status.HTTP_201_CREATED)
def apply_leave(
    payload: LeaveCreate,
    db: Annotated[Database, Depends(get_db)],
    current_user: Annotated[dict, Depends(get_current_user)],
):
    employee_id = current_user["id"]
    start_dt = to_utc_datetime(payload.start_date)
    end_dt = to_utc_datetime(payload.end_date)
    total_days = calculate_leave_days(payload.start_date, payload.end_date, payload.duration)

    # Check for overlapping leave requests
    if has_leave_overlap(db, employee_id, start_dt, end_dt, payload.duration):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You already have a pending or approved leave request overlapping these dates.",
        )

    # Verify sufficient leave balance
    balance_doc = db["leave_balances"].find_one({"employee_id": employee_id})
    leave_field = payload.leave_type.value  # "sick", "casual", or "earned"
    available_days = balance_doc.get(leave_field, 0.0) if balance_doc else 0.0

    if available_days < total_days:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Insufficient {leave_field} leave balance. Available: {available_days}, Requested: {total_days}.",
        )

    leave_doc = {
        "employee_id": employee_id,
        "leave_type": leave_field,
        "start_date": start_dt,
        "end_date": end_dt,
        "duration": payload.duration.value,
        "total_days": total_days,
        "reason": payload.reason.strip() if payload.reason else None,
        "status": LeaveStatus.PENDING.value,
        "created_at": datetime.now(timezone.utc),
    }

    result = db["leave_requests"].insert_one(leave_doc)
    created_leave = db["leave_requests"].find_one({"_id": result.inserted_id})
    return serialize_leave(created_leave)
# 2. View all leave requests for the currently logged-in employee
@router.get("/my-requests", response_model=List[LeaveResponse])
def get_my_leave_requests(
    db: Annotated[Database, Depends(get_db)],
    current_user: Annotated[dict, Depends(get_current_user)],
):
    leaves = db["leave_requests"].find({"employee_id": current_user["id"]}).sort("created_at", -1)
    return [serialize_leave(leave) for leave in leaves]

# 3. View current user's available leave balances
@router.get("/balances", response_model=LeaveBalanceResponse)
def get_my_leave_balances(
    db: Annotated[Database, Depends(get_db)],
    current_user: Annotated[dict, Depends(get_current_user)],
):
    employee_id = current_user["id"]
    balance = db["leave_balances"].find_one({"employee_id": employee_id})

    if not balance:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Leave balance record not found for this user.",
        )

    return {
        "employee_id": employee_id,
        "sick": balance.get("sick", 0.0),
        "casual": balance.get("casual", 0.0),
        "earned": balance.get("earned", 0.0),
    }


@router.get("/team-requests", response_model=List[LeaveResponse])
def get_team_leave_requests(
    db: Annotated[Database, Depends(get_db)],
    current_user: Annotated[dict, Depends(require_role(["manager", "admin"]))],
):
    if current_user.get("role") == "admin":
        leaves = db["leave_requests"].find().sort("created_at", -1)
        return [serialize_leave(leave) for leave in leaves]

    direct_reports = db["employees"].find({"manager_id": current_user["id"]})
    report_ids = [str(emp["_id"]) for emp in direct_reports]

    leaves = db["leave_requests"].find({"employee_id": {"$in": report_ids}}).sort("created_at", -1)
    return [serialize_leave(leave) for leave in leaves]

@router.get("/", response_model=List[LeaveResponse])
def get_all_leave_requests(
    db: Annotated[Database, Depends(get_db)],
    current_user: Annotated[dict, Depends(require_role(["admin"]))],
):
    leaves = db["leave_requests"].find().sort("created_at", -1)
    return [serialize_leave(leave) for leave in leaves]


# 3. View a specific leave request by ID
@router.get("/{leave_id}", response_model=LeaveResponse)
def get_leave_by_id(
    leave_id: str,
    db: Annotated[Database, Depends(get_db)],
    current_user: Annotated[dict, Depends(get_current_user)],
):
    obj_id = validate_object_id(leave_id)
    if not obj_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid leave ID format")

    leave = db["leave_requests"].find_one({"_id": obj_id})
    if not leave:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Leave request not found")

    user_id=current_user["id"]
    role=current_user.get("role")

    if role == "admin" or leave["employee_id"] == user_id:
        return serialize_leave(leave)

    if role == "manager" and ObjectId.is_valid(leave["employee_id"]):
        applicant = db["employees"].find_one({"_id":ObjectId(leave["employee_id"])})
        if applicant and applicant.get("manager_id")==user_id:
            return serialize_leave(leave)

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Not authorized to view this leave request"
        )
            
    # Only the owner, admin, or manager can view this request
  #  if leave["employee_id"] != current_user["id"] and current_user.get("role") not in ["admin", "manager"]:
  #      raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view this leave request")

  #  return serialize_leave(leave)
 
# 4. Cancel a pending leave request
@router.patch("/{leave_id}/cancel", response_model=LeaveResponse)
def cancel_leave_request(
    leave_id: str,
    db: Annotated[Database, Depends(get_db)],
    current_user: Annotated[dict, Depends(get_current_user)],
):
    obj_id = validate_object_id(leave_id)
    if not obj_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid leave ID format")

    leave = db["leave_requests"].find_one({"_id": obj_id})
    if not leave:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Leave request not found")

    if leave["employee_id"] != current_user["id"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only cancel your own leave requests")

    if leave["status"] != LeaveStatus.PENDING.value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot cancel a leave request with status '{leave['status']}'",
        )

    db["leave_requests"].update_one(
        {"_id": obj_id, "status":LeaveStatus.PENDING.value },
        {"$set": {"status": LeaveStatus.CANCELLED.value}},
    )


    updated_leave = db["leave_requests"].find_one({"_id": obj_id})
    return serialize_leave(updated_leave)





