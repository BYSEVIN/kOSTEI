from typing import Optional, List
import pymysql
from pymysql import Connection


class VacancyService:
    def __init__(self, conn: Connection):
        self.connection = conn

    def get_vacancy_by_id(self, vacancy_id: int) -> Optional[dict]:
        cursor = self.connection.cursor(pymysql.cursors.DictCursor)
        cursor.execute("""
            SELECT v.vacancy_id, v.vacancy_title, v.vacancy_description, 
                   v.user_id, u.user_email, u.user_login as login
            FROM vacancies v
            INNER JOIN users u ON v.user_id = u.user_id
            WHERE v.vacancy_id = %s
        """, (vacancy_id,))
        result = cursor.fetchone()
        cursor.close()
        return result

    def create_application(self, vacancy_id: int, user_id: int, text: str = "") -> Optional[dict]:
        cursor = self.connection.cursor(pymysql.cursors.DictCursor)
        try:
            cursor.execute("""
                INSERT INTO applications (vacancy_id, user_id, application_text)
                VALUES (%s, %s, %s)
            """, (vacancy_id, user_id, text))
            self.connection.commit()
            new_id = cursor.lastrowid
            cursor.close()
            return self.get_application_by_id(new_id)
        except Exception:
            self.connection.rollback()
            cursor.close()
            return None

    def get_application_by_id(self, application_id: int) -> Optional[dict]:
        cursor = self.connection.cursor(pymysql.cursors.DictCursor)
        cursor.execute("""
            SELECT a.application_id, a.vacancy_id, a.user_id, a.application_text,
                   u.user_login as login, u.user_email
            FROM applications a
            INNER JOIN users u ON a.user_id = u.user_id
            WHERE a.application_id = %s
        """, (application_id,))
        result = cursor.fetchone()
        cursor.close()
        return result