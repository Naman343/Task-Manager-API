# Task Manager API

A RESTful API for managing tasks with user authentication, built using Flask.

## Features

✅ **Complete CRUD Operations** for tasks  
✅ **JWT-based Authentication** (register, login)  
✅ **User Authorization** - only authenticated users can create/update/delete tasks  
✅ **Swagger API Documentation** - interactive docs at `/apidocs`  
✅ **Comprehensive Unit Tests** - full test coverage  
✅ **Pagination** - paginate task lists  
✅ **Filtering** - filter tasks by completion status  
✅ **User Roles** - admin and regular user roles with different permissions  

## Project Structure

```
task_management/
├── app.py              # Application factory and initialization
├── config.py           # Configuration settings
├── models.py           # Database models (User, Task)
├── routes.py           # API endpoints
├── test_api.py         # Unit tests
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

## Requirements

- Python 3.8+
- pip

## Setup Instructions

### 1. Clone the Repository

```cmd
git clone <your-repo-url>
cd task_management
```

### 2. Create a Virtual Environment

```cmd
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

```cmd
pip install -r requirements.txt
```

### 4. Run the Application

```cmd
python app.py
```

The API will be available at `http://localhost:5000`

### 5. Access API Documentation

Open your browser and navigate to:
```
http://localhost:5000/apidocs
```

## API Endpoints

### Authentication

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/auth/register` | Register a new user | No |
| POST | `/api/auth/login` | Login and get JWT token | No |

### Tasks

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/tasks` | Get all tasks (with pagination & filtering) | Yes |
| GET | `/api/tasks/{id}` | Get specific task | Yes |
| POST | `/api/tasks` | Create a new task | Yes |
| PUT | `/api/tasks/{id}` | Update a task | Yes |
| DELETE | `/api/tasks/{id}` | Delete a task | Yes |

## API Usage Examples

### 1. Register a User

**Request:**
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d "{\"username\": \"johndoe\", \"password\": \"securepass123\"}"
```

**Response (201):**
```json
{
  "message": "User created successfully",
  "user": {
    "id": 1,
    "username": "johndoe",
    "role": "user",
    "created_at": "2025-12-07T10:30:00"
  }
}
```

### 2. Login

**Request:**
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"username\": \"johndoe\", \"password\": \"securepass123\"}"
```

**Response (200):**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": 1,
    "username": "johndoe",
    "role": "user",
    "created_at": "2025-12-07T10:30:00"
  }
}
```

### 3. Create a Task

**Request:**
```bash
curl -X POST http://localhost:5000/api/tasks \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d "{\"title\": \"Complete project\", \"description\": \"Finish the API documentation\"}"
```

**Response (201):**
```json
{
  "id": 1,
  "title": "Complete project",
  "description": "Finish the API documentation",
  "completed": false,
  "created_at": "2025-12-07T10:35:00",
  "updated_at": "2025-12-07T10:35:00",
  "user_id": 1
}
```

### 4. Get All Tasks (with Pagination)

**Request:**
```bash
curl -X GET "http://localhost:5000/api/tasks?page=1&per_page=10" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response (200):**
```json
{
  "tasks": [
    {
      "id": 1,
      "title": "Complete project",
      "description": "Finish the API documentation",
      "completed": false,
      "created_at": "2025-12-07T10:35:00",
      "updated_at": "2025-12-07T10:35:00",
      "user_id": 1
    }
  ],
  "page": 1,
  "per_page": 10,
  "total": 1,
  "pages": 1
}
```

### 5. Filter Tasks by Completion Status

**Request:**
```bash
curl -X GET "http://localhost:5000/api/tasks?completed=true" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 6. Get a Specific Task

**Request:**
```bash
curl -X GET http://localhost:5000/api/tasks/1 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 7. Update a Task

**Request:**
```bash
curl -X PUT http://localhost:5000/api/tasks/1 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d "{\"title\": \"Updated title\", \"completed\": true}"
```

**Response (200):**
```json
{
  "id": 1,
  "title": "Updated title",
  "description": "Finish the API documentation",
  "completed": true,
  "created_at": "2025-12-07T10:35:00",
  "updated_at": "2025-12-07T10:40:00",
  "user_id": 1
}
```

### 8. Delete a Task

**Request:**
```bash
curl -X DELETE http://localhost:5000/api/tasks/1 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response (200):**
```json
{
  "message": "Task deleted successfully"
}
```

## Running Tests

### Run All Tests

```cmd
pytest
```

### Run Tests with Verbose Output

```cmd
pytest -v
```

### Run Tests with Coverage

```cmd
pytest --cov=. --cov-report=html
```

### Test Coverage

The test suite includes:
- ✅ User registration and login
- ✅ JWT authentication
- ✅ Task CRUD operations
- ✅ Authorization checks
- ✅ Pagination
- ✅ Filtering by completion status
- ✅ User role permissions (admin vs regular user)

## Bonus Features Implemented

### 1. Pagination
Tasks can be paginated using query parameters:
- `?page=1` - Page number (default: 1)
- `?per_page=10` - Items per page (default: 10, max: 100)

### 2. Filtering
Filter tasks by completion status:
- `?completed=true` - Show only completed tasks
- `?completed=false` - Show only incomplete tasks

### 3. User Roles
- **Regular users** can only view, create, update, and delete their own tasks
- **Admin users** can view, update, and delete all tasks from any user

To create an admin user:
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d "{\"username\": \"admin\", \"password\": \"adminpass\", \"role\": \"admin\"}"
```

## Database Schema

### User Model
- `id` (Integer, Primary Key)
- `username` (String, Unique, Indexed)
- `password_hash` (String)
- `role` (String, default: 'user')
- `created_at` (DateTime)

### Task Model
- `id` (Integer, Primary Key)
- `title` (String, Required)
- `description` (Text, Optional)
- `completed` (Boolean, Default: False, Indexed)
- `created_at` (DateTime)
- `updated_at` (DateTime)
- `user_id` (Integer, Foreign Key)

## Security Notes

⚠️ **Important for Production:**
1. Change `SECRET_KEY` and `JWT_SECRET_KEY` in `config.py`
2. Use environment variables for sensitive configuration
3. Use a production-grade database (PostgreSQL, MySQL)
4. Enable HTTPS
5. Implement rate limiting
6. Add input validation and sanitization

## Configuration

Edit `config.py` to customize:
- Database URI
- Secret keys
- JWT settings
- Swagger configuration

## Troubleshooting

### Database Issues
If you encounter database issues, delete `tasks.db` and restart the application:
```cmd
del tasks.db
python app.py
```

### Token Errors
If you get JWT errors, ensure:
1. You're including the token in the Authorization header: `Bearer YOUR_TOKEN`
2. The token hasn't expired
3. You're using the correct token from the login response

## Dependencies

- **Flask** - Web framework
- **Flask-SQLAlchemy** - ORM for database operations
- **Flask-JWT-Extended** - JWT authentication
- **Flask-Migrate** - Database migrations
- **Flasgger** - Swagger API documentation
- **Pytest** - Testing framework
- **Werkzeug** - Password hashing

## License

This project is created for evaluation purposes.

## Contact

For questions or issues, please contact the developer.
