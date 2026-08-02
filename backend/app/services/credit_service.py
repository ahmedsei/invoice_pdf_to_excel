"""
Credit Service

Implements the credit ledger system. Successful extraction consumes credits;
failed processing does not. Credits are tracked historically with a running
balance and a transaction record.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session as DbSession

from app.models.user import User
from app.models.credit_transaction import CreditTransaction
from app.utils.exceptions import AppException


def get_balance(db: DbSession, user_id: str) -> int:
    """Return the current credit balance for a user."""
    user = db.get(User, user_id)
    return user.credit_balance if user else 0


def consume_credits(
    db: DbSession,
    user_id: str,
    amount: int,
    reason: str,
    reference_id: str | None = None,
) -> CreditTransaction:
    """
    Consume credits for a successful operation. Raises if insufficient balance.
    Records a ledger transaction with previous/new balance.
    """
    user = db.get(User, user_id)
    if not user:
        raise AppException(status_code=404, code="USER_NOT_FOUND", message="User not found")
    if user.credit_balance < amount:
        raise AppException(
            status_code=402,
            code="INSUFFICIENT_CREDITS",
            message="Insufficient credits. Please upgrade your plan.",
        )

    previous = user.credit_balance
    user.credit_balance -= amount
    tx = CreditTransaction(
        user_id=user_id,
        credit_change=-amount,
        previous_balance=previous,
        new_balance=user.credit_balance,
        reason=reason,
        reference_id=reference_id,
    )
    db.add(tx)
    db.flush()
    return tx


def add_credits(
    db: DbSession,
    user_id: str,
    amount: int,
    reason: str,
    reference_id: str | None = None,
) -> CreditTransaction:
    """Add credits to a user's balance (e.g., plan grant, refund)."""
    user = db.get(User, user_id)
    if not user:
        raise AppException(status_code=404, code="USER_NOT_FOUND", message="User not found")

    previous = user.credit_balance
    user.credit_balance += amount
    tx = CreditTransaction(
        user_id=user_id,
        credit_change=amount,
        previous_balance=previous,
        new_balance=user.credit_balance,
        reason=reason,
        reference_id=reference_id,
    )
    db.add(tx)
    db.flush()
    return tx


def list_transactions(db: DbSession, user_id: str, limit: int = 50) -> list[CreditTransaction]:
    """Return recent credit transactions for a user."""
    return list(
        db.execute(
            select(CreditTransaction)
            .where(CreditTransaction.user_id == user_id)
            .order_by(CreditTransaction.created_at.desc())
            .limit(limit)
        ).scalars()
    )
