"""
Dashboard API Routes

Provides aggregated data for the user dashboard:
- Current user information
- Remaining credits
- Documents processed
- Successful/failed extractions
- Credit usage
- Recent activity
- Connected accounts
- Subscription details
"""

from fastapi import APIRouter, Depends, Header
from sqlalchemy import func, select
from sqlalchemy.orm import Session as DbSession

from app.database.session import get_db
from app.models.user import User
from app.models.extraction import Extraction
from app.models.credit_transaction import CreditTransaction
from app.models.integration import ConnectedAccount
from app.services import auth_service
from app.utils.exceptions import AppException

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


def _require_user(authorization: str, db: DbSession) -> User:
    token = authorization.replace("Bearer ", "") if authorization else ""
    user = auth_service.get_user_from_token(db, token) if token else None
    if not user:
        raise AppException(
            status_code=401,
            code="UNAUTHORIZED",
            message="Not authenticated",
        )
    return user


@router.get("/summary")
def dashboard_summary(
    authorization: str = Header(default=""),
    db: DbSession = Depends(get_db),
):
    """Return aggregated dashboard data for the current user."""
    user = _require_user(authorization, db)

    total_docs = db.execute(
        select(func.count()).select_from(Extraction).where(Extraction.user_id == user.id)
    ).scalar_one()
    successful = db.execute(
        select(func.count())
        .select_from(Extraction)
        .where(Extraction.user_id == user.id, Extraction.status == "success")
    ).scalar_one()
    failed = db.execute(
        select(func.count())
        .select_from(Extraction)
        .where(Extraction.user_id == user.id, Extraction.status == "failed")
    ).scalar_one()

    credits_used = db.execute(
        select(func.coalesce(func.sum(CreditTransaction.credit_change), 0))
        .select_from(CreditTransaction)
        .where(CreditTransaction.user_id == user.id)
    ).scalar_one()

    recent_activity = list(
        db.execute(
            select(Extraction)
            .where(Extraction.user_id == user.id)
            .order_by(Extraction.uploaded_at.desc())
            .limit(10)
        ).scalars()
    )

    connected_accounts = list(
        db.execute(
            select(ConnectedAccount).where(ConnectedAccount.user_id == user.id)
        ).scalars()
    )

    return {
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "company_name": user.company_name,
            "subscription_plan": user.subscription_plan,
            "credit_balance": user.credit_balance,
        },
        "stats": {
            "documents_processed": total_docs,
            "successful_extractions": successful,
            "failed_extractions": failed,
            "credits_used": abs(credits_used),
            "remaining_credits": user.credit_balance,
        },
        "recent_activity": [
            {
                "id": e.id,
                "filename": e.filename,
                "status": e.status,
                "document_type": e.document_type,
                "uploaded_at": e.uploaded_at,
            }
            for e in recent_activity
        ],
        "connected_accounts": [
            {
                "id": a.id,
                "provider": a.provider,
                "account_email": a.account_email,
                "status": a.status,
            }
            for a in connected_accounts
        ],
    }
