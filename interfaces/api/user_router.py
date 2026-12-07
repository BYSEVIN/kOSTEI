import datetime
from typing import Optional
from fastapi import APIRouter, HTTPException, Depends, Response
from pydantic import BaseModel
from pymysql import Connection

from application.services.user_service import UserService
from infrastructure.db.mysql import mysql_conn
from .user_deps import check_session
from .role_deps import require_role
from domain.user.roles import UserRoles  # <-- Импортируем Enum

router = APIRouter(prefix="/user", tags=["user"])

class LogIn(BaseModel):
    login: str
    password: str

class UserCreate(BaseModel):
    first_name: str
    last_name: str
    login: str
    email: str
    password: str

class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    login: Optional[str] = None
    email: Optional[str] = None
    password: Optional[str] = None


@router.post("/login")
async def login(
    resp: Response,
    user: LogIn,
    conn: Connection = Depends(mysql_conn)
):
    service = UserService(conn)
    session_id = service.authorization(login=user.login, password=user.password)
    
    if session_id is None:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    resp.set_cookie(
        key="session_id",
        value=session_id,
        httponly=True,
        expires=datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=1)
    )
    return {"detail": "Successfully logged in"}


@router.get("/get_users")
async def get_users(
    limit: Optional[int] = 10, 
    page: Optional[int] = 1, 
    conn: Connection = Depends(mysql_conn), 
    session: dict = Depends(check_session)
):
    service = UserService(conn)
    users = service.get_all_users()
    return {"users": users, "page": page, "limit": limit}


@router.get("/get_user_by_id/{user_id}")
async def get_user(
    user_id: int, 
    conn: Connection = Depends(mysql_conn), 
    session: dict = Depends(check_session)
):
    service = UserService(conn)
    user = service.get_user_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return {"user": user}


@router.post("/create_user")
async def create_user(
    user: UserCreate,
    conn: Connection = Depends(mysql_conn),
    session: dict = Depends(require_role(UserRoles.Administrator))  # <-- Исправлено на Enum
):
    service = UserService(conn)
    new_user = service.create_user(
        first_name=user.first_name,
        last_name=user.last_name,
        login=user.login,
        email=user.email,
        password=user.password
    )
    return {"user": new_user}


@router.patch("/update_user/{user_id}")
async def update_user(
    user_id: int,
    user: UserUpdate,
    conn: Connection = Depends(mysql_conn),
    session: dict = Depends(require_role(UserRoles.Administrator))  # <-- Защита
):
    service = UserService(conn)
    updated = service.patch_user(user_id, user.model_dump(exclude_unset=True))
    if not updated:
        raise HTTPException(status_code=404, detail="User not found")
    return {"user": updated}


@router.delete("/delete_user/{user_id}")
async def delete_user(
    user_id: int,
    conn: Connection = Depends(mysql_conn),
    session: dict = Depends(require_role(UserRoles.Administrator))  # <-- Защита
):
    service = UserService(conn)
    success = service.delete_user(user_id)
    if not success:
        raise HTTPException(status_code=404, detail="User not found")
    return {"detail": "User deleted successfully"}