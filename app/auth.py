from typing import Optional
import os
import requests
from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from firebase_admin import auth as fb_auth
from . import database

security = HTTPBearer()


# Pydantic models
class UserCreate(BaseModel):
    username: str  # expected to be email
    password: str


class RegisterResponse(BaseModel):
    uid: str
    custom_token: str


class LoginResponse(BaseModel):
    idToken: str
    refreshToken: str
    expiresIn: str


router = APIRouter()


@router.post("/register", response_model=RegisterResponse)
def register(user: UserCreate):
    try:
        user_record = fb_auth.create_user(email=user.username, password=user.password)
        # create a corresponding Firestore user document
        db = database.get_db()
        db.collection("users").document(user_record.uid).set({"id": user_record.uid, "email": user_record.email})
        # create a custom token that the client can exchange
        custom_token = fb_auth.create_custom_token(user_record.uid).decode("utf-8")
        return {"uid": user_record.uid, "custom_token": custom_token}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/login", response_model=LoginResponse)
def login(user: UserCreate):
    api_key = os.environ.get("FIREBASE_WEB_API_KEY")
    if not api_key:
        raise HTTPException(status_code=501, detail="Server-side login requires FIREBASE_WEB_API_KEY env var; otherwise use client SDK to sign in.")
    url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={api_key}"
    payload = {"email": user.username, "password": user.password, "returnSecureToken": True}
    r = requests.post(url, json=payload)
    if r.status_code != 200:
        raise HTTPException(status_code=401, detail=r.json())
    return r.json()


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        decoded = fb_auth.verify_id_token(token)
        uid = decoded.get("uid") or decoded.get("sub")
        email = decoded.get("email")
        db = database.get_db()
        doc = db.collection("users").document(uid).get()
        if doc.exists:
            data = doc.to_dict()
            data.setdefault("id", uid)
            return data
        return {"id": uid, "email": email}
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")