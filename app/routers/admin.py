from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.dependencies import require_role
from app.models import Role, Student, Announcement

router = APIRouter(prefix="/api/admin", tags=["admin"])

@router.get("/overview")
async def admin_overview(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_role(Role.ADMIN)),
):
    active_students = await db.scalar(select(func.count(Student.id)))
    return {
        "active_students": active_students,
        "academic_period": "2026 / 2027 · Semester 1",
    }