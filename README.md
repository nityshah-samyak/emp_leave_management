# Employee Leave Management System

A backend API built with **Python**, **FastAPI**, **Pydantic**, **MongoDB (PyMongo)**, and **JWT** to manage employee records and leave requests.

## Tech Stack
* **Framework:** FastAPI
* **Validation:** Pydantic
* **Server:** Uvicorn
* **Database:** MongoDB (PyMongo) *(Upcoming)*
* **Authentication:** JWT *(Upcoming)*


## 📁 Project Structure

```text
employee-leave-management/
├── src/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point & router registration
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── employee.py         # Pydantic models for request/response validation
│   ├── db/
│   │   ├── __init__.py
│   │   └── memory.py           # Temporary in-memory employee storage (Task 1)
│   └── routers/
│       ├── __init__.py
│       ├── health.py           # Health-check endpoint
│       └── employees.py        # Employee CRUD routes using APIRouter
├── requirements.txt            # Project dependencies
└── README.md                   # Project documentation
```

---

## ⚙️ Environment Setup & Installation

### 1. Create and Activate Anaconda Virtual Environment
Open your terminal (Anaconda Prompt, PowerShell, or VS Code Terminal) and create an isolated environment:

```bash
conda create -n elms-env python=3.11 -y
conda activate elms-env
```

> **Windows PowerShell Troubleshooting:**
> * If you see `CondaError: Run 'conda init' before 'conda activate'`, run `conda init`, then close and reopen your terminal.
> * If PowerShell blocks `profile.ps1` due to script execution policies, run:
>   ```powershell
>   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
>   ```

### 2. Install Required Dependencies
With `(elms-env)` active, install FastAPI, Uvicorn, and Pydantic's email validator:

```bash
pip install fastapi "uvicorn[standard]" email-validator
```

*(Optional)* Export your installed packages to `requirements.txt`:
```bash
pip freeze > requirements.txt
```

---

## 🚀 Running the Application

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
  "name": "Nitya Jain",
  "email": "nitya.jain@example.com",
  "phone": "+916558542120",
  "department": "Engineering",
  "role": "Software Developer"
}
```

**Sample Response (`201 Created`):**
```json
{
  "id": 1,
  "name": "Nitya Jain",
  "email": "nitya.jain@example.com",
  "phone": "+916558542120",
  "department": "Engineering",
  "role": "Software Developer"
}
```

#### Update Employee (`PUT /employees/{employee_id}`)
**Sample Request Payload:**
```json
{
  "name": "Nitya Jain",
  "email": "nitya.jain@example.com",
  "phone": "+916558542120",
  "department": "Engineering",
  "role": "Senior Software Developer"
}
```

---

## 📝 Notes
* **In-Memory Storage:** Employee records in Task 1 are stored in memory and will reset whenever the Uvicorn server restarts.
* **Validation:** All string fields (such as `phone` and `email`) must be sent as plain JSON strings (e.g., `"+916558542120"`, not `["+916558542120"]`) to pass Pydantic validation without triggering a `422 Unprocessable Content` error.
