from typing import Optional
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from pymysql import Connection

from application.services.role_service import RoleService
from application.services.permission_service import PermissionService
from infrastructure.db.mysql import mysql_conn
from .permission_deps import require_permission
from domain.roles.permissions import Permissions

router = APIRouter(prefix="/role", tags=["role"])

class RoleCreate(BaseModel):
    role_name: str

class RoleUpdate(BaseModel):
    role_name: str

@router.get("/")
async def get_all_roles(
    conn: Connection = Depends(mysql_conn),
    user: dict = Depends(require_permission(Permissions.RoleRead))
):
    service = RoleService(conn)
    return {"roles": service.get_all_roles()}

@router.post("/")
async def create_role(
    role: RoleCreate, 
    conn: Connection = Depends(mysql_conn),
    user: dict = Depends(require_permission(Permissions.RoleCreate))
):
    service = RoleService(conn)
    new_role = service.create_role(role.role_name)
    return {"role": new_role}

@router.put("/{role_id}")
async def update_role(
    role_id: int, 
    role: RoleUpdate, 
    conn: Connection = Depends(mysql_conn),
    user: dict = Depends(require_permission(Permissions.RoleUpdate))
):
    service = RoleService(conn)
    updated = service.update_role(role_id, role.role_name)
    if not updated:
        raise HTTPException(status_code=404, detail="Role not found")
    return {"role": updated}

@router.delete("/{role_id}")
async def delete_role(
    role_id: int, 
    conn: Connection = Depends(mysql_conn),
    user: dict = Depends(require_permission(Permissions.RoleDelete))
):
    service = RoleService(conn)
    success = service.delete_role(role_id)
    if not success:
        raise HTTPException(status_code=404, detail="Role not found")
    return {"detail": "Role deleted successfully"}

@router.post("/assign/{user_id}/{role_id}")
async def assign_role_to_user(
    user_id: int, 
    role_id: int, 
    conn: Connection = Depends(mysql_conn),
    user: dict = Depends(require_permission(Permissions.RoleAssign))
):
    service = RoleService(conn)
    success = service.assign_role_to_user(user_id, role_id)
    if not success:
        raise HTTPException(status_code=400, detail="Failed to assign role or already exists")
    return {"detail": f"Role {role_id} successfully assigned to user {user_id}"}

@router.post("/assign-permission/{role_id}/{permission_id}")
async def assign_permission_to_role(
    role_id: int, 
    permission_id: int, 
    conn: Connection = Depends(mysql_conn),
    user: dict = Depends(require_permission(Permissions.RoleAssign))
):
    service = PermissionService(conn)
    success = service.assign_permission_to_role(role_id, permission_id)
    if not success:
        raise HTTPException(status_code=400, detail="Failed to assign permission or already exists")
    return {"detail": f"Permission {permission_id} successfully assigned to role {role_id}"}