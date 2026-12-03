from fastapi import Cookie, HTTPException
from infrastructure.db.mysql import get_async_conn
from application.services.session_service import SessionService

def check_session(
    session_id: str | None = Cookie(default=None, alias="session_id"),
) -> dict:
    if session_id is None:
        raise HTTPException(status_code=401, detail="user is not logged in")

    with get_async_conn() as conn:
        user = SessionService(conn).get_user_by_session_id(session_id)
        if user is None:
            raise HTTPException(status_code=401, detail="invalid session_id")
        
        return user