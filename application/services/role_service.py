from typing import Optional, List
import pymysql
from pymysql import Connection


class RoleService:
    def __init__(self, conn: Connection):
        self.connection = conn

    def get_all_roles(self) -> List[dict]:
        cursor = self.connection.cursor(pymysql.cursors.DictCursor)
        cursor.execute("SELECT role_id, role_name FROM roles ORDER BY role_id ASC")
        roles = cursor.fetchall()
        cursor.close()
        return list(roles)

    def create_role(self, role_name: str) -> dict:
        cursor = self.connection.cursor(pymysql.cursors.DictCursor)
        cursor.execute("INSERT INTO roles (role_name) VALUES (%s)", (role_name,))
        self.connection.commit()
        new_id = cursor.lastrowid
        cursor.close()
        return self.get_role_by_id(new_id)

    def update_role(self, role_id: int, role_name: str) -> Optional[dict]:
        if self.get_role_by_id(role_id) is None:
            return None
        cursor = self.connection.cursor(pymysql.cursors.DictCursor)
        cursor.execute("UPDATE roles SET role_name = %s WHERE role_id = %s", (role_name, role_id))
        self.connection.commit()
        cursor.close()
        return self.get_role_by_id(role_id)

    def delete_role(self, role_id: int) -> bool:
        cursor = self.connection.cursor(pymysql.cursors.DictCursor)
        cursor.execute("DELETE FROM roles WHERE role_id = %s", (role_id,))
        self.connection.commit()
        deleted = cursor.rowcount > 0
        cursor.close()
        return deleted

    def get_role_by_id(self, role_id: int) -> Optional[dict]:
        cursor = self.connection.cursor(pymysql.cursors.DictCursor)
        cursor.execute("SELECT role_id, role_name FROM roles WHERE role_id = %s", (role_id,))
        role = cursor.fetchone()
        cursor.close()
        return role

    def get_role_by_name(self, role_name: str) -> Optional[dict]:
        cursor = self.connection.cursor(pymysql.cursors.DictCursor)
        cursor.execute("SELECT role_id, role_name FROM roles WHERE role_name = %s", (role_name,))
        role = cursor.fetchone()
        cursor.close()
        return role

    def assign_role_to_user(self, user_id: int, role_id: int) -> bool:
        cursor = self.connection.cursor(pymysql.cursors.DictCursor)
        try:
            cursor.execute(
                "INSERT INTO user_roles (user_id, role_id) VALUES (%s, %s)",
                (user_id, role_id)
            )
            self.connection.commit()
            return True
        except Exception:
            self.connection.rollback()
            return False
        finally:
            cursor.close()

    def user_has_role(self, user_id: int, role_name: str) -> bool:
        """Проверка, есть ли у пользователя конкретная роль"""
        cursor = self.connection.cursor(pymysql.cursors.DictCursor)
        cursor.execute("""
            SELECT 1
            FROM user_roles ur
            INNER JOIN roles r ON ur.role_id = r.role_id
            WHERE ur.user_id = %s AND r.role_name = %s
            LIMIT 1
        """, (user_id, role_name))
        result = cursor.fetchone()
        cursor.close()
        return result is not None