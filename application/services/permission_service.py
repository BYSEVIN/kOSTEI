from typing import Optional, List
import pymysql
from pymysql import Connection

class PermissionService:
    def __init__(self, conn: Connection):
        self.connection = conn

    def get_permissions_by_user_id(self, user_id: int) -> List[str]:
        """Получить список имен пермишенов, доступных пользователю через его роли"""
        cursor = self.connection.cursor(pymysql.cursors.DictCursor)
        cursor.execute("""
            SELECT DISTINCT p.permission_name
            FROM permissions p
            INNER JOIN role_permissions rp ON p.permission_id = rp.permission_id
            INNER JOIN user_roles ur ON rp.role_id = ur.role_id
            WHERE ur.user_id = %s
        """, (user_id,))
        permissions = cursor.fetchall()
        cursor.close()
        return [p["permission_name"] for p in permissions]

    def assign_permission_to_role(self, role_id: int, permission_id: int) -> bool:
        """Привязать пермишен к роли (для настройки прав)"""
        cursor = self.connection.cursor(pymysql.cursors.DictCursor)
        try:
            cursor.execute(
                "INSERT INTO role_permissions (role_id, permission_id) VALUES (%s, %s)",
                (role_id, permission_id)
            )
            self.connection.commit()
            return True
        except Exception:
            self.connection.rollback()
            return False
        finally:
            cursor.close()