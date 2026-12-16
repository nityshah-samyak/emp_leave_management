# Employee Leave Management System

<<<<<<< HEAD
A backend API built with **Python**, **FastAPI**, **Pydantic**, **MongoDB (PyMongo)**, and **JWT Authentication** to securely manage employee records and leave requests.
=======
A backend API built with **Python**, **FastAPI**, **Pydantic**, **MongoDB (PyMongo)**, and **JWT** to manage employee records and leave requests.
>>>>>>> bb9d44a6fd69a9dad345c1d7073cfa02f072aa1c

## Tech Stack
* **Framework:** FastAPI
* **Validation:** Pydantic
* **Server:** Uvicorn
<<<<<<< HEAD
* **Database:** MongoDB (PyMongo)
* **Authentication & Security:** JWT (`PyJWT`) & Password Hashing (`pwdlib[argon2]`)

---
=======
* **Database:** MongoDB (PyMongo) *(Upcoming)*
* **Authentication:** JWT *(Upcoming)*

>>>>>>> bb9d44a6fd69a9dad345c1d7073cfa02f072aa1c

## 📁 Project Structure

```text
<<<<<<< HEAD
Task_2/
├── .env                        # Environment variables (MONGO_URI, SECRET_KEY, ALGORITHM)
├── main.py                     # FastAPI application entry point & router registration
├── requirements.txt            # Project dependencies
├── README.md                   # Project documentation
└── src/
    ├── __init__.py
    ├── security.py             # Password hashing (pwdlib), JWT generation & token validation
    ├── db/
    │   ├── __init__.py
    │   └── database.py         # PyMongo client & MongoDB collections
    ├── schemas/
    │   ├── __init__.py
    │   ├── auth.py             # Registration, login, and token Pydantic models
    │   └── employe.py          # Employee CRUD Pydantic models
    └── routers/
        ├── __init__.py
        ├── health.py           # Public health-check endpoint (/health)
        ├── auth.py             # Authentication endpoints (/auth/register, /auth/login, /auth/me)
        └── employee.py         # Protected employee CRUD routes (/employees)
=======
employee-leave-management/
├── src/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point & router registration
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── employee.py         # Pydantic models for request/response validation
│   ├── db/
│   │   ├── __init__.py
│   │   └── database.py           # Temporary in-memory employee storage (Task 1)
│   └── routers/
│       ├── __init__.py
│       ├── health.py           # Health-check endpoint
│       └── employees.py        # Employee CRUD routes using APIRouter
├── requirements.txt            # Project dependencies
└── README.md                   # Project documentation
>>>>>>> bb9d44a6fd69a9dad345c1d7073cfa02f072aa1c
```

---

## ⚙️ Environment Setup & Installation

### 1. Create and Activate Anaconda Virtual Environment
Open your terminal (Anaconda Prompt, PowerShell, or VS Code Terminal) and create an isolated environment:

```bash
<<<<<<< HEAD
conda create -n leave_mgmt python=3.11 -y
conda activate leave_mgmt
=======
conda create -n elms-env python=3.11 -y
conda activate elms-env
>>>>>>> bb9d44a6fd69a9dad345c1d7073cfa02f072aa1c
```

> **Windows PowerShell Troubleshooting:**
> * If you see `CondaError: Run 'conda init' before 'conda activate'`, run `conda init`, then close and reopen your terminal.
> * If PowerShell blocks `profile.ps1` due to script execution policies, run:
>   ```powershell
>   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
>   ```

### 2. Install Required Dependencies
<<<<<<< HEAD
With `(leave_mgmt)` active, install FastAPI, Uvicorn, PyMongo, and authentication libraries:

```bash
pip install fastapi "uvicorn[standard]" pymongo "pwdlib[argon2]" pyjwt python-multipart python-dotenv email-validator
=======
With `(elms-env)` active, install FastAPI, Uvicorn, and Pydantic's email validator:

```bash
pip install fastapi "uvicorn[standard]" email-validator
>>>>>>> bb9d44a6fd69a9dad345c1d7073cfa02f072aa1c
```

*(Optional)* Export your installed packages to `requirements.txt`:
```bash
pip freeze > requirements.txt
```
<<<<<<< HEAD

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
=======
 **Start MongoDB:**
   * Ensure **MongoDB Community Server** is running locally on `mongodb://localhost:27017` (or update `MONGO_URI` in `src/db/database.py` with your MongoDB Atlas URI).
   * The `leave_management` database and `employees`, `leave_requests`, and `leave_balances` collections are configured automatically.
>>>>>>> bb9d44a6fd69a9dad345c1d7073cfa02f072aa1c

---

## 🚀 Running the Application

<<<<<<< HEAD
From the project root directory (`Task_2/`), launch the development server using `python -m` to ensure the active Conda interpreter is used:

```bash
python -m uvicorn main:app --reload
```

Once running, access the interactive API documentation in your browser:
* **Swagger UI:** http://127.0.0.1:8000/docs
* **ReDoc:** http://127.0.0.1:8000/redoc

---

## 📌 Implemented Endpoints

### 1. System Health Check (Public)
=======
From the project root directory, launch the development server using `python -m` to ensure the active Conda interpreter is used:

```bash
python -m uvicorn app.main:app --reload
```

Once running, access the interactive API documentation in your browser:
* **Swagger UI:** [http://127.0.0](http://127.0.0)
* **ReDoc:** [http://127.0.0](http://127.0.0)

---

## 📌 Task 1: Implemented Endpoints

### 1. System Health Check
>>>>>>> bb9d44a6fd69a9dad345c1d7073cfa02f072aa1c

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

<<<<<<< HEAD
### 2. Authentication & User Session

| Method | Endpoint | Auth Required | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/auth/register` | No | Register a new employee with a hashed password |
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
| `POST` | `/employees/` | Create a new employee record |
| `GET` | `/employees/` | Retrieve a list of all employees |
| `GET` | `/employees/{employee_id}` | Retrieve details of a specific employee by ID |
| `PUT` | `/employees/{employee_id}` | Update an existing employee's details |
| `DELETE` | `/employees/{employee_id}` | Remove an employee record by ID |
=======
### 2. Employee CRUD Operations

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/employees` | Create a new employee record |
| `GET` | `/employees` | Retrieve a list of all employees |
| `GET` | `/employees/{employee_id}` | Retrieve details of a specific employee by ID |
| `PUT` | `/employees/{employee_id}` | Update an existing employee's details |
| `DELETE` | `/employees/{employee_id}` | Remove an employee record by ID |

#### Create Employee (`POST /employees`)
**Sample Request Payload:**
```json
{
  "name": "Nitya Shah",
  "email": "nityashah@gmail.com",
  "department": "TECH",
  "designation": "Software Intern",
  "joining_date": "2026-12-07",
  "manager_id": "67541a2b9f1c2e0012345678",
  "role": "employee",
  "is_active": true
}
```

**Sample Response (`201 Created`):**
```json
{
  "id": "67554a2b8f1e4c2a9d3b1024",
  "name": "Nitya Shah",
  "email": "nityashah@gmail.com",
  "department": "TECH",
  "designation": "Software Intern",
  "joining_date": "2026-12-07",
  "manager_id": "67541a2b9f1c2e0012345678",
  "role": "employee",
  "is_active": true
}
```

#### Update Employee (`PUT /employees/{employee_id}`)
**Sample Request Payload:**
```json
{
  "name": "Nitya Shah",
  "email": "nityashah@gmail.com",
  "department": "TECH",
  "designation": "Software Engineer",
  "joining_date": "2026-12-07",
  "manager_id": "67541a2b9f1c2e0012345678",
  "role": "employee",
  "is_active": true
}
```
>>>>>>> bb9d44a6fd69a9dad345c1d7073cfa02f072aa1c
