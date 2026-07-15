from fastapi import APIRouter, Depends, Form, HTTPException

from app.core.security import create_access_token, current_user
from app.schemas.auth import ChangePasswordRequest
from app.repositories.user_repository import UserRepository


router = APIRouter(prefix="/api/auth", tags=["Auth"])


@router.post("/login")
def login(username: str = Form(...), password: str = Form(...)) -> dict:
    user = UserRepository().authenticate(username, password)
    if user is None:
        raise HTTPException(status_code=401, detail="아이디 또는 비밀번호가 올바르지 않습니다")
    return {
        "access_token": create_access_token(user.username, user.role),
        "token_type": "bearer",
        "is_admin": user.role == "ADMIN",
        "first_login": user.first_login,
    }


@router.get("/me")
def me(user: dict = Depends(current_user)) -> dict:
    return {"id": 1, "name": user["username"], "role": user["role"]}


@router.post("/change-pw")
def change_password(payload: ChangePasswordRequest, user: dict = Depends(current_user)) -> dict:
    if not UserRepository().change_password(user["username"], payload.new_password):
        raise HTTPException(status_code=404, detail="사용자를 찾을 수 없습니다")
    return {"detail": "변경 완료", "username": user["username"]}
