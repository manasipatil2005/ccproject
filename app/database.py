from typing import Dict, List, Optional
import os
import firebase_admin
from firebase_admin import credentials, firestore

# Initialize Firebase Admin SDK using a service account JSON key.
def init_firebase(service_account_path: Optional[str] = None):
    if firebase_admin._apps:
        return
    if not service_account_path:
        service_account_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
    if not service_account_path:
        raise RuntimeError("Service account JSON path not provided. Set GOOGLE_APPLICATION_CREDENTIALS or pass the path to init_firebase().")
    cred = credentials.Certificate(service_account_path)
    firebase_admin.initialize_app(cred)


def get_db():
    if not firebase_admin._apps:
        init_firebase()
    return firestore.client()


def get_user_by_uid(uid: str) -> Optional[Dict]:
    """Return user document by Firebase UID."""
    db = get_db()
    doc_ref = db.collection("users").document(uid)
    doc = doc_ref.get()
    if doc.exists:
        data = doc.to_dict()
        data.setdefault("id", uid)
        return data
    return None


def get_tasks_for_user(user_id: str) -> List[Dict]:
    db = get_db()
    tasks_ref = db.collection("tasks").where("user_id", "==", user_id).order_by("created_at")
    docs = tasks_ref.stream()
    tasks = []
    for doc in docs:
        d = doc.to_dict()
        d.setdefault("id", doc.id)
        tasks.append(d)
    return tasks


def create_task_for_user(user_id: str, title: str, description: str) -> Dict:
    db = get_db()
    # compute a simple incrementing id per user by counting existing tasks
    tasks_ref = db.collection("tasks").where("user_id", "==", user_id)
    count = len(list(tasks_ref.stream()))
    task_id = count + 1
    task_doc = {
        "id": task_id,
        "user_id": user_id,
        "title": title,
        "description": description,
        "completed": False,
        "created_at": firestore.SERVER_TIMESTAMP,
    }
    doc_ref, _ = db.collection("tasks").add(task_doc)
    task_doc.setdefault("doc_ref", doc_ref.id)
    return task_doc


def update_task_for_user(user_id: str, task_id: int, title: str = None, description: str = None, completed: bool = None) -> Optional[Dict]:
    db = get_db()
    query = db.collection("tasks").where("user_id", "==", user_id).where("id", "==", task_id).limit(1).stream()
    docs = list(query)
    if not docs:
        return None
    doc = docs[0]
    data = doc.to_dict()
    updates = {}
    if title is not None:
        updates["title"] = title
    if description is not None:
        updates["description"] = description
    if completed is not None:
        updates["completed"] = completed
    if updates:
        db.collection("tasks").document(doc.id).update(updates)
        data.update(updates)
    return data


def delete_task_for_user(user_id: str, task_id: int) -> bool:
    db = get_db()
    query = db.collection("tasks").where("user_id", "==", user_id).where("id", "==", task_id).limit(1).stream()
    docs = list(query)
    if not docs:
        return False
    doc = docs[0]
    db.collection("tasks").document(doc.id).delete()
    return True