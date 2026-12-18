from datetime import date,datetime,timezone,time,timezone
from typing import Annotated,List
from bson import ObjectId
from fastapi import APIRouter,Depends,HTTPException, status
from pymongo.database import Database
from src.dependency import get_db,get_current_user
from src.schemas.leave import LeaveCreate,LeaveResponse,LeaveStatus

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

@router.post("/", response_model=LeaveResponse, status_code=status.HTTP_201_CREATED)
def apply_leave(
    payload: LeaveCreate,
    db: Annotated[Database, Depends(get_db)],
    current_user: Annotated[dict, Depends(get_current_user)],
):
    start_dt = to_utc_datetime(payload.start_date)
    end_dt = to_utc_datetime(payload.end_date)

    overlapping_leave = db["leave_requests"].find_one(
        {
            "employee_id": current_user["id"],
            "status": {"$in": [LeaveStatus.PENDING.value, LeaveStatus.APPROVED.value]},
            "start_date": {"$lte": end_dt},
            "end_date": {"$gte": start_dt},
        }
    )
    if overlapping_leave:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You already have a pending or approved leave request overlapping these dates.",
        )

    total_days = (payload.end_date - payload.start_date).days + 1

    leave_doc = {
        "employee_id": current_user["id"],
        "leave_type": payload.leave_type.value,
        "start_date": start_dt,
        "end_date": end_dt,
        "total_days": total_days,
        "reason": payload.reason.strip(),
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

    # Only the owner, admin, or manager can view this request
    if leave["employee_id"] != current_user["id"] and current_user.get("role") not in ["admin", "manager"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view this leave request")

    return serialize_leave(leave)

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
        {"_id": obj_id},
        {"$set": {"status": LeaveStatus.CANCELLED.value}},
    )
    updated_leave = db["leave_requests"].find_one({"_id": obj_id})
    return serialize_leave(updated_leave)