# Task Management API

A robust, production-ready RESTful API built with **FastAPI** and **SQLAlchemy**. This project was designed to meet specific authentication, authorization, and task management requirements, featuring a dual-token system, granular role-based access control (RBAC), and security best practices.

## 📋 Requirements & Implementation Alignment

This project was built to strictly satisfy the requirements outlined in the project specifications. Below is a breakdown of how each feature was implemented.

### 1. Authentication Features

| Requirement | Implementation Detail | Source File |
| :--- | :--- | :--- |
| **User Registration** | Validates email uniqueness & password complexity (min 8 chars, A-Z, a-z, 0-9). Hashes password using `bcrypt`. Default role: "user". | `app/api/v1/endpoints/auth.py` |
| **User Login** | Authenticates credentials and returns a **JWT Access Token** (15 min) and **Refresh Token** (7 days). | `app/api/v1/endpoints/auth.py` |
| **Get Profile** | Protected endpoint returning the currently logged-in user's details. | `GET /api/v1/auth/me` |
| **Refresh System** | Endpoint to exchange a valid Refresh Token for a new Access Token. | `POST /api/v1/auth/refresh` |

### 2. Task Management Features

| Requirement | Implementation Detail | Source File |
| :--- | :--- | :--- |
| **Create Task** | Authenticated users can create tasks. `created_by` is auto-assigned to the current user. | `app/api/v1/endpoints/tasks.py` |
| **Get All Tasks** | **RBAC:** Users see only their tasks (created or assigned); Admins see all. **Filters:** Supports `?status=`, `?priority=`, and `?search=` (keyword). | `GET /api/v1/tasks/` |
| **Update Task** | **Logic:** Creators/Admins can update *all* fields. Assignees can *only* update the `status`. | `PUT /api/v1/tasks/{id}` |
| **Delete Task** | Restricted to the Task Creator or an Admin. | `DELETE /api/v1/tasks/{id}` |
| **Task Statistics** | Returns counts for Total, Completed, Pending, and a breakdown by Priority. | `GET /api/v1/tasks/stats` |

### 3. Admin Features

| Requirement | Implementation Detail | Source File |
| :--- | :--- | :--- |
| **User Management** | Endpoints to List all users, Delete users, and Update user roles (promote/demote). | `app/api/v1/endpoints/users.py` |
| **Authorization** | All endpoints under `/users` are strictly protected with a `get_current_active_admin` dependency. | `app/api/deps.py` |

### 4. Security & Middleware

| Requirement | Implementation Detail |
| :--- | :--- |
| **Rate Limiting** | Implemented using **SlowAPI**. Limit: **100 requests per 15 minutes** per IP. |
| **JWT Security** | Tokens are signed with `HS256` using a secret key loaded from environment variables. |
| **Password Hashing** | Uses `passlib` with `bcrypt` for secure password storage. |
| **Input Validation** | All inputs validated using **Pydantic** schemas (`EmailStr`, Enums, Field constraints). |
| **Secrets Management** | No secrets in code. Configuration loaded via `pydantic-settings` from `.env`. |

---

## 🚀 Setup & Installation

### Prerequisites
*   Python 3.10+
*   `pip` (Python package manager)

### Installation Steps

1.  **Clone the repository** or navigate to the project folder.

2.  **Install Dependencies:**
    ```bash
    # It is recommended to use a virtual environment
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    ```

3.  **Configure Environment:**
    Create a `.env` file in the root directory (copy `.env.example`):
    ```ini
    PROJECT_NAME="Task Management API"
    DATABASE_URL="sqlite:///./tasks.db"
    SECRET_KEY="replace_this_with_a_secure_random_string"
    ALGORITHM="HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES=15
    REFRESH_TOKEN_EXPIRE_DAYS=7
    RATE_LIMIT_PER_15_MIN=100
    ```

4.  **Run the Server:**
    ```bash
    python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
    ```
    The API will be available at `http://localhost:8000`.

---

## 🧪 Testing the Application

You can test the API using the **Swagger UI** (web interface) or **cURL** (command line).

### Option A: Swagger UI (Recommended)
1.  Open your browser to [http://localhost:8000/docs](http://localhost:8000/docs).
2.  **Register:** Use `POST /api/v1/auth/register` to create an account.
3.  **Login:** Click the green **Authorize** button (top right). Enter your email and password. This will attach the JWT token to all subsequent requests.
4.  **Test Endpoints:** Use the "Try it out" button on endpoints like `POST /tasks`, `GET /tasks`, etc.

### Option B: Command Line (cURL)

**1. Register a User**
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "name": "John Doe", "password": "StrongPassword123"}'
```

**2. Login & Get Token**
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -d "username=user@example.com&password=StrongPassword123"
```
*Copy the `access_token` from the response.*

**3. Create a Task**
```bash
curl -X POST http://localhost:8000/api/v1/tasks/ \
  -H "Authorization: Bearer <YOUR_ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"title": "Complete Assignment", "priority": "high", "status": "pending"}'
```

**4. Get Task Statistics**
```bash
curl -X GET http://localhost:8000/api/v1/tasks/stats \
  -H "Authorization: Bearer <YOUR_ACCESS_TOKEN>"
```

## 📂 Project Structure

```
/
├── app/
│   ├── api/            # Route handlers & dependencies
│   ├── core/           # Config, Security, Hashing
│   ├── db/             # Database connection & session
│   ├── models/         # SQLAlchemy DB models
│   ├── schemas/        # Pydantic data validation schemas
│   └── main.py         # App entry point
├── .env.example        # Example configuration
├── requirements.txt    # Python dependencies
└── README.md           # This documentation
```
