"""
Authentication Service

Implements passwordless authentication using one-time verification codes
(magic links / email codes). No passwords are stored. Sessions are persistent
and securely managed. Each user has a unique UUID; email is not the primary
identifier.
"""

import hashlib
import hmac
import secrets
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session as DbSession

from app.config import settings
from app.models.user import User
from app.models.integration import LoginHistory, Session as AuthSession
from app.utils.exceptions import AppException

# In-memory store for pending verification codes (email -> code + expiry)
# In production this should be backed by Redis or the database.
_pending_codes: dict[str, dict] = {}

CODE_TTL_SECONDS = 600  # 10 minutes
SESSION_TTL_DAYS = 30


def _hash_token(token: str) -> str:
    """Hash a session token for storage (never store raw tokens)."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def generate_verification_code(email: str) -> str:
    """Generate and store a one-time verification code for an email."""
    code = str(secrets.randbelow(1_000_000)).zfill(6)
    _pending_codes[email.lower()] = {
        "code": code,
        "expires_at": datetime.now(timezone.utc) + timedelta(seconds=CODE_TTL_SECONDS),
        "attempts": 0,
    }
    return code


def verify_code(email: str, code: str) -> bool:
    """Verify a one-time code. Returns True if valid and not expired."""
    entry = _pending_codes.get(email.lower())
    if not entry:
        return False
    if datetime.now(timezone.utc) > entry["expires_at"]:
        _pending_codes.pop(email.lower(), None)
        return False
    if entry["attempts"] >= 5:
        _pending_codes.pop(email.lower(), None)
        return False
    if not hmac.compare_digest(entry["code"], code):
        entry["attempts"] += 1
        return False
    _pending_codes.pop(email.lower(), None)
    return True


def get_or_create_user(db: DbSession, email: str, full_name: str | None = None) -> User:
    """Get an existing user by email or create a new one."""
    user = db.execute(select(User).where(User.email == email.lower())).scalar_one_or_none()
    if not user:
        user = User(
            email=email.lower(),
            full_name=full_name,
            email_verified=True,
            credit_balance=10,  # Free plan default credits
            subscription_plan="free",
        )
        db.add(user)
        db.flush()
    return user


def create_session(db: DbSession, user: User, ip: str | None = None, user_agent: str | None = None) -> str:
    """Create a persistent session and return the raw token."""
    token = secrets.token_urlsafe(48)
    session = AuthSession(
        user_id=user.id,
        token_hash=_hash_token(token),
        expires_at=datetime.now(timezone.utc) + timedelta(days=SESSION_TTL_DAYS),
        ip_address=ip,
        user_agent=user_agent,
        is_active=True,
    )
    db.add(session)
    user.last_login_at = datetime.now(timezone.utc)
    user.last_activity_at = datetime.now(timezone.utc)
    db.flush()
    return token


def get_user_from_token(db: DbSession, token: str) -> User | None:
    """Resolve a session token to a user, if valid and not expired."""
    token_hash = _hash_token(token)
    session = db.execute(
        select(AuthSession).where(AuthSession.token_hash == token_hash)
    ).scalar_one_or_none()
    if not session or not session.is_active:
        return None

    # The database stores naive datetimes (UTC). Compare against a naive UTC
    # "now" to avoid mixing offset-aware and offset-naive datetimes.
    now_utc = datetime.now(timezone.utc).replace(tzinfo=None)
    if now_utc > session.expires_at:
        session.is_active = False
        db.flush()
        return None

    session.last_activity_at = now_utc
    user = db.get(User, session.user_id)
    if user:
        user.last_activity_at = now_utc
    db.flush()
    return user



def logout_session(db: DbSession, token: str) -> None:
    """Invalidate a session (secure logout)."""
    token_hash = _hash_token(token)
    session = db.execute(
        select(AuthSession).where(AuthSession.token_hash == token_hash)
    ).scalar_one_or_none()
    if session:
        session.is_active = False
        db.flush()


def record_login_history(
    db: DbSession,
    user_id: str,
    ip: str | None = None,
    user_agent: str | None = None,
    success: bool = True,
) -> None:
    """Record a login event for security and audit purposes."""
    browser = os = device = None
    if user_agent:
        ua = user_agent.lower()
        browser = "Chrome" if "chrome" in ua else "Firefox" if "firefox" in ua else "Safari" if "safari" in ua else "Edge" if "edg" in ua else "Unknown"
        os = "Windows" if "windows" in ua else "Mac" if "mac" in ua else "Linux" if "linux" in ua else "Android" if "android" in ua else "iOS" if "iphone" in ua else "Unknown"
        device = "Mobile" if any(x in ua for x in ("mobile", "android", "iphone")) else "Desktop"
    history = LoginHistory(
        user_id=user_id,
        ip_address=ip,
        browser=browser,
        operating_system=os,
        device_type=device,
        success=success,
    )
    db.add(history)
    db.flush()
