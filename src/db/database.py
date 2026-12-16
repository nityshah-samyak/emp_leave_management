import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "leave_management")

client = MongoClient(MONGO_URI)
db = client[DATABASE_NAME]

employees_collection = db["employees"]
leave_requests_collection = db["leave_requests"]
leave_balances_collection = db["leave_balances"]
