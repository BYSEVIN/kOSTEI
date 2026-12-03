from typing import Optional, List
import pymysql
from pymysql import Connection

class CartService:
    def __init__(self, conn: Connection):
        self.connection = conn

    def get_cart_by_user(self, user_id: int) -> List[dict]:
        """Получить корзину пользователя со всеми товарами"""
        cursor = self.connection.cursor(pymysql.cursors.DictCursor)
        cursor.execute("""
            SELECT c.cart_id, c.product_id, c.count, 
                   p.product_name, p.product_price, p.product_stock
            FROM cart c
            INNER JOIN products p ON c.product_id = p.product_id
            WHERE c.user_id = %s
        """, (user_id,))
        items = cursor.fetchall()
        cursor.close()
        return list(items)

    def add_item(self, user_id: int, product_id: int, count: int = 1) -> dict:
        """Добавить товар в корзину (если уже есть — увеличить количество)"""
        cursor = self.connection.cursor(pymysql.cursors.DictCursor)
        
        cursor.execute("SELECT cart_id, count FROM cart WHERE user_id = %s AND product_id = %s", (user_id, product_id))
        existing = cursor.fetchone()
        
        if existing:
            new_count = existing['count'] + count
            cursor.execute("UPDATE cart SET count = %s WHERE cart_id = %s", (new_count, existing['cart_id']))
        else:
            cursor.execute(
                "INSERT INTO cart (user_id, product_id, count) VALUES (%s, %s, %s)",
                (user_id, product_id, count)
            )
            
        self.connection.commit()
        cursor.close()
        return self.get_cart_by_user(user_id)

    def update_count(self, user_id: int, product_id: int, count: int) -> bool:
        """Изменить количество товара (если count=0, то удалить)"""
        if count <= 0:
            return self.remove_item(user_id, product_id)
            
        cursor = self.connection.cursor(pymysql.cursors.DictCursor)
        cursor.execute(
            "UPDATE cart SET count = %s WHERE user_id = %s AND product_id = %s",
            (count, user_id, product_id)
        )
        self.connection.commit()
        updated = cursor.rowcount > 0
        cursor.close()
        return updated

    def remove_item(self, user_id: int, product_id: int) -> bool:
        """Удалить товар из корзины"""
        cursor = self.connection.cursor(pymysql.cursors.DictCursor)
        cursor.execute("DELETE FROM cart WHERE user_id = %s AND product_id = %s", (user_id, product_id))
        self.connection.commit()
        deleted = cursor.rowcount > 0
        cursor.close()
        return deleted