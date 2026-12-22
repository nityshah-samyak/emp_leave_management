# Employee Leave Management System

A backend API built with **Python**, **FastAPI**, **Pydantic**, **MongoDB (PyMongo)**, and **JWT Authentication** to securely manage employee records, role-based permissions, and leave requests.

## Tech Stack
* **Framework:** FastAPI
* **Validation:** Pydantic
* **Server:** Uvicorn
* **Database:** MongoDB (PyMongo)
* **Authentication & Security:** JWT (`PyJWT`) & Password Hashing (`pwdlib[argon2]`)

---

## 📁 Project Structure

```text
Task_2/
├── .env                        # Environment variables (MONGO_URI, SECRET_KEY, ALGORITHM)
├── main.py                     # FastAPI application entry point & router registration
├── requirements.txt            # Project dependencies
├── README.md                   # Project documentation
└── src/
    ├── __init__.py
    ├── dependency.py           # Reusable FastAPI dependencies (get_db, get_current_user, require_role)
    ├── security.py             # Password hashing (pwdlib) & JWT token generation helpers
    ├── db/
    │   ├── __init__.py
    │   └── database.py         # PyMongo client & MongoDB collections
    ├── schemas/
    │   ├── __init__.py
    │   ├── auth.py             # Registration, login, and token Pydantic models
    │   ├── employe.py          # Employee CRUD Pydantic models
    │   └── leave.py            # Leave request & validation Pydantic models
    └── routers/
        ├── __init__.py
        ├── health.py           # Public health-check endpoint (/health)
        ├── auth.py             # Authentication endpoints (/auth/register, /auth/login, /auth/me)
        ├── employee.py         # Protected employee CRUD routes (/employees)
        └── leaves.py            # Leave application & cancellation routes (/leaves)


### ⚙️ Environment Setup & Installation

### 1. Create and Activate Anaconda Virtual Environment
Open your terminal (Anaconda Prompt, PowerShell, or VS Code Terminal) and create an isolated environment:

```bash

conda create -n leave_mgmt python=3.11 -y
conda activate leave_mgmt

```

> **Windows PowerShell Troubleshooting:**
> * If you see `CondaError: Run 'conda init' before 'conda activate'`, run `conda init`, then close and reopen your terminal.
> * If PowerShell blocks `profile.ps1` due to script execution policies, run:
>   ```powershell
>   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
>   ```

### 2. Install Required Dependencies

With `(leave_mgmt)` active, install FastAPI, Uvicorn, PyMongo, and authentication libraries:

```bash
pip install fastapi "uvicorn[standard]" pymongo "pwdlib[argon2]" pyjwt python-multipart python-dotenv email-validator

With `(elms-env)` active, install FastAPI, Uvicorn, and Pydantic's email validator:

```bash
pip install fastapi "uvicorn[standard]" email-validator

```

*(Optional)* Export your installed packages to `requirements.txt`:
```bash
pip freeze > requirements.txt
```

### 3. Configure Environment Variables & MongoDB
1. Create a `.env` file in the root `Task_2/` directory:
   ```env
   MONGO_URI=mongodb://localhost:27017
   DATABASE_NAME=leave_management
   SECRET_KEY=your-super-secret-jwt-key
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=60
   ```
2. **Start MongoDB:**
   * Ensure **MongoDB Community Server** is running locally on `mongodb://localhost:27017` (or update `MONGO_URI` in `.env` with your MongoDB Atlas URI).
   * The `leave_management` database and `employees`, `leave_requests`, and `leave_balances` collections are created automatically when data is inserted.

---

## 🚀 Running the Application

From the project root directory (`Task_2/`), launch the development server using `python -m` to ensure the active Conda interpreter is used:

```bash
python -m uvicorn main:app --reload
```

Once running, access the interactive API documentation in your browser:
* **Swagger UI:** http://127.0.0.1:8000/docs
* **ReDoc:** http://127.0.0.1:8000/redoc


## 📌 Task 1: Implemented Endpoints

### 1. System Health Check


| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Verifies that the FastAPI service is active and responsive. |

**Sample Response (`200 OK`):**
```json
{
  "status": "ok",
  "message": "Employee Leave Management System API is running"
}
```

---
### 2. Authentication & User Session

| Method | Endpoint | Auth Required | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/auth/register` | No | Register a new employee with a hashed password (Sick: 5, Casual: 7, Earned: 12) |
| `POST` | `/auth/login` | No | Authenticate with email & password to receive a JWT access token |
| `GET` | `/auth/me` | **Yes (Bearer)** | Retrieve the profile of the currently logged-in employee |

#### Login (`POST /auth/login`)
* Submit `username` (your registered **email**) and `password` via `OAuth2PasswordRequestForm` (or click **Authorize** in Swagger UI).

**Sample Response (`200 OK`):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

---

### 3. Employee CRUD Operations (Protected — Requires JWT Token)
All `/employees` endpoints require a valid `Authorization: Bearer <access_token>` header.

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/employees/` | Create a new employee record and intialize default leave balances |
| `GET` | `/employees/` | Retrieve a list of all employees |
| `GET` | `/employees/{employee_id}` | Retrieve details of a specific employee by ID |
| `PUT` | `/employees/{employee_id}` | Update an existing employee's details,role,or manager_id |
| `DELETE` | `/employees/{employee_id}` | Remove an employee record by associated leave balances |


### 4. Leave Application Workflow (Task 6 — Requires JWT Token)

Supports casual, sick, and earned leave types with automatic day calculation, date range validation, and overlap prevention against active (pending or approved) requests.

Method	Endpoint	Description
`POST`|/`leaves`/	|Submit a new leave request (full_day, first_half, or second_half), validate overlaps, and deduct leave balance
`GET`|/` leaves/my-requests `	|Retrieve all leave requests submitted by the logged-in employee

`GET`|`/leaves/balances`|Retrieve the logged-in employee's available leave balances (sick, casual, earned)
	
`GET`|`	/leaves/team-requests`|View all leave requests submitted by the manager's direct reports
	
`GET`|`/leaves/`|Retrieve all leave requests across the entire organization

`GET`|`/leaves/{leave_id}`|	View details of a specific leave request (owner, manager, or admin)
`PATCH`|`/leaves/{leave_id}/cancel`|	Cancel a pending leave request and restore the deducted days to leave_balances
	
### 5. Manager Approval Workflow (Task 8 — Manager & Admin Only)

`GET`|`/manager/leaves/	pending`|	View all pending leave requests submitted by the manager's direct reports

`PATCH`|`	/manager/leaves/{leave_id}/approve`|	Atomically approve a pending leave request and deduct days from leave_balances

`PATCH`|`	/manager/leaves/{leave_id}/reject`|Reject a pending leave request with a mandatory rejection_reason



