from fastapi import APIRouter, HTTPException, status
from src.db.database import client

router = APIRouter(tags=["Health"])


@router.get("/health", status_code=status.HTTP_200_OK)
def health_check():
    try:
        client.admin.command("ping")
        return {
            "status": "ok",
            "database": "connected",
            "message": "Employee Leave Management System API is running"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database connection failed: {str(e)}"
        )
<<<<<<< HEAD



=======
>>>>>>> bb9d44a6fd69a9dad345c1d7073cfa02f072aa1c
