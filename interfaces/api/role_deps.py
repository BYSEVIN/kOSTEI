from fastapi import Cookie, HTTPException, Depends
from pymysql import Connection

from infrastructure.db.mysql import mysql_conn
from application.services.session_service import SessionService
from application.services.role_service import RoleService  # <-- Импорт
from domain.user.roles import UserRoles


def require_role(required_role: UserRoles):
    def role_checker(
        session_id: str | None = Cookie(default=None, alias="session_id"),
        conn: Connection = Depends(mysql_conn),
    ) -> dict:
        if session_id is None:
            raise HTTPException(status_code=401, detail="user is not logged in")

        session_service = SessionService(conn)
        user = session_service.get_user_by_session_id(session_id)
        if user is None:
            raise HTTPException(status_code=401, detail="invalid session_id")

        role_service = RoleService(conn)
        if not role_service.user_has_role_by_id(user["user_id"], required_role.value):
            raise HTTPException(
                status_code=403,
                detail="У вас нет доступа к этому ресурсу"
            )

        return user

    return role_checker