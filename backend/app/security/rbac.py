from fastapi import Depends, HTTPException, status
from app.dependencies import get_current_user
from app.models.user import User, UserRole

# Permission matrix: role -> set of allowed permissions
ROLE_PERMISSIONS: dict[str, set[str]] = {
    UserRole.admin: {
        "kpi:read", "investigation:read", "investigation:rerun",
        "analyst_view:read", "governance:read", "governance:write",
        "telemetry:read", "telemetry:audit", "scenarios:activate",
        "feedback:read", "feedback:write",
    },
    UserRole.executive: {
        "kpi:read", "investigation:read", "feedback:read", "feedback:write",
    },
    UserRole.analyst: {
        "kpi:read", "investigation:read", "investigation:rerun",
        "analyst_view:read", "governance:read", "telemetry:read",
        "feedback:read", "feedback:write",
    },
    UserRole.regional_manager: {
        "kpi:read", "investigation:read", "feedback:read", "feedback:write",
    },
}


def require_roles(*roles: str):
    """FastAPI dependency that checks role membership."""
    async def check(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in roles and UserRole.admin not in roles:
            if current_user.role != UserRole.admin:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Role '{current_user.role}' is not permitted. Required: {roles}",
                )
        return current_user
    return check


def require_permission(permission: str):
    """Checks a specific named permission."""
    async def check(current_user: User = Depends(get_current_user)) -> User:
        allowed = ROLE_PERMISSIONS.get(current_user.role, set())
        if permission not in allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission '{permission}' denied for role '{current_user.role}'",
            )
        return current_user
    return check
