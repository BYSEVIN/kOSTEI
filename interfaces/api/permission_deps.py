from fastapi import Cookie, HTTPException, Depends
from pymysql import Connection

from infrastructure.db.mysql import mysql_conn
from application.services.session_service import SessionService
from application.services.permission_service import PermissionService
from domain.roles.permissions import Permissions


def require_permission(required_permission: Permissions):
    """Фабрика зависимостей для проверки конкретного пермишена"""
    def permission_checker(
        session_id: str | None = Cookie(default=None, alias="session_id"),
        conn: Connection = Depends(mysql_conn),
    ) -> dict:
        if session_id is None:
            raise HTTPException(status_code=401, detail="user is not logged in")

        # 1. Получаем пользователя
        session_service = SessionService(conn)
        user = session_service.get_user_by_session_id(session_id)
        if user is None:
            raise HTTPException(status_code=401, detail="invalid session_id")

        # 2. Получаем все пермишены пользователя (через его роли)
        permission_service = PermissionService(conn)
        user_permissions = permission_service.get_permissions_by_user_id(user["user_id"])

        # 3. Проверяем наличие нужного пермишена
        if required_permission.value not in user_permissions:
            raise HTTPException(
                status_code=403,
                detail=f"У вас нет доступа к этому ресурсу (требуется {required_permission.value})"
            )

        return user

    return permission_checker