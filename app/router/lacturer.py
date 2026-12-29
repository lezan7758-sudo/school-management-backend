from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.dependencies import require_role
from app.models import Role, Lecturer, Course, Result

router = APIRouter(prefix="/api/lecturer", tags=["lecturer"])

@router.get("/overview")
async def lecturer_overview(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_role(Role.LECTURER)),
):
    lecturer_res = await db.execute(
        select(Lecturer).where(Lecturer.user_id == current_user.id)
    )
    lecturer = lecturer_res.scalar_one_or_none()
    if not lecturer:
        raise HTTPException(status_code=404, detail="Lecturer profile not found")

    # Courses assigned to this lecturer
    courses_res = await db.execute(
        select(Course).where(Course.lecturer_id == lecturer.id)
    )
    courses = courses_res.scalars().all()

    # Pending assessments (unpublished results for this lecturer's courses)
    course_ids = [c.id for c in courses]
    pending_res = await db.execute(
        select(Result).where(
            Result.course_id.in_(course_ids),
            Result.published == False,
        )
    )
    pending = pending_res.scalars().all()

    return {
        "assigned_course_units": len(courses),
        "courses": [
            {
                "code": c.code,
                "title": c.title,
                "attendance_percent": c.attendance_percent,
            }
            for c in courses
        ],
        "pending_assessments": len(pending),
    }lecturer.id