from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from .auth import get_current_user
from .database import get_tasks_for_user, create_task_for_user, update_task_for_user, delete_task_for_user

# Pydantic models
class TaskCreate(BaseModel):
    title: str
    description: str

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None

class TaskResponse(BaseModel):
    id: int
    title: str
    description: str
    completed: bool

# Router
router = APIRouter()

@router.get("/tasks", response_model=List[TaskResponse])
def get_tasks(current_user: dict = Depends(get_current_user)):
    user_id = current_user["id"]
    tasks = get_tasks_for_user(user_id)
    return tasks

@router.post("/tasks", response_model=TaskResponse)
def create_task(task: TaskCreate, current_user: dict = Depends(get_current_user)):
    user_id = current_user["id"]
    new_task = create_task_for_user(user_id, task.title, task.description)
    return new_task

@router.put("/tasks/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, task_update: TaskUpdate, current_user: dict = Depends(get_current_user)):
    user_id = current_user["id"]
    updated_task = update_task_for_user(user_id, task_id, task_update.title, task_update.description, task_update.completed)
    if not updated_task:
        raise HTTPException(status_code=404, detail="Task not found")
    return updated_task

@router.delete("/tasks/{task_id}")
def delete_task(task_id: int, current_user: dict = Depends(get_current_user)):
    user_id = current_user["id"]
    success = delete_task_for_user(user_id, task_id)
    if not success:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"message": "Task deleted successfully"}