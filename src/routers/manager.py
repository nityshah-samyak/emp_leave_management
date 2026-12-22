from datetime import datetime, timezone
from typing import Annotated, List

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, status
from pymongo import ReturnDocument
from pymongo.database import Database
from pymongo.errors import OperationFailure

from src.dependency import get_db, require_role
from src.routers.leaves import serialize_leave, validate_object_id
from src.schemas.leave import LeaveRejectRequest, LeaveResponse, LeaveStatus

router = APIRouter(
    prefix="/manager/leaves",
    tags=["Manager Approval"],
    dependencies=[Depends(require_role(["manager", "admin"]))],
)


def verify_team_member_and_get_leave(db: Database, leave_id: str, current_user: dict) -> dict:
    """Validate leave ID, fetch leave, and confirm the applicant reports to the current manager."""
    obj_id = validate_object_id(leave_id)
    if not obj_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid leave ID format")

    leave = db["leave_requests"].find_one({"_id": obj_id})
    if not leave:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Leave request not found")

    if current_user.get("role") != "admin" :
        if not ObjectId.is_valid(leave["employee_id"]):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to review this leave request")

        applicant = db["employees"].find_one({"_id": ObjectId(leave["employee_id"])})
        if not applicant or applicant.get("manager_id") != current_user["id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only review leave requests submitted by your direct reports.",
            )

    return leave


# 1. View all pending leave requests from the manager's direct reports
@router.get("/pending", response_model=List[LeaveResponse])
def get_pending_team_leaves(
    db: Annotated[Database, Depends(get_db)],
    current_user: Annotated[dict, Depends(require_role(["manager", "admin"]))],
):
    query: dict = {"status": LeaveStatus.PENDING.value}

    if current_user.get("role") != "admin":
        direct_reports = db["employees"].find({"manager_id": current_user["id"]})
        report_ids = [str(emp["_id"]) for emp in direct_reports]
        query["employee_id"] = {"$in": report_ids}

    leaves = db["leave_requests"].find(query).sort("created_at", 1)
    return [serialize_leave(leave) for leave in leaves]


# 2. Approve a pending leave request & atomically deduct leave balance
@router.patch("/{leave_id}/approve", response_model=LeaveResponse)
def approve_leave_request(
    leave_id: str,
    db: Annotated[Database, Depends(get_db)],
    current_user: Annotated[dict, Depends(require_role(["manager", "admin"]))],
):
    leave = verify_team_member_and_get_leave(db, leave_id, current_user)

    if leave["status"] != LeaveStatus.PENDING.value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot approve a leave request with status '{leave['status']}'.",
        )

    employee_id = leave["employee_id"]
    leave_field = leave["leave_type"]
    total_days = float(leave["total_days"])
    obj_id = leave["_id"]
    review_fields = {
        "status": LeaveStatus.APPROVED.value,
        "reviewed_by": current_user["id"],
        "reviewed_at": datetime.now(timezone.utc),
    }

    def execute_approval(session=None):
        # Step A: Atomically transition status ONLY if still 'pending' (prevents double-approval race conditions)
        updated_leave = db["leave_requests"].find_one_and_update(
            {"_id": obj_id, "status": LeaveStatus.PENDING.value},
            {"$set": review_fields},
            return_document=ReturnDocument.AFTER,
            session=session,
        )
        if not updated_leave:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Leave request was already reviewed or cancelled.",
            )

        # Step B: Atomically deduct balance ONLY if sufficient days remain (prevents negative balance)
        updated_balance = db["leave_balances"].find_one_and_update(
            {
                "employee_id": employee_id,
                leave_field: {"$gte": total_days},
            },
            {"$inc": {leave_field: -total_days}},
            return_document=ReturnDocument.AFTER,
            session=session,
        )
        if not updated_balance:
            # Roll back status if running without multi-document transaction support
            if session is None:
                db["leave_requests"].update_one(
                    {"_id": obj_id},
                    {
                        "$set": {"status": LeaveStatus.PENDING.value},
                        "$unset": {"reviewed_by": "", "reviewed_at": ""},
                    },
                )
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient {leave_field} leave balance to approve {total_days} day(s).",
            )

        return updated_leave

    # Use a multi-document ACID transaction if MongoDB is a replica set/Atlas; fallback safely on standalone local MongoDB
    try:
        with db.client.start_session() as session:
            with session.start_transaction():
                approved_doc = execute_approval(session=session)
    except OperationFailure as exc:
        # Error code 20: IllegalOperation (Transactions are not supported on standalone mongod)
        if exc.code == 20:
            approved_doc = execute_approval(session=None)
        else:
            raise

    return serialize_leave(approved_doc)


# 3. Reject a pending leave request with a mandatory rejection reason
@router.patch("/{leave_id}/reject", response_model=LeaveResponse)
def reject_leave_request(
    leave_id: str,
    payload: LeaveRejectRequest,
    db: Annotated[Database, Depends(get_db)],
    current_user: Annotated[dict, Depends(require_role(["manager", "admin"]))],
):
    leave = verify_team_member_and_get_leave(db, leave_id, current_user)

    if leave["status"] != LeaveStatus.PENDING.value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot reject a leave request with status '{leave['status']}'.",
        )

    rejection_reason = payload.rejection_reason.strip()
    if not rejection_reason:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Rejection reason cannot be empty or whitespace.",
        )

    # Atomically transition status from 'pending' -> 'rejected'
    updated_leave = db["leave_requests"].find_one_and_update(
        {"_id": leave["_id"], "status": LeaveStatus.PENDING.value},
        {
            "$set": {
                "status": LeaveStatus.REJECTED.value,
                "rejection_reason": rejection_reason,
                "reviewed_by": current_user["id"],
                "reviewed_at": datetime.now(timezone.utc),
            }
        },
        return_document=ReturnDocument.AFTER,
    )

    if not updated_leave:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Leave request was already reviewed or cancelled.",
        )

    return serialize_leave(updated_leave)
