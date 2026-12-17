from fastapi import APIRouter, Depends

from app.auth.dependencies import get_current_user
from app.auth.permissions import get_user_permissions
from app.models.user import User

router = APIRouter(prefix="/roles", tags=["Roles and Permissions"])


@router.get("/my-permissions")
def my_permissions(
    current_user: User = Depends(get_current_user)
):
    return {
        "user_id": current_user.id,
        "role": current_user.role,
        "college_id": current_user.college_id,
        "permissions": get_user_permissions(current_user)
    }
