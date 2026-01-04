#!/usr/bin/env python3
"""
Standalone OAuth Authorization Script

Run this script to authorize the Google MCP server with your Google account.
This only needs to be done once - it will create token.json.
"""

import sys
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

# Configuration
CREDENTIALS_FILE = Path(__file__).parent / "credentials.json"
TOKEN_FILE = Path(__file__).parent / "token.json"
SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/tasks",
    "https://www.googleapis.com/auth/calendar",
    "https://www.googleapis.com/auth/calendar.events",
]


def main():
    print("=" * 70)
    print("Google MCP Server - OAuth Authorization")
    print("=" * 70)
    print()

    # Check if credentials file exists
    if not CREDENTIALS_FILE.exists():
        print(f"❌ Error: credentials.json not found at {CREDENTIALS_FILE}")
        print()
        print("Please download OAuth 2.0 Client ID credentials from:")
        print("https://console.cloud.google.com/apis/credentials")
        print()
        sys.exit(1)

    print(f"✓ Found credentials file: {CREDENTIALS_FILE}")
    print()

    # Check if token already exists
    if TOKEN_FILE.exists():
        print(f"⚠️  Token file already exists: {TOKEN_FILE}")
        response = input("Do you want to re-authorize? (y/N): ")
        if response.lower() != "y":
            print("Aborting. Existing token will be used.")
            sys.exit(0)
        print()

    # Run OAuth flow
    print("Starting OAuth authorization flow...")
    print("A browser window will open. Please:")
    print("  1. Select your Google account")
    print("  2. Click 'Allow' to grant permissions")
    print("  3. Wait for confirmation")
    print()

    try:
        flow = InstalledAppFlow.from_client_secrets_file(
            str(CREDENTIALS_FILE), SCOPES
        )
        creds = flow.run_local_server(port=0)

        # Save the token
        with open(TOKEN_FILE, "w") as token:
            token.write(creds.to_json())

        print()
        print("=" * 70)
        print("✅ Authorization successful!")
        print("=" * 70)
        print(f"Token saved to: {TOKEN_FILE}")
        print()
        print("You can now use the Google MCP server with Claude Code.")
        print("Restart Claude Code to start using the google-services MCP.")
        print("=" * 70)

    except Exception as e:
        print()
        print("=" * 70)
        print("❌ Authorization failed")
        print("=" * 70)
        print(f"Error: {e}")
        print()
        sys.exit(1)


if __name__ == "__main__":
    main()
