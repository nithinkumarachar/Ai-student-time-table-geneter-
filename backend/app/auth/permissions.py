from fastapi import Depends, HTTPException, status

from app.auth.dependencies import get_current_user
from app.models.user import User
from app.utils.roles import UserRole, ROLE_PERMISSIONS


def require_roles(*allowed_roles: UserRole):
    def role_checker(
        current_user: User = Depends(get_current_user)
    ):
        if current_user.role not in [role.value for role in allowed_roles]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this resource"
            )

        return current_user

    return role_checker


def get_user_permissions(user: User):
    try:
        role = UserRole(user.role)
    except ValueError:
        return []

    return ROLE_PERMISSIONS.get(role, [])
