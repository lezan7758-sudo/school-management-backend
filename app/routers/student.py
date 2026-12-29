from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.dependencies import require_role
from app.models import Role, Student, Result, Course, Invoice
from app.schemas import StudentDashboard

router = APIRouter(prefix="/api/student", tags=["student"])

@router.get("/dashboard", response_model=StudentDashboard)
async def student_dashboard(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_role(Role.STUDENT)),
):
    # 1. Get the student record scoped to the authenticated user
    result = await db.execute(
        select(Student).where(Student.user_id == current_user.id)
    )
    student = result.scalar_one_or_none()
    if not student:
        raise HTTPException(status_code=404, detail="Student profile not found")

    # 2. Published results only
    results_res = await db.execute(
        select(Result).where(
            Result.student_id == student.id,
            Result.published == True,
        )
    )
    results = results_res.scalars().all()

    # 3. Outstanding fees
    invoice_res = await db.execute(
        select(Invoice).where(Invoice.student_id == student.id, Invoice.balance > 0)
    )
    invoices = invoice_res.scalars().all()
    total_balance = sum(inv.balance for inv in invoices)

    return {
        "programme": student.programme,
        "year_of_study": student.year_of_study,
        "fees_balance": total_balance,
        "attendance_percent": student.attendance_percent,
        "published_results": len(results),
        "results": [
            {
                "course_code": r.course.code,
                "score": r.score,
                "grade": r.grade,
            }
            for r in results
        ],
    }