from fastapi import FastAPI
from .auth import router as auth_router
from .tasks import router as tasks_router
from . import database

app = FastAPI(title="Cloud-Based Task Manager", version="1.0.0")

app.include_router(auth_router, prefix="/auth", tags=["authentication"])
app.include_router(tasks_router, prefix="/api", tags=["tasks"])


@app.on_event("startup")
def startup_event():
    try:
        database.init_firebase()
    except Exception as e:
        # If no service account is configured, the app will still start; DB calls will fail until configured.
        print("Firebase initialization skipped or failed:", e)


@app.get("/")
def read_root():
    return {"message": "Welcome to Task Manager API"}