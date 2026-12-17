from typing import Optional
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from pymysql import Connection

from application.services.vacancy_service import VacancyService
from application.services.email_service import send_application_notification
from infrastructure.db.mysql import mysql_conn
from .permission_deps import require_permission
from domain.roles.permissions import Permissions

router = APIRouter(prefix="/vacancy", tags=["vacancy"])


class ApplicationCreate(BaseModel):
    vacancy_id: int
    application_text: Optional[str] = ""


@router.post("/apply")
async def apply_to_vacancy(
    application: ApplicationCreate,
    conn: Connection = Depends(mysql_conn),
    user: dict = Depends(require_permission(Permissions.UserRead))
):
    """Откликнуться на вакансию и отправить уведомление автору"""
    service = VacancyService(conn)

    # 1. Получаем вакансию
    vacancy = service.get_vacancy_by_id(application.vacancy_id)
    if vacancy is None:
        raise HTTPException(status_code=404, detail="Vacancy not found")

    # 2. Создаём отклик
    new_application = service.create_application(
        vacancy_id=application.vacancy_id,
        user_id=user["user_id"],
        text=application.application_text
    )
    if new_application is None:
        raise HTTPException(status_code=400, detail="Failed to create application or already applied")

    # 3. Отправляем уведомление на почту автору вакансии
    author_email = vacancy["user_email"]
    if author_email:
        send_application_notification(
            to_email=author_email,
            vacancy_title=vacancy["vacancy_title"],
            applicant_id=user["user_id"],
            applicant_login=user["login"]
        )

    return {"detail": "Application submitted", "application": new_application}