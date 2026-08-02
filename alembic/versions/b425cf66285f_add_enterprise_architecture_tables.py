"""add enterprise architecture tables

Revision ID: b425cf66285f
Revises: c50347e783ed
Create Date: 2026-08-02 06:21:14.419090

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b425cf66285f'
down_revision: Union[str, Sequence[str], None] = 'c50347e783ed'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Add new columns to the users table.
    # The new tables (plans, roles, companies, connected_accounts,
    # credit_transactions, login_history, sessions, company_members,
    # destinations, extractions, feature_requests) already exist in the
    # database (created via Base.metadata.create_all), so we only add the
    # new user columns here.
    op.add_column('users', sa.Column('registered_at', sa.DateTime(timezone=True), nullable=True))
    op.add_column('users', sa.Column('last_login_at', sa.DateTime(timezone=True), nullable=True))
    op.add_column('users', sa.Column('last_activity_at', sa.DateTime(timezone=True), nullable=True))



def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('users', 'last_activity_at')
    op.drop_column('users', 'last_login_at')
    op.drop_column('users', 'registered_at')
    op.drop_column('users', 'email_verified')
    op.drop_column('users', 'credit_balance')
    op.drop_column('users', 'subscription_plan')

