from sqlalchemy import Select
from app.models.user import User, UserRole


def apply_region_filter(query: Select, user: User, table) -> Select:
    """
    Apply row-level region filter for regional_manager role.
    All other roles see all regions.
    """
    if user.role == UserRole.regional_manager and user.region:
        query = query.where(table.c.region == user.region)
    return query


def get_region_filter(user: User) -> str | None:
    """Return the region string to filter by, or None for full access."""
    if user.role == UserRole.regional_manager:
        return user.region
    return None
