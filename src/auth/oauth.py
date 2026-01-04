"""
OAuth 2.0 Authentication with Google APIs

This module handles authentication using OAuth 2.0 for personal Google accounts.
"""

import logging
import os
from pathlib import Path
from typing import Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build, Resource

logger = logging.getLogger(__name__)


class GoogleOAuthConfig:
    """Configuration for Google OAuth authentication."""

    def __init__(
        self,
        credentials_file: Path,
        token_file: Path,
        scopes: Optional[list[str]] = None,
    ):
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.scopes = scopes or [
            "https://www.googleapis.com/auth/gmail.readonly",
            "https://www.googleapis.com/auth/gmail.send",
            "https://www.googleapis.com/auth/gmail.modify",
            "https://www.googleapis.com/auth/tasks",
            "https://www.googleapis.com/auth/calendar",
            "https://www.googleapis.com/auth/calendar.events",
        ]


class GoogleOAuth:
    """Manages Google API OAuth authentication and service creation."""

    def __init__(self, config: GoogleOAuthConfig):
        self.config = config
        self._credentials: Optional[Credentials] = None
        self._validate_setup()

    def _validate_setup(self) -> None:
        """Validate that credentials file exists."""
        if not self.config.credentials_file.exists():
            raise FileNotFoundError(
                f"OAuth credentials file not found: {self.config.credentials_file}\n"
                f"Please download OAuth 2.0 Client ID credentials from Google Cloud Console"
            )

    def get_credentials(self) -> Credentials:
        """
        Get authenticated credentials.

        If token.json exists, loads it. If expired, refreshes it.
        If doesn't exist, runs OAuth flow to generate it.
        """
        if self._credentials is None:
            creds = None

            # Load existing token if available
            if self.config.token_file.exists():
                logger.info(f"Loading OAuth token from {self.config.token_file}")
                creds = Credentials.from_authorized_user_file(
                    str(self.config.token_file), self.config.scopes
                )

            # If no valid credentials, authenticate
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    logger.info("Refreshing expired OAuth token")
                    creds.refresh(Request())
                else:
                    logger.info("Running OAuth flow to get new token")
                    # For MCP server, we can't do interactive flow
                    # So we'll try headless flow
                    flow = InstalledAppFlow.from_client_secrets_file(
                        str(self.config.credentials_file), self.config.scopes
                    )
                    # Use local server flow
                    creds = flow.run_local_server(port=0)

                # Save the credentials for next run
                with open(self.config.token_file, "w") as token:
                    token.write(creds.to_json())
                logger.info(f"Saved OAuth token to {self.config.token_file}")

            self._credentials = creds
            logger.info("Successfully authenticated with Google OAuth")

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
