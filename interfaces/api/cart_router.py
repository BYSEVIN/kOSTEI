from typing import Optional
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from pymysql import Connection

from application.services.cart_service import CartService
from infrastructure.db.mysql import mysql_conn
from .permission_deps import require_permission
from domain.roles.permissions import Permissions

router = APIRouter(prefix="/cart", tags=["cart"])

class CartAdd(BaseModel):
    product_id: int
    count: int = 1

class CartUpdate(BaseModel):
    product_id: int
    count: int


@router.get("/")
async def get_my_cart(
    conn: Connection = Depends(mysql_conn),
    user: dict = Depends(require_permission(Permissions.CartRead))
):
    service = CartService(conn)
    items = service.get_cart_by_user(user["user_id"])
    return {"user_id": user["user_id"], "cart": items}


@router.post("/add")
async def add_to_cart(
    item: CartAdd,
    conn: Connection = Depends(mysql_conn),
    user: dict = Depends(require_permission(Permissions.CartCreate))
):
    service = CartService(conn)
    result = service.add_item(user["user_id"], item.product_id, item.count)
    return {"detail": "Товар добавлен", "cart": result}


@router.put("/update")
async def update_cart_count(
    item: CartUpdate,
    conn: Connection = Depends(mysql_conn),
    user: dict = Depends(require_permission(Permissions.CartUpdate))
):
    service = CartService(conn)
    success = service.update_count(user["user_id"], item.product_id, item.count)
    if not success:
        raise HTTPException(status_code=404, detail="Товар не найден в корзине")
    return {"detail": "Количество обновлено"}


@router.delete("/remove/{product_id}")
async def remove_from_cart(
    product_id: int,
    conn: Connection = Depends(mysql_conn),
    user: dict = Depends(require_permission(Permissions.CartDelete))
):
    service = CartService(conn)
    success = service.remove_item(user["user_id"], product_id)
    if not success:
        raise HTTPException(status_code=404, detail="Товар не найден в корзине")
    return {"detail": "Товар удален из корзины"}