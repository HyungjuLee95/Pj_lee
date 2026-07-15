from fastapi import APIRouter, Depends, Form

from app.core.security import create_access_token, current_user
from app.schemas.auth import ChangePasswordRequest


router = APIRouter(prefix="/api/auth", tags=["Auth"])


@router.post("/login")
def login(username: str = Form(...), password: str = Form(...)) -> dict:
    # Demo credentials are intentionally simple. Replace this block with the
    # existing user repository when the internal database is connected.
    role = "ADMIN" if username.lower() == "admin" else "USER"
    return {
        "access_token": create_access_token(username, role),
        "token_type": "bearer",
        "is_admin": role == "ADMIN",
        "first_login": password == "0000",
    }


@router.get("/me")
def me(user: dict = Depends(current_user)) -> dict:
    return {"id": 1, "name": user["username"], "role": user["role"]}


@router.post("/change-pw")
def change_password(payload: ChangePasswordRequest, user: dict = Depends(current_user)) -> dict:
    return {"detail": "변경 완료", "username": user["username"]}
