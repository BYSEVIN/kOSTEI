from typing import Optional, List
import pymysql
from pymysql import Connection


class ProductService:
    def __init__(self, conn: Connection):
        self.connection = conn

    def get_all_products(self, name: Optional[str] = None) -> List[dict]:
        cursor = self.connection.cursor(pymysql.cursors.DictCursor)
        
        query = """
            SELECT product_id, product_name, product_description, 
                   product_price, product_stock, product_category, created_at
            FROM products 
        """
        params = []
        
        if name:
            query += " WHERE product_name LIKE %s"
            params.append(f"%{name}%")
            
        query += " ORDER BY product_id DESC"
        
        cursor.execute(query, tuple(params))
        products = cursor.fetchall()
        cursor.close()
        return list(products)

    def get_product_by_id(self, product_id: int) -> Optional[dict]:
        cursor = self.connection.cursor(pymysql.cursors.DictCursor)
        cursor.execute("SELECT * FROM products WHERE product_id = %s", (product_id,))
        product = cursor.fetchone()
        cursor.close()
        return product

    def create_product(self, data: dict) -> dict:
        cursor = self.connection.cursor(pymysql.cursors.DictCursor)
        cursor.execute("""
            INSERT INTO products (
                product_name, product_description, product_price, 
                product_stock, product_category
            ) VALUES (%s, %s, %s, %s, %s)
        """, (
            data.get("product_name"), 
            data.get("product_description"), 
            data.get("product_price"),
            data.get("product_stock", 0), 
            data.get("product_category")
        ))
        self.connection.commit()
        new_id = cursor.lastrowid
        cursor.close()
        return self.get_product_by_id(new_id)

    def update_product(self, product_id: int, data: dict) -> Optional[dict]:
        if self.get_product_by_id(product_id) is None:
            return None

        if not data:
            return self.get_product_by_id(product_id)

        set_parts = []
        values = []
        for key, value in data.items():
            set_parts.append(f"{key} = %s")
            values.append(value)
            
        values.append(product_id)

        cursor = self.connection.cursor(pymysql.cursors.DictCursor)
        cursor.execute(f"UPDATE products SET {', '.join(set_parts)} WHERE product_id = %s", tuple(values))
        self.connection.commit()
        cursor.close()
        return self.get_product_by_id(product_id)

    def delete_product(self, product_id: int) -> bool:
        cursor = self.connection.cursor(pymysql.cursors.DictCursor)
        cursor.execute("DELETE FROM products WHERE product_id = %s", (product_id,))
        self.connection.commit()
        deleted = cursor.rowcount > 0
        cursor.close()
        return deleted