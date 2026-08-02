"""
Integrations & Destinations API Routes

Connected accounts (OAuth) and saved destinations.
Endpoints:
- GET  /integrations/accounts          - list connected accounts
- POST /integrations/accounts          - connect an account
- DELETE /integrations/accounts/{id}   - disconnect an account
- GET  /integrations/{provider}/files  - list files for a provider
- GET  /integrations/{provider}/files/{file_id}/worksheets
- CRUD /destinations
"""

from fastapi import APIRouter, Depends, Header
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session as DbSession

from app.database.session import get_db
from app.models.integration import ConnectedAccount, Destination
from app.services import auth_service
from app.services.integration_service import integration_service
from app.utils.exceptions import AppException

router = APIRouter(tags=["integrations"])


def _require_user(authorization: str, db: DbSession):
    token = authorization.replace("Bearer ", "") if authorization else ""
    user = auth_service.get_user_from_token(db, token) if token else None
    if not user:
        raise AppException(status_code=401, code="UNAUTHORIZED", message="Not authenticated")
    return user


class ConnectRequest(BaseModel):
    provider: str
    account_email: str
    account_name: str | None = None
    access_token: str
    refresh_token: str | None = None


class DestinationCreate(BaseModel):
    provider: str
    file_id: str
    file_name: str
    worksheet: str | None = None
    starting_location: str | None = None
    is_default: bool = False


# --- Connected Accounts ---


@router.get("/integrations/accounts")
def list_accounts(
    authorization: str = Header(default=""),
    db: DbSession = Depends(get_db),
):
    user = _require_user(authorization, db)
    accounts = list(
        db.execute(
            select(ConnectedAccount).where(ConnectedAccount.user_id == user.id)
        ).scalars()
    )
    return {
        "accounts": [
            {
                "id": a.id,
                "provider": a.provider,
                "account_email": a.account_email,
                "account_name": a.account_name,
                "status": a.status,
                "created_at": a.created_at,
                "last_used_at": a.last_used_at,
            }
            for a in accounts
        ]
    }


@router.post("/integrations/accounts")
def connect_account(
    req: ConnectRequest,
    authorization: str = Header(default=""),
    db: DbSession = Depends(get_db),
):
    user = _require_user(authorization, db)
    account = ConnectedAccount(
        user_id=user.id,
        provider=req.provider.lower(),
        account_email=req.account_email,
        account_name=req.account_name,
        encrypted_access_token=req.access_token,  # TODO: encrypt at rest
        encrypted_refresh_token=req.refresh_token,
        status="active",
    )
    db.add(account)
    db.commit()
    return {"success": True, "id": account.id}


@router.delete("/integrations/accounts/{account_id}")
def disconnect_account(
    account_id: str,
    authorization: str = Header(default=""),
    db: DbSession = Depends(get_db),
):
    user = _require_user(authorization, db)
    account = db.get(ConnectedAccount, account_id)
    if not account or account.user_id != user.id:
        raise AppException(status_code=404, code="NOT_FOUND", message="Account not found")
    account.status = "disconnected"
    db.commit()
    return {"success": True}


# --- Provider file browsing ---


@router.get("/integrations/{provider}/files")
def list_provider_files(
    provider: str,
    authorization: str = Header(default=""),
    db: DbSession = Depends(get_db),
):
    user = _require_user(authorization, db)
    try:
        files = integration_service.list_files(db, user.id, provider)
    except ValueError as exc:
        raise AppException(status_code=400, code="NO_ACCOUNT", message=str(exc))
    return {"files": files}


@router.get("/integrations/{provider}/files/{file_id}/worksheets")
def list_worksheets(
    provider: str,
    file_id: str,
    authorization: str = Header(default=""),
    db: DbSession = Depends(get_db),
):
    user = _require_user(authorization, db)
    try:
        sheets = integration_service.list_worksheets(db, user.id, provider, file_id)
    except ValueError as exc:
        raise AppException(status_code=400, code="NO_ACCOUNT", message=str(exc))
    return {"worksheets": sheets}


# --- Destinations ---


@router.get("/destinations")
def list_destinations(
    authorization: str = Header(default=""),
    db: DbSession = Depends(get_db),
):
    user = _require_user(authorization, db)
    dests = list(
        db.execute(
            select(Destination).where(Destination.user_id == user.id)
        ).scalars()
    )
    return {
        "destinations": [
            {
                "id": d.id,
                "provider": d.provider,
                "file_id": d.file_id,
                "file_name": d.file_name,
                "worksheet": d.worksheet,
                "starting_location": d.starting_location,
                "is_default": d.is_default,
            }
            for d in dests
        ]
    }


@router.post("/destinations")
def create_destination(
    req: DestinationCreate,
    authorization: str = Header(default=""),
    db: DbSession = Depends(get_db),
):
    user = _require_user(authorization, db)
    if req.is_default:
        for d in db.execute(
            select(Destination).where(Destination.user_id == user.id)
        ).scalars():
            d.is_default = False
    dest = Destination(
        user_id=user.id,
        provider=req.provider.lower(),
        file_id=req.file_id,
        file_name=req.file_name,
        worksheet=req.worksheet,
        starting_location=req.starting_location,
        is_default=req.is_default,
    )
    db.add(dest)
    db.commit()
    return {"success": True, "id": dest.id}


@router.delete("/destinations/{destination_id}")
def delete_destination(
    destination_id: str,
    authorization: str = Header(default=""),
    db: DbSession = Depends(get_db),
):
    user = _require_user(authorization, db)
    dest = db.get(Destination, destination_id)
    if not dest or dest.user_id != user.id:
        raise AppException(status_code=404, code="NOT_FOUND", message="Destination not found")
    db.delete(dest)
    db.commit()
    return {"success": True}
