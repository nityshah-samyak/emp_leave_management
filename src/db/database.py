from pymongo import MongoClient


MONGO_URI = "mongodb://localhost:27017/"  # Replace with your MongoDB Atlas URI if using cloud
client = MongoClient(MONGO_URI)

# Create/connect to database
db = client["leave_management"]

# Required collections
employees_collection = db["employees"]
leave_requests_collection = db["leave_requests"]
leave_balances_collection = db["leave_balances"]

