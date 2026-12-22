from contextlib import asynccontextmanager
from fastapi import FastAPI

from src.db.database import client
from src.routers import auth, employee, health, leaves ,manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: verify MongoDB connection
    client.admin.command("ping")
    print("MongoDB connected.")
    yield
    # Shutdown: close MongoDB client cleanly
    client.close()
    print("MongoDB connection closed.")


app = FastAPI(
    title="Employee Leave Management System",
    description="APIs for managing employees and their leave.",
    version="0.1.0",
    lifespan=lifespan,
)

# Register all routers once
app.include_router(health.router)
app.include_router(auth.router)
app.include_router(employee.router)  
app.include_router(leaves.router)  
app.include_router(manager.router)

@app.get("/")
def root():
    return {"message": "Welcome to the Employee Leave Management System API. Visit /docs"}
