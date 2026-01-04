"""
Gmail MCP Tools
Provides basic Gmail operations (read, send, search emails)
"""

import base64
import logging
from email.mime.text import MIMEText
from typing import Any, Optional

from fastmcp import FastMCP
from googleapiclient.errors import HttpError

from ..auth.service_account import GoogleServiceAuth

logger = logging.getLogger(__name__)


def register_gmail_tools(mcp: FastMCP, auth: GoogleServiceAuth):
    """Register all Gmail tools with the MCP server."""

    # Build service once and reuse
    service = auth.build_service("gmail", "v1")

    @mcp.tool()
    def gmail_list_messages(
        query: Optional[str] = None, max_results: int = 10, label_ids: Optional[list[str]] = None
    ) -> list[dict[str, Any]]:
        """
        List Gmail messages.

        Args:
            query: Gmail search query (e.g., "is:unread", "from:mentor@example.com")
            max_results: Maximum number of messages to return (default: 10)
            label_ids: Filter by label IDs (e.g., ["INBOX", "UNREAD"])

        Returns:
            List of message summaries
        """
        try:
            params = {"userId": "me", "maxResults": max_results}
            if query:
                params["q"] = query
            if label_ids:
                params["labelIds"] = label_ids

            results = service.users().messages().list(**params).execute()
            messages = results.get("messages", [])

            # Get details for each message
            detailed_messages = []
            for msg in messages:
                msg_data = service.users().messages().get(userId="me", id=msg["id"]).execute()
                headers = {h["name"]: h["value"] for h in msg_data["payload"]["headers"]}

                detailed_messages.append(
                    {
                        "id": msg_data["id"],
                        "threadId": msg_data["threadId"],
                        "subject": headers.get("Subject", ""),
                        "from": headers.get("From", ""),
                        "date": headers.get("Date", ""),
                        "snippet": msg_data.get("snippet", ""),
                    }
                )

            logger.info(f"Retrieved {len(detailed_messages)} messages")
            return detailed_messages

        except HttpError as e:
            logger.error(f"Failed to list messages: {e}")
            raise

    @mcp.tool()
    def gmail_get_message(message_id: str) -> dict[str, Any]:
        """
        Get full details of a specific email message.

        Args:
            message_id: Gmail message ID

        Returns:
            Full message details including headers and body
        """
        try:
            message = service.users().messages().get(userId="me", id=message_id).execute()

            headers = {h["name"]: h["value"] for h in message["payload"]["headers"]}

            # Extract body
            body = ""
            if "parts" in message["payload"]:
                for part in message["payload"]["parts"]:
                    if part["mimeType"] == "text/plain":
                        body_data = part["body"].get("data", "")
                        if body_data:
                            body = base64.urlsafe_b64decode(body_data).decode("utf-8")
                            break
            else:
                body_data = message["payload"]["body"].get("data", "")
                if body_data:
                    body = base64.urlsafe_b64decode(body_data).decode("utf-8")

            logger.info(f"Retrieved message: {message_id}")

            return {
                "id": message["id"],
                "threadId": message["threadId"],
                "subject": headers.get("Subject", ""),
                "from": headers.get("From", ""),
                "to": headers.get("To", ""),
                "date": headers.get("Date", ""),
                "body": body,
                "snippet": message.get("snippet", ""),
            }

        except HttpError as e:
            logger.error(f"Failed to get message: {e}")
            raise

    @mcp.tool()
    def gmail_send_message(
        to: str, subject: str, body: str, cc: Optional[str] = None, bcc: Optional[str] = None
    ) -> dict[str, Any]:
        """
        Send an email via Gmail.

        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body (plain text)
            cc: CC recipients (optional)
            bcc: BCC recipients (optional)

        Returns:
            Sent message details
        """
        try:
            message = MIMEText(body)
            message["to"] = to
            message["subject"] = subject

            if cc:
                message["cc"] = cc
            if bcc:
                message["bcc"] = bcc

            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
            send_message = {"raw": raw_message}

            result = service.users().messages().send(userId="me", body=send_message).execute()

            logger.info(f"Sent email to {to}: {subject}")

            return {
                "id": result["id"],
                "threadId": result["threadId"],
                "labelIds": result.get("labelIds", []),
            }

        except HttpError as e:
            logger.error(f"Failed to send message: {e}")
            raise

    @mcp.tool()
    def gmail_search_messages(query: str, max_results: int = 25) -> list[dict[str, Any]]:
        """
        Search Gmail messages using advanced query syntax.

        Args:
            query: Gmail search query (e.g., "subject:interview after:2026/01/01")
            max_results: Maximum number of results (default: 25)

        Returns:
            List of matching messages

        Query examples:
            - "is:unread" - Unread messages
            - "from:mentor@example.com" - From specific sender
            - "subject:DSA" - Subject contains DSA
            - "has:attachment" - Has attachments
            - "after:2026/01/01 before:2026/01/31" - Date range
        """
        try:
            results = service.users().messages().list(
                userId="me", q=query, maxResults=max_results
            ).execute()

            messages = results.get("messages", [])

            # Get details for each message
            detailed_messages = []
            for msg in messages:
                msg_data = service.users().messages().get(userId="me", id=msg["id"]).execute()
                headers = {h["name"]: h["value"] for h in msg_data["payload"]["headers"]}

                detailed_messages.append(
                    {
                        "id": msg_data["id"],
                        "subject": headers.get("Subject", ""),
                        "from": headers.get("From", ""),
                        "date": headers.get("Date", ""),
                        "snippet": msg_data.get("snippet", ""),
                    }
                )

            logger.info(f"Found {len(detailed_messages)} messages matching query: {query}")
            return detailed_messages

        except HttpError as e:
            logger.error(f"Failed to search messages: {e}")
            raise

    @mcp.tool()
    def gmail_list_labels() -> list[dict[str, Any]]:
        """
        List all Gmail labels.

        Returns:
            List of labels with id, name, and type
        """
        try:
            results = service.users().labels().list(userId="me").execute()
            labels = results.get("labels", [])

            logger.info(f"Retrieved {len(labels)} labels")

            return [
                {"id": label["id"], "name": label["name"], "type": label.get("type", "user")}
                for label in labels
            ]

        except HttpError as e:
            logger.error(f"Failed to list labels: {e}")
            raise

    @mcp.tool()
    def gmail_mark_as_read(message_ids: list[str]) -> dict[str, str]:
        """
        Mark one or more messages as read.

        Args:
            message_ids: List of message IDs to mark as read

        Returns:
            Success status message
        """
        try:
            for msg_id in message_ids:
                service.users().messages().modify(
                    userId="me", id=msg_id, body={"removeLabelIds": ["UNREAD"]}
                ).execute()

            logger.info(f"Marked {len(message_ids)} messages as read")

            return {
                "status": "success",
                "message": f"Marked {len(message_ids)} messages as read",
            }

        except HttpError as e:
            logger.error(f"Failed to mark messages as read: {e}")
            raise

    @mcp.tool()
    def gmail_get_thread(thread_id: str) -> dict[str, Any]:
        """
        Get all messages in an email thread (conversation).

        Args:
            thread_id: Gmail thread ID

        Returns:
            Thread details with all messages
        """
        try:
            thread = service.users().threads().get(userId="me", id=thread_id).execute()

            messages = []
            for msg in thread.get("messages", []):
                headers = {h["name"]: h["value"] for h in msg["payload"]["headers"]}
                messages.append(
                    {
                        "id": msg["id"],
                        "subject": headers.get("Subject", ""),
                        "from": headers.get("From", ""),
                        "date": headers.get("Date", ""),
                        "snippet": msg.get("snippet", ""),
                    }
                )

            logger.info(f"Retrieved thread {thread_id} with {len(messages)} messages")

            return {"id": thread["id"], "historyId": thread.get("historyId"), "messages": messages}

        except HttpError as e:
            logger.error(f"Failed to get thread: {e}")
            raise

    @mcp.tool()
    def gmail_draft_message(
        to: str, subject: str, body: str
    ) -> dict[str, Any]:
        """
        Create a draft email (without sending).

        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body (plain text)

        Returns:
            Created draft details
        """
        try:
            message = MIMEText(body)
            message["to"] = to
            message["subject"] = subject

            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
            draft_body = {"message": {"raw": raw_message}}

            result = service.users().drafts().create(userId="me", body=draft_body).execute()

            logger.info(f"Created draft to {to}: {subject}")

            return {
                "id": result["id"],
                "message": {
                    "id": result["message"]["id"],
                    "threadId": result["message"]["threadId"],
                },
            }

        except HttpError as e:
            logger.error(f"Failed to create draft: {e}")
            raise

    logger.info("Registered Gmail tools")
