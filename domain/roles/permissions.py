from enum import Enum

class Permissions(Enum):
    UserRead = "user:read"
    UserCreate = "user:create"
    UserUpdate = "user:update"
    UserDelete = "user:delete"

    RoleRead = "role:read"
    RoleCreate = "role:create"
    RoleUpdate = "role:update"
    RoleDelete = "role:delete"
    RoleAssign = "role:assign"

    MenuRead = "menu:read"
    MenuCreate = "menu:create"
    MenuUpdate = "menu:update"
    MenuDelete = "menu:delete"
    MenuAssign = "menu:assign"

    ProductRead = "product:read"
    ProductCreate = "product:create"
    ProductUpdate = "product:update"
    ProductDelete = "product:delete"

    CartRead = "cart:read"
    CartCreate = "cart:create"
    CartUpdate = "cart:update"
    CartDelete = "cart:delete"