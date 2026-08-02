"""
Application Configuration

Uses pydantic-settings to load environment variables from .env file.
All configuration values are validated at startup.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator
from typing import Optional


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    Environment variables are loaded from:
    1. .env file in the project root
    2. System environment variables
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Application
    APP_NAME: str = "Invoice PDF to Excel Extractor"

    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    SECRET_KEY: str = "change-me-in-production"

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Database (Supabase/PostgreSQL)
    DATABASE_URL: Optional[str] = None
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20

    # File Upload
    MAX_UPLOAD_SIZE_MB: int = 20
    TEMP_FILE_DIR: str = "/tmp/invoice_processing"
    TEMP_FILE_RETENTION_MINUTES: int = 5

    # Stripe
    STRIPE_SECRET_KEY: Optional[str] = None
    STRIPE_PUBLISHABLE_KEY: Optional[str] = None
    STRIPE_WEBHOOK_SECRET: Optional[str] = None

    # OCR
    OCR_ENABLED: bool = True
    OCR_TIMEOUT_SECONDS: int = 30

    # CORS
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:5173"

    # ------------------------------------------------------------------
    # Destination Integrations (Vendor Workbook feature)
    # ------------------------------------------------------------------
    # These are the destinations where an approved invoice can be saved.
    # Local Excel (.xlsx) is fully supported. The cloud destinations
    # (Microsoft Excel Online, Google Sheets) are implemented and reuse the
    # same canonical row schema defined in the workbook service.
    # ------------------------------------------------------------------

    # Microsoft Excel Online (OneDrive/SharePoint) via Microsoft Graph API
    MICROSOFT_CLIENT_ID: Optional[str] = None
    MICROSOFT_CLIENT_SECRET: Optional[str] = None
    MICROSOFT_TENANT_ID: str = "common"  # common | organizations | consumers | tenant-id
    MICROSOFT_REDIRECT_URI: Optional[str] = None
    MICROSOFT_SCOPES: str = (
        "Files.ReadWrite.All Sites.ReadWrite.All offline_access"
    )

    # Google Sheets via Google Sheets API
    GOOGLE_CLIENT_ID: Optional[str] = None
    GOOGLE_CLIENT_SECRET: Optional[str] = None
    GOOGLE_REDIRECT_URI: Optional[str] = None
    GOOGLE_SCOPES: str = (
        "https://www.googleapis.com/auth/spreadsheets "
        "https://www.googleapis.com/auth/drive.file"
    )



    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 10

    # Logging
    LOG_LEVEL: str = "INFO"

    @field_validator("DEBUG", mode="before")
    @classmethod
    def parse_debug(cls, value: object) -> bool:
        """Parse DEBUG from various formats, ignoring system env conflicts."""
        if isinstance(value, bool):
            return value
        if isinstance(value, str):
            return value.lower() in ("true", "1", "yes", "on")
        return False

    @field_validator("OCR_ENABLED", mode="before")
    @classmethod
    def parse_ocr_enabled(cls, value: object) -> bool:
        """Parse OCR_ENABLED from various formats."""
        if isinstance(value, bool):
            return value
        if isinstance(value, str):
            return value.lower() in ("true", "1", "yes", "on")
        return True


settings = Settings()
