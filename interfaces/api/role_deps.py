from fastapi import Cookie, HTTPException, Depends
from pymysql import Connection

from infrastructure.db.mysql import mysql_conn
from application.services.session_service import SessionService
from application.services.role_service import RoleService


def require_role(required_role: str):
    """
    Фабрика зависимостей для проверки конкретной роли.
    Использование: Depends(require_role("admin"))
    """
    def role_checker(
        session_id: str | None = Cookie(default=None, alias="session_id"),
        conn: Connection = Depends(mysql_conn),
    ) -> str:
        # 1. Проверяем наличие сессии
        if session_id is None:
            raise HTTPException(status_code=401, detail="user is not logged in")

        # 2. Получаем пользователя по session_id
        session_service = SessionService(conn)
        user = session_service.get_user_by_session_id(session_id)
        if user is None:
            raise HTTPException(status_code=401, detail="invalid session_id")

        # 3. Проверяем наличие роли
        role_service = RoleService(conn)
        if not role_service.user_has_role(user["user_id"], required_role):
            raise HTTPException(
                status_code=403,
                detail="У вас нет доступа к этому ресурсу"
            )

        return session_id

    return role_checker