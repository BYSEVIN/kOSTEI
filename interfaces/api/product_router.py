from typing import Optional
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from pymysql import Connection

from application.services.product_service import ProductService
from infrastructure.db.mysql import mysql_conn
from .permission_deps import require_permission
from domain.roles.permissions import Permissions

router = APIRouter(prefix="/products", tags=["products"])


class ProductCreate(BaseModel):
    product_name: str
    product_description: Optional[str] = None
    product_price: float
    product_stock: int = 0
    product_category: Optional[str] = None


class ProductUpdate(BaseModel):
    product_name: Optional[str] = None
    product_description: Optional[str] = None
    product_price: Optional[float] = None
    product_stock: Optional[int] = None
    product_category: Optional[str] = None


@router.get("/")
async def get_all_products(
    name: Optional[str] = None,
    conn: Connection = Depends(mysql_conn),
    user: dict = Depends(require_permission(Permissions.ProductRead))
):
    service = ProductService(conn)
    products = service.get_all_products(name=name)
    return {"products": products}


@router.post("/")
async def create_product(
    product: ProductCreate, 
    conn: Connection = Depends(mysql_conn),
    user: dict = Depends(require_permission(Permissions.ProductCreate))
):
    service = ProductService(conn)
    new_product = service.create_product(product.model_dump())
    return {"product": new_product}


@router.put("/{product_id}")
async def update_product(
    product_id: int, 
    product: ProductUpdate, 
    conn: Connection = Depends(mysql_conn),
    user: dict = Depends(require_permission(Permissions.ProductUpdate))
):
    service = ProductService(conn)
    updated = service.update_product(product_id, product.model_dump(exclude_unset=True))
    if not updated:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"product": updated}


@router.delete("/{product_id}")
async def delete_product(
    product_id: int, 
    conn: Connection = Depends(mysql_conn),
    user: dict = Depends(require_permission(Permissions.ProductDelete))
):
    service = ProductService(conn)
    success = service.delete_product(product_id)
    if not success:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"detail": "Product deleted successfully"}