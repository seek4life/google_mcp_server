"""
Google Services MCP Server
Provides unified MCP tools for Gmail, Google Tasks, and Google Calendar
"""

import logging
import os
import sys
from pathlib import Path

from fastmcp import FastMCP
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from .auth.oauth import GoogleOAuth, GoogleOAuthConfig
from .services.calendar import register_calendar_tools
from .services.gmail import register_gmail_tools
from .services.tasks import register_tasks_tools

# Configure logging to stderr (critical for STDIO transport)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    stream=sys.stderr,  # MUST use stderr for STDIO MCP servers
)
logger = logging.getLogger(__name__)


class ServerSettings(BaseSettings):
    """Server configuration from environment variables."""

    model_config = SettingsConfigDict(
        env_prefix="GOOGLE_", env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    oauth_credentials_file: Path = Field(
        default=Path.home() / "dsa" / "python" / "google_mcp_server" / "credentials.json",
        description="Path to OAuth 2.0 credentials JSON file",
    )
    oauth_token_file: Path = Field(
        default=Path.home() / "dsa" / "python" / "google_mcp_server" / "token.json",
        description="Path to OAuth token file (will be created on first run)",
    )


# Initialize FastMCP server
mcp = FastMCP("Google Services")

# Global auth instance
_auth_instance: GoogleOAuth | None = None


def get_auth() -> GoogleOAuth:
    """Get or create the global auth instance."""
    global _auth_instance
    if _auth_instance is None:
        settings = ServerSettings()
        auth_config = GoogleOAuthConfig(
            credentials_file=settings.oauth_credentials_file,
            token_file=settings.oauth_token_file,
        )
        _auth_instance = GoogleOAuth(auth_config)
        logger.info("Initialized Google OAuth authentication")
    return _auth_instance


def main():
    """Main entry point for the MCP server."""
    logger.info("=" * 60)
    logger.info("Starting Google Services MCP Server")
    logger.info("=" * 60)

    try:
        # Log configuration
        settings = ServerSettings()
        logger.info(f"OAuth Credentials File: {settings.oauth_credentials_file}")
        logger.info(f"OAuth Token File: {settings.oauth_token_file}")

        # Initialize authentication
        auth = get_auth()
        logger.info("✓ Authentication initialized")

        # Register all tools
        logger.info("Registering tools...")
        register_gmail_tools(mcp, auth)
        logger.info("✓ Gmail tools registered (8 tools)")

        register_tasks_tools(mcp, auth)
        logger.info("✓ Google Tasks tools registered (7 tools)")

        register_calendar_tools(mcp, auth)
        logger.info("✓ Google Calendar tools registered (9 tools)")

        logger.info("=" * 60)
        logger.info("✓ All tools registered successfully (24 total)")
        logger.info("Server ready - waiting for MCP requests...")
        logger.info("=" * 60)

        # Run server with STDIO transport
        mcp.run(transport="stdio")

    except FileNotFoundError as e:
        logger.error("=" * 60)
        logger.error("SETUP ERROR: OAuth credentials file not found")
        logger.error("=" * 60)
        logger.error(str(e))
        logger.error("")
        logger.error("Please complete setup:")
        logger.error("1. Create Google Cloud project")
        logger.error("2. Enable Gmail, Tasks, and Calendar APIs")
        logger.error("3. Create OAuth 2.0 Client ID and download credentials.json")
        logger.error("4. Save to: ~/dsa/python/google_mcp_server/credentials.json")
        logger.error("")
        logger.error("On first run, you'll be prompted to authorize in your browser")
        logger.error("=" * 60)
        sys.exit(1)

    except Exception as e:
        logger.error("=" * 60)
        logger.error("SERVER STARTUP FAILED")
        logger.error("=" * 60)
        logger.error(f"Error: {e}", exc_info=True)
        logger.error("=" * 60)
        sys.exit(1)


if __name__ == "__main__":
    main()
