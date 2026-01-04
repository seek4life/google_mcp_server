"""
Service Account Authentication with Google APIs

This module handles authentication using Google Service Account credentials
with domain-wide delegation for accessing user data.
"""

import logging
from pathlib import Path
from typing import Optional

from google.auth import exceptions
from google.oauth2 import service_account
from googleapiclient.discovery import build, Resource
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class GoogleAuthConfig(BaseModel):
    """Configuration for Google Service Account authentication."""

    service_account_file: Path = Field(
        default=Path.home() / ".config" / "google-mcp-server" / "service-account.json",
        description="Path to service account JSON key file",
    )
    delegate_email: Optional[str] = Field(
        default=None, description="Email address to impersonate (for domain-wide delegation)"
    )
    scopes: list[str] = Field(
        default=[
            "https://www.googleapis.com/auth/gmail.readonly",
            "https://www.googleapis.com/auth/gmail.send",
            "https://www.googleapis.com/auth/gmail.modify",
            "https://www.googleapis.com/auth/tasks",
            "https://www.googleapis.com/auth/calendar",
            "https://www.googleapis.com/auth/calendar.events",
        ]
    )


class GoogleServiceAuth:
    """Manages Google API authentication and service creation."""

    def __init__(self, config: GoogleAuthConfig):
        self.config = config
        self._credentials = None
        self._validate_setup()

    def _validate_setup(self) -> None:
        """Validate that service account file exists."""
        if not self.config.service_account_file.exists():
            raise FileNotFoundError(
                f"Service account file not found: {self.config.service_account_file}\n"
                f"Please follow setup instructions in docs/SETUP.md"
            )

    def get_credentials(self) -> service_account.Credentials:
        """Get authenticated credentials."""
        if self._credentials is None:
            try:
                credentials = service_account.Credentials.from_service_account_file(
                    str(self.config.service_account_file), scopes=self.config.scopes
                )

                # Apply domain-wide delegation if configured
                if self.config.delegate_email:
                    credentials = credentials.with_subject(self.config.delegate_email)
                    logger.info(f"Using delegated credentials for {self.config.delegate_email}")

                self._credentials = credentials
                logger.info("Successfully authenticated with Google service account")

            except exceptions.GoogleAuthError as e:
                logger.error(f"Authentication failed: {e}")
                raise

        return self._credentials

    def build_service(self, service_name: str, version: str) -> Resource:
        """
        Build a Google API service client.

        Args:
            service_name: Name of the service (gmail, tasks, calendar)
            version: API version (v1, v3, etc.)

        Returns:
            Authenticated service resource
        """
        credentials = self.get_credentials()
        try:
            service = build(service_name, version, credentials=credentials)
            logger.info(f"Built {service_name} {version} service")
            return service
        except Exception as e:
            logger.error(f"Failed to build {service_name} service: {e}")
            raise
