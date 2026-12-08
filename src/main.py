
from fastapi import FastAPI
from src.routers import health, employee

app = FastAPI(title="Employee Leave Management System")

app.include_router(health.router)
app.include_router(employee.router)
