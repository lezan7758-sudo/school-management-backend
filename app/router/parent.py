from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.dependencies import require_role
from app.models import Role, Parent, Student, Result, Invoice

router = APIRouter(prefix="/api/parent", tags=["parent"])

@router.get("/family-overview")
async def family_overview(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_role(Role.PARENT)),
):
    parent_res = await db.execute(
        select(Parent).where(Parent.user_id == current_user.id)
    )
    parent = parent_res.scalar_one_or_none()
    if not parent or not parent.linked_student_id:
        raise HTTPException(status_code=404, detail="No linked student")

    student_res = await db.execute(
        select(Student).where(Student.id == parent.linked_student_id)
    )
    student = student_res.scalar_one_or_none()

    # Financial & academic summary for the linked student
    invoice_res = await db.execute(
        select(Invoice).where(Invoice.student_id == student.id, Invoice.balance > 0)
    )
    total_balance = sum(inv.balance for inv in invoice_res.scalars().all())

    return {
        "linked_student": {
            "name": student.user.full_name,
            "registration_no": student.registration_no,
            "programme": student.programme,
            "year_of_study": student.year_of_study,
            "academic_average": student.academic_average,
            "attendance_percent": student.attendance_percent,
        },
        "fees_balance": total_balance,
    }