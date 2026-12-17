import smtplib
from email.message import EmailMessage

# ⚠️ НАСТРОЙ ПОД СЕБЯ:
SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_USER = "your_email@gmail.com"       # <-- Впиши свою почту
SMTP_PASSWORD = "your_app_password"      # <-- Пароль приложения (не обычный!)


def send_application_notification(
    to_email: str, 
    vacancy_title: str, 
    applicant_id: int, 
    applicant_login: str
) -> bool:
    """Отправляет уведомление автору вакансии о новом отклике"""
    msg = EmailMessage()
    msg["Subject"] = f"Новый отклик на вакансию: {vacancy_title}"
    msg["From"] = SMTP_USER
    msg["To"] = to_email
    msg.set_content(
        f"ID Пользователя: {applicant_id}\n"
        f"Логин: {applicant_login}\n\n"
        f"Вакансия: {vacancy_title}"
    )

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.send_message(msg)
        return True
    except Exception as e:
        print(f"Ошибка отправки письма: {e}")
        return False