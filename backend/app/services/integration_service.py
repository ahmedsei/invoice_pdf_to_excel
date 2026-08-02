"""
Integration Service Layer

The extraction engine produces structured financial data only. The Integration
Service decides where to send it. Each external provider (Microsoft, Google,
future APIs) is a separate adapter. This allows future integrations without
modifying the extraction engine.
"""

from abc import ABC, abstractmethod
from typing import Any

from sqlalchemy.orm import Session as DbSession

from app.models.integration import ConnectedAccount, Destination


class IntegrationAdapter(ABC):
    """Base class for all integration adapters."""

    provider: str = "base"

    @abstractmethod
    def list_files(self, account: ConnectedAccount, **kwargs) -> list[dict]:
        """List available files (workbooks/spreadsheets)."""

    @abstractmethod
    def list_worksheets(self, account: ConnectedAccount, file_id: str, **kwargs) -> list[dict]:
        """List worksheets/tabs in a file."""

    @abstractmethod
    def append_data(
        self,
        account: ConnectedAccount,
        file_id: str,
        worksheet: str,
        data: list[dict],
        starting_location: str | None = None,
        **kwargs,
    ) -> dict:
        """Append extracted data to a destination."""


class MicrosoftAdapter(IntegrationAdapter):
    """Microsoft Excel Online (OneDrive/SharePoint) via Microsoft Graph API."""

    provider = "microsoft"

    def list_files(self, account: ConnectedAccount, **kwargs) -> list[dict]:
        # Placeholder: would call Microsoft Graph API
        return []

    def list_worksheets(self, account: ConnectedAccount, file_id: str, **kwargs) -> list[dict]:
        return []

    def append_data(
        self,
        account: ConnectedAccount,
        file_id: str,
        worksheet: str,
        data: list[dict],
        starting_location: str | None = None,
        **kwargs,
    ) -> dict:
        return {"provider": self.provider, "status": "pending"}


class GoogleSheetsAdapter(IntegrationAdapter):
    """Google Sheets via Google Sheets API."""

    provider = "google"

    def list_files(self, account: ConnectedAccount, **kwargs) -> list[dict]:
        return []

    def list_worksheets(self, account: ConnectedAccount, file_id: str, **kwargs) -> list[dict]:
        return []

    def append_data(
        self,
        account: ConnectedAccount,
        file_id: str,
        worksheet: str,
        data: list[dict],
        starting_location: str | None = None,
        **kwargs,
    ) -> dict:
        return {"provider": self.provider, "status": "pending"}


class IntegrationService:
    """Routes extracted data to the appropriate provider adapter."""

    _adapters: dict[str, IntegrationAdapter] = {
        "microsoft": MicrosoftAdapter(),
        "google": GoogleSheetsAdapter(),
    }

    def get_adapter(self, provider: str) -> IntegrationAdapter:
        adapter = self._adapters.get(provider.lower())
        if not adapter:
            raise ValueError(f"Unsupported provider: {provider}")
        return adapter

    def list_files(self, db: DbSession, user_id: str, provider: str) -> list[dict]:
        account = self._get_account(db, user_id, provider)
        return self.get_adapter(provider).list_files(account)

    def list_worksheets(self, db: DbSession, user_id: str, provider: str, file_id: str) -> list[dict]:
        account = self._get_account(db, user_id, provider)
        return self.get_adapter(provider).list_worksheets(account, file_id)

    def append_to_destination(
        self,
        db: DbSession,
        user_id: str,
        destination: Destination,
        data: list[dict],
    ) -> dict:
        account = db.get(ConnectedAccount, destination.connected_account_id)
        if not account or account.user_id != user_id:
            raise ValueError("Destination account not found")
        return self.get_adapter(destination.provider).append_data(
            account,
            destination.file_id,
            destination.worksheet or "",
            data,
            destination.starting_location,
        )

    def _get_account(self, db: DbSession, user_id: str, provider: str) -> ConnectedAccount:
        from sqlalchemy import select

        account = db.execute(
            select(ConnectedAccount).where(
                ConnectedAccount.user_id == user_id,
                ConnectedAccount.provider == provider.lower(),
                ConnectedAccount.status == "active",
            )
        ).scalars().first()
        if not account:
            raise ValueError(f"No active {provider} account connected")
        return account


# Singleton instance
integration_service = IntegrationService()
