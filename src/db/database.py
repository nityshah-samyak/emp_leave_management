<<<<<<< HEAD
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
=======
from pymongo import MongoClient


MONGO_URI = "mongodb://localhost:27017/"  # Replace with your MongoDB Atlas URI if using cloud
client = MongoClient(MONGO_URI)

# Create/connect to database
db = client["leave_management"]

# Required collections
employees_collection = db["employees"]
leave_requests_collection = db["leave_requests"]
leave_balances_collection = db["leave_balances"]

>>>>>>> bb9d44a6fd69a9dad345c1d7073cfa02f072aa1c
