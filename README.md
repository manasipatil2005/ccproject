# Cloud-Based Task Manager

A REST API for task management built with FastAPI, backed by Firebase Authentication and Firestore.

## Features

- User Registration
- User Login with JWT Authentication
- Create, Read, Update, Delete Tasks (CRUD)
- Tasks are user-specific and protected by JWT

## How to Run in VS Code

1. Ensure Python is installed.
2. Install dependencies: `pip install -r requirements.txt`
3. Set `GOOGLE_APPLICATION_CREDENTIALS` to your service account JSON (or configure Workload Identity when deployed).
4. Run the server: `python -m uvicorn app.main:app --reload`
5. Open http://127.0.0.1:8000/docs for interactive API documentation (Swagger UI).

## API Endpoints

### Authentication
- `POST /auth/register` - Register a new Firebase Auth user (email/password). Returns a `custom_token` and `uid`.
- `POST /auth/login` - Sign in with email/password (server-side uses Firebase REST API if `FIREBASE_WEB_API_KEY` is set). Returns `idToken` and `refreshToken`.

### Tasks (Require Firebase ID Token)
- `GET /api/tasks` - Get all tasks for authenticated user (use `Authorization: Bearer <ID_TOKEN>`)
- `POST /api/tasks` - Create a new task
- `PUT /api/tasks/{task_id}` - Update a task
- `DELETE /api/tasks/{task_id}` - Delete a task

## Postman Test Examples

### 1. Register User
- Method: POST
- URL: http://127.0.0.1:8000/auth/register
- Body (JSON):
  ```json
  {
    "username": "user@example.com",
    "password": "testpass"
  }
  ```
- Response: `{ "uid": "<firebase-uid>", "custom_token": "..." }` (clients exchange `custom_token` for an ID token)

### 2. Login
- Method: POST
- URL: http://127.0.0.1:8000/auth/login
- Body (JSON):
  ```json
  {
    "username": "user@example.com",
    "password": "testpass"
  }
  ```
- Response: `{ "idToken": "...", "refreshToken": "...", "expiresIn": "..." }` — use `idToken` in `Authorization: Bearer <idToken>` for protected endpoints.

### 3. Create Task
- Method: POST
- URL: http://127.0.0.1:8000/api/tasks
- Headers: Authorization: Bearer <your-jwt-token>
- Body (JSON):
  ```json
  {
    "title": "My First Task",
    "description": "This is a sample task"
  }
  ```
- Response: Task object

### 4. Get Tasks
- Method: GET
- URL: http://127.0.0.1:8000/api/tasks
- Headers: Authorization: Bearer <your-jwt-token>
- Response: List of tasks

### 5. Update Task
- Method: PUT
- URL: http://127.0.0.1:8000/api/tasks/1
- Headers: Authorization: Bearer <your-jwt-token>
- Body (JSON):
  ```json
  {
    "completed": true
  }
  ```
- Response: Updated task

### 6. Delete Task
- Method: DELETE
- URL: http://127.0.0.1:8000/api/tasks/1
- Headers: Authorization: Bearer <your-jwt-token>
- Response: Success message

## Sample API Responses

### Register/Login Response
Register returns a `custom_token` and `uid`. Login returns an `idToken` that must be used in `Authorization` header for task endpoints.

### Task Response
```json
{
  "id": 1,
  "title": "My First Task",
  "description": "This is a sample task",
  "completed": false
}
```

## Cloud Version (Azure Functions + Cosmos DB)

### Prerequisites
- Azure CLI installed
- Azure Functions Core Tools installed
- Azure account

### Setup Azure Resources
1. Login to Azure: `az login`
2. Create resource group: `az group create --name TaskManagerRG --location eastus`
3. Create Cosmos DB: `az cosmosdb create --name taskmanagerdb --resource-group TaskManagerRG --kind GlobalDocumentDB --locations regionName="East US"`
4. Get Cosmos DB keys: `az cosmosdb keys list --name taskmanagerdb --resource-group TaskManagerRG --type keys`
   - Copy the PRIMARY KEY
5. Update `local.settings.json` and `function_app.py` with your COSMOS_ENDPOINT and COSMOS_KEY
6. Create containers in Cosmos DB:
   - Database: TaskManagerDB
   - Containers: users (partition key: /id), tasks (partition key: /user_id)

### Run Locally with Azure Functions
1. `func start` (from project root)
2. API available at http://localhost:7071

### Deploy to Azure
1. Create Function App: `az functionapp create --resource-group TaskManagerRG --consumption-plan-location eastus --runtime python --functions-version 4 --name your-function-app-name --storage-account your-storage-account`
2. Deploy: `func azure functionapp publish your-function-app-name`
3. Update CORS if needed for web access.

### API Endpoints (Cloud)
Same as local, but base URL is your Azure Function URL.

### Postman Examples
Same as local version, replace base URL with Azure URL.

## Migration Notes
- Local uses dict storage, cloud uses Cosmos DB
- JWT logic is the same
- For production, use environment variables for secrets