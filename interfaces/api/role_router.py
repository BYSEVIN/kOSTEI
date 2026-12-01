from typing import Optional
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from pymysql import Connection

from application.services.role_service import RoleService
from infrastructure.db.mysql import mysql_conn

router = APIRouter(prefix="/role", tags=["role"])


class RoleCreate(BaseModel):
    role_name: str


class RoleUpdate(BaseModel):
    role_name: str


@router.get("/")
async def get_all_roles(conn: Connection = Depends(mysql_conn)):
    service = RoleService(conn)
    return {"roles": service.get_all_roles()}


@router.post("/")
async def create_role(role: RoleCreate, conn: Connection = Depends(mysql_conn)):
    service = RoleService(conn)
    new_role = service.create_role(role.role_name)
    return {"role": new_role}


@router.put("/{role_id}")
async def update_role(role_id: int, role: RoleUpdate, conn: Connection = Depends(mysql_conn)):
    service = RoleService(conn)
    updated = service.update_role(role_id, role.role_name)
    if not updated:
        raise HTTPException(status_code=404, detail="Role not found")
    return {"role": updated}


@router.delete("/{role_id}")
async def delete_role(role_id: int, conn: Connection = Depends(mysql_conn)):
    service = RoleService(conn)
    success = service.delete_role(role_id)
    if not success:
        raise HTTPException(status_code=404, detail="Role not found")
    return {"detail": "Role deleted successfully"}


@router.post("/assign/{user_id}/{role_id}")
async def assign_role_to_user(user_id: int, role_id: int, conn: Connection = Depends(mysql_conn)):
    service = RoleService(conn)
    success = service.assign_role_to_user(user_id, role_id)
    if not success:
        raise HTTPException(status_code=400, detail="Failed to assign role or already exists")
    return {"detail": f"Role {role_id} successfully assigned to user {user_id}"}