"""
Authentication API Routes

Passwordless authentication using one-time verification codes.
Endpoints:
- POST /auth/login          - request a verification code
- POST /auth/verify         - verify code and create session
- POST /auth/logout         - invalidate session
- GET  /auth/me             - current user
"""

from fastapi import APIRouter, Depends, Header, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session as DbSession


from app.database.session import get_db
from app.services import auth_service
from app.utils.exceptions import AppException

router = APIRouter(prefix="/auth", tags=["auth"])


class LoginRequest(BaseModel):
    email: str


class VerifyRequest(BaseModel):
    email: str
    code: str



class AuthResponse(BaseModel):
    token: str
    user_id: str
    email: str


@router.post("/login")
def login(req: LoginRequest, request: Request, db: DbSession = Depends(get_db)):
    """Request a one-time verification code sent to the user's email."""
    code = auth_service.generate_verification_code(req.email)
    # In production, send the code via email (SMTP/transactional provider).
    # For development, return it in the response so it can be tested.
    return {
        "success": True,
        "message": "Verification code sent",
        "dev_code": code,  # Remove in production; email the code instead.
    }


@router.post("/verify")
def verify(req: VerifyRequest, request: Request, db: DbSession = Depends(get_db)):
    """Verify the code and create a persistent session."""
    if not auth_service.verify_code(req.email, req.code):
        raise AppException(
            status_code=400,
            code="INVALID_CODE",
            message="Invalid or expired verification code",
        )

    user = auth_service.get_or_create_user(db, req.email)
    ip = request.client.host if request.client else None
    ua = request.headers.get("user-agent")
    token = auth_service.create_session(db, user, ip=ip, user_agent=ua)
    auth_service.record_login_history(db, user.id, ip=ip, user_agent=ua, success=True)
    db.commit()
    return AuthResponse(token=token, user_id=user.id, email=user.email)


@router.post("/logout")
def logout(
    authorization: str = Header(default=""),
    db: DbSession = Depends(get_db),
):
    """Invalidate the current session (secure logout)."""
    token = authorization.replace("Bearer ", "") if authorization else ""
    if token:
        auth_service.logout_session(db, token)
        db.commit()
    return {"success": True}


@router.get("/me")
def me(
    authorization: str = Header(default=""),
    db: DbSession = Depends(get_db),
):
    """Return the current authenticated user."""
    token = authorization.replace("Bearer ", "") if authorization else ""
    user = auth_service.get_user_from_token(db, token) if token else None
    if not user:
        raise AppException(
            status_code=401,
            code="UNAUTHORIZED",
            message="Not authenticated",
        )
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "company_name": user.company_name,
        "status": user.status,
        "subscription_plan": user.subscription_plan,
        "credit_balance": user.credit_balance,
        "email_verified": user.email_verified,
        "registered_at": user.registered_at,
        "last_login_at": user.last_login_at,
    }
