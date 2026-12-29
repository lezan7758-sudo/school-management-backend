from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.dependencies import require_role
from app.models import Role, Invoice, Student

router = APIRouter(prefix="/api/finance", tags=["finance"])

@router.get("/overview")
async def finance_overview(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_role(Role.FINANCE)),
):
    # Aggregate financial data — no individual student PII returned unless explicitly requested
    total_collected = await db.scalar(
        select(func.coalesce(func.sum(Invoice.amount - Invoice.balance), 0))
    )
    total_outstanding = await db.scalar(
        select(func.coalesce(func.sum(Invoice.balance), 0))
    )
    return {
        "verified_collections": total_collected,
        "outstanding_balances": total_outstanding,
        "currency": "UGX",
    }