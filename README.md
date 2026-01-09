# Spy Cat Agency - Backend API

Backend API for managing spy cats, missions, and targets. Built with FastAPI using SQLAlchemy and SQLite.

## 🚀 Quick Start

### Requirements

- Python 3.9+
- pip

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd the-spy-cat-agency-be
```

2. Create a virtual environment:
```bash
python -m venv venv
```

3. Activate the virtual environment:

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

### Running the Application

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The application will be available at: `http://localhost:8000`

## 📚 API Documentation

After starting the application, documentation is available at:

- **Swagger UI**: http://localhost:8000/swagger
- **ReDoc**: http://localhost:8000/redoc

## 🗄️ Database

By default, SQLite database (`spy_cat_agency.db`) is used, which is created automatically on first run.

To use PostgreSQL or another database, change `DATABASE_URL` in the `.env` file:

```env
DATABASE_URL=postgresql://user:password@localhost/dbname
```

## 📋 API Endpoints

### Spy Cats

#### Create a spy cat
```
POST /cats/
```
**Request body:**
```json
{
  "name": "Whiskers",
  "years_of_experience": 5,
  "breed": "Persian",
  "salary": 5000.0
}
```

#### List all spy cats
```
GET /cats/
```
**Query parameters:**
- `skip` (int, default: 0) - number of records to skip
- `limit` (int, default: 100) - maximum number of records

#### Get a spy cat by ID
```
GET /cats/{cat_id}
```

#### Update a spy cat's salary
```
PATCH /cats/{cat_id}
```
**Request body:**
```json
{
  "salary": 6000.0
}
```

#### Delete a spy cat
```
DELETE /cats/{cat_id}
```

### Missions

#### Create a mission with targets
```
POST /missions/
```
**Request body:**
```json
{
  "targets": [
    {
      "name": "Target 1",
      "country": "Russia"
    },
    {
      "name": "Target 2",
      "country": "USA"
    }
  ]
}
```
**Note:** A mission must contain between 1 and 3 targets.

#### List all missions
```
GET /missions/
```
**Query parameters:**
- `skip` (int, default: 0)
- `limit` (int, default: 100)

#### Get a mission by ID
```
GET /missions/{mission_id}
```

#### Assign a cat to a mission
```
POST /missions/{mission_id}/assign
```
**Request body:**
```json
{
  "cat_id": 1
}
```

#### Update a mission target
```
PATCH /missions/{mission_id}/targets/{target_id}
```
**Request body:**
```json
{
  "notes": "Collected important information",
  "is_completed": true
}
```
**Note:** Notes cannot be updated if the target or mission is already completed.

#### Delete a mission
```
DELETE /missions/{mission_id}
```
**Note:** A mission cannot be deleted if it is assigned to a cat.

## 🔍 Validation

### Cat Breed Validation

Cat breed is validated through [TheCatAPI](https://api.thecatapi.com/v1/breeds). When creating a cat, the system checks that the specified breed exists in TheCatAPI database.

### Business Rules

1. **One cat - one mission**: A cat can only have one active mission at a time.
2. **Target count**: A mission must contain between 1 and 3 targets.
3. **Frozen notes**: Notes cannot be updated if the target or mission is completed.
4. **Mission completion**: A mission is automatically marked as completed when all targets are completed.
5. **Mission deletion**: A mission cannot be deleted if it is assigned to a cat.
6. **Cat deletion**: A cat cannot be deleted if it has an active mission.

## 🏗️ Project Structure

```
the-spy-cat-agency-be/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration
│   ├── database.py          # Database setup
│   ├── models.py            # SQLAlchemy models
│   ├── schemas.py           # Pydantic schemas
│   ├── routers/             # API routers
│   │   ├── __init__.py
│   │   ├── cats.py          # Cat endpoints
│   │   └── missions.py      # Mission endpoints
│   └── services/            # Business logic
│       ├── __init__.py
│       └── breed_validator.py  # Breed validation
├── requirements.txt
└── README.md
```

## 🧪 Testing

To test the API, you can use:

1. **Swagger UI**: http://localhost:8000/swagger - interactive documentation with ability to test all endpoints
2. **ReDoc**: http://localhost:8000/redoc - alternative documentation
3. **Postman Collection**: Create a Postman collection with all endpoints and add the link to this README

### Example Requests

All endpoints are available at base URL: `http://localhost:8000`

#### Create a cat
```bash
curl -X POST "http://localhost:8000/cats/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Whiskers",
    "years_of_experience": 5,
    "breed": "Persian",
    "salary": 5000.0
  }'
```

#### Create a mission
```bash
curl -X POST "http://localhost:8000/missions/" \
  -H "Content-Type: application/json" \
  -d '{
    "targets": [
      {"name": "Target 1", "country": "Russia"},
      {"name": "Target 2", "country": "USA"}
    ]
  }'
```

## 🔧 Configuration

Create a `.env` file in the project root for configuration:

```env
DATABASE_URL=sqlite:///./spy_cat_agency.db
CAT_API_URL=https://api.thecatapi.com/v1/breeds
```

## 📝 HTTP Status Codes

- `200 OK` - Successful request
- `201 Created` - Resource successfully created
- `204 No Content` - Successful deletion (no response body)
- `400 Bad Request` - Invalid request (validation, business rules)
- `404 Not Found` - Resource not found
- `422 Unprocessable Entity` - Data validation error (Pydantic)

## 🐛 Error Handling

The API returns detailed error messages in the format:

```json
{
  "detail": "Error description"
}
```

## 📦 Dependencies

- **FastAPI** - Modern web framework for building APIs
- **SQLAlchemy** - ORM for database operations
- **Pydantic** - Data validation
- **httpx** - Async HTTP requests for breed validation
- **Uvicorn** - ASGI server

## 📄 License

This project was created as part of a test assignment.

## 👤 Author

Created for Spy Cat Agency test assignment.
