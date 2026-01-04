"""
Google Calendar MCP Tools
Provides CRUD operations for Google Calendar
"""

import logging
from datetime import datetime, timedelta
from typing import Any, Optional

from fastmcp import FastMCP
from googleapiclient.errors import HttpError

from ..auth.service_account import GoogleServiceAuth

logger = logging.getLogger(__name__)


def register_calendar_tools(mcp: FastMCP, auth: GoogleServiceAuth):
    """Register all Google Calendar tools with the MCP server."""

    # Build service once and reuse
    service = auth.build_service("calendar", "v3")

    @mcp.tool()
    def calendar_list_calendars() -> list[dict[str, Any]]:
        """
        List all accessible Google Calendars.

        Returns:
            List of calendars with id, summary, and description
        """
        try:
            results = service.calendarList().list().execute()
            calendars = results.get("items", [])

            logger.info(f"Retrieved {len(calendars)} calendars")

            return [
                {
                    "id": cal.get("id"),
                    "summary": cal.get("summary"),
                    "description": cal.get("description"),
                    "timezone": cal.get("timeZone"),
                }
                for cal in calendars
            ]
        except HttpError as e:
            logger.error(f"Failed to list calendars: {e}")
            raise

    @mcp.tool()
    def calendar_create_calendar(
        summary: str, description: Optional[str] = None, timezone: str = "America/Los_Angeles"
    ) -> dict[str, Any]:
        """
        Create a new Google Calendar.

        Args:
            summary: Calendar name (e.g., "DSA Learning")
            description: Optional calendar description
            timezone: Timezone (default: "America/Los_Angeles")

        Returns:
            Created calendar details
        """
        try:
            calendar_body = {"summary": summary, "timeZone": timezone}

            if description:
                calendar_body["description"] = description

            result = service.calendars().insert(body=calendar_body).execute()

            logger.info(f"Created calendar: {summary}")

            return {
                "id": result.get("id"),
                "summary": result.get("summary"),
                "description": result.get("description"),
                "timezone": result.get("timeZone"),
            }
        except HttpError as e:
            logger.error(f"Failed to create calendar: {e}")
            raise

    @mcp.tool()
    def calendar_list_events(
        calendar_id: str = "primary",
        time_min: Optional[str] = None,
        time_max: Optional[str] = None,
        max_results: int = 10,
    ) -> list[dict[str, Any]]:
        """
        List events in a calendar.

        Args:
            calendar_id: Calendar ID (default: "primary")
            time_min: Start of time range in RFC 3339 format (optional)
            time_max: End of time range in RFC 3339 format (optional)
            max_results: Maximum number of events to return (default: 10)

        Returns:
            List of events
        """
        try:
            results = service.events().list(
                calendarId=calendar_id,
                timeMin=time_min,
                timeMax=time_max,
                maxResults=max_results,
                singleEvents=True,
                orderBy="startTime",
            ).execute()

            events = results.get("items", [])
            logger.info(f"Retrieved {len(events)} events from calendar {calendar_id}")

            return [
                {
                    "id": event.get("id"),
                    "summary": event.get("summary"),
                    "description": event.get("description"),
                    "start": event.get("start"),
                    "end": event.get("end"),
                    "status": event.get("status"),
                }
                for event in events
            ]
        except HttpError as e:
            logger.error(f"Failed to list events: {e}")
            raise

    @mcp.tool()
    def calendar_get_event(calendar_id: str, event_id: str) -> dict[str, Any]:
        """
        Get details of a specific calendar event.

        Args:
            calendar_id: Calendar ID
            event_id: Event ID

        Returns:
            Full event details
        """
        try:
            event = service.events().get(calendarId=calendar_id, eventId=event_id).execute()

            logger.info(f"Retrieved event: {event_id}")

            return {
                "id": event.get("id"),
                "summary": event.get("summary"),
                "description": event.get("description"),
                "start": event.get("start"),
                "end": event.get("end"),
                "attendees": event.get("attendees", []),
                "status": event.get("status"),
                "htmlLink": event.get("htmlLink"),
            }
        except HttpError as e:
            logger.error(f"Failed to get event: {e}")
            raise

    @mcp.tool()
    def calendar_create_event(
        calendar_id: str,
        summary: str,
        start_time: str,
        end_time: str,
        description: Optional[str] = None,
        attendees: Optional[list[str]] = None,
        reminder_minutes: int = 15,
    ) -> dict[str, Any]:
        """
        Create a new calendar event.

        Args:
            calendar_id: Calendar ID
            summary: Event title (e.g., "DSA Practice - Arrays")
            start_time: Start time in RFC 3339 format (e.g., "2026-01-02T14:00:00-08:00")
            end_time: End time in RFC 3339 format
            description: Optional event description
            attendees: Optional list of attendee email addresses
            reminder_minutes: Minutes before event for reminder (default: 15)

        Returns:
            Created event details
        """
        try:
            event_body = {
                "summary": summary,
                "start": {"dateTime": start_time},
                "end": {"dateTime": end_time},
                "reminders": {
                    "useDefault": False,
                    "overrides": [{"method": "popup", "minutes": reminder_minutes}],
                },
            }

            if description:
                event_body["description"] = description

            if attendees:
                event_body["attendees"] = [{"email": email} for email in attendees]

            result = service.events().insert(calendarId=calendar_id, body=event_body).execute()

            logger.info(f"Created event: {summary}")

            return {
                "id": result.get("id"),
                "summary": result.get("summary"),
                "start": result.get("start"),
                "end": result.get("end"),
                "htmlLink": result.get("htmlLink"),
            }
        except HttpError as e:
            logger.error(f"Failed to create event: {e}")
            raise

    @mcp.tool()
    def calendar_update_event(
        calendar_id: str,
        event_id: str,
        summary: Optional[str] = None,
        description: Optional[str] = None,
        start_time: Optional[str] = None,
        end_time: Optional[str] = None,
    ) -> dict[str, Any]:
        """
        Update an existing calendar event.

        Args:
            calendar_id: Calendar ID
            event_id: Event ID
            summary: New event title (optional)
            description: New event description (optional)
            start_time: New start time in RFC 3339 format (optional)
            end_time: New end time in RFC 3339 format (optional)

        Returns:
            Updated event details
        """
        try:
            # Get current event
            event = service.events().get(calendarId=calendar_id, eventId=event_id).execute()

            # Update fields if provided
            if summary is not None:
                event["summary"] = summary
            if description is not None:
                event["description"] = description
            if start_time is not None:
                event["start"] = {"dateTime": start_time}
            if end_time is not None:
                event["end"] = {"dateTime": end_time}

            result = service.events().update(
                calendarId=calendar_id, eventId=event_id, body=event
            ).execute()

            logger.info(f"Updated event: {event_id}")

            return {
                "id": result.get("id"),
                "summary": result.get("summary"),
                "start": result.get("start"),
                "end": result.get("end"),
                "updated": result.get("updated"),
            }
        except HttpError as e:
            logger.error(f"Failed to update event: {e}")
            raise

    @mcp.tool()
    def calendar_delete_event(calendar_id: str, event_id: str) -> dict[str, str]:
        """
        Delete a calendar event.

        Args:
            calendar_id: Calendar ID
            event_id: Event ID

        Returns:
            Success status message
        """
        try:
            service.events().delete(calendarId=calendar_id, eventId=event_id).execute()

            logger.info(f"Deleted event: {event_id}")

            return {"status": "success", "message": f"Event {event_id} deleted successfully"}
        except HttpError as e:
            logger.error(f"Failed to delete event: {e}")
            raise

    @mcp.tool()
    def calendar_check_availability(
        calendar_id: str, start_time: str, end_time: str
    ) -> dict[str, Any]:
        """
        Check if a time slot is available (no conflicting events).

        Args:
            calendar_id: Calendar ID
            start_time: Start time in RFC 3339 format
            end_time: End time in RFC 3339 format

        Returns:
            Availability status and conflicting events if any
        """
        try:
            results = service.events().list(
                calendarId=calendar_id,
                timeMin=start_time,
                timeMax=end_time,
                singleEvents=True,
                orderBy="startTime",
            ).execute()

            events = results.get("items", [])

            is_available = len(events) == 0

            logger.info(
                f"Checked availability for {start_time} to {end_time}: "
                f"{'Available' if is_available else 'Busy'}"
            )

            return {
                "available": is_available,
                "conflicting_events": [
                    {
                        "id": event.get("id"),
                        "summary": event.get("summary"),
                        "start": event.get("start"),
                        "end": event.get("end"),
                    }
                    for event in events
                ],
            }
        except HttpError as e:
            logger.error(f"Failed to check availability: {e}")
            raise

    @mcp.tool()
    def calendar_find_free_slots(
        calendar_id: str,
        date: str,
        duration_minutes: int,
        working_hours_start: str = "09:00",
        working_hours_end: str = "17:00",
    ) -> list[dict[str, str]]:
        """
        Find free time slots on a specific date.

        Args:
            calendar_id: Calendar ID
            date: Date to search in YYYY-MM-DD format (e.g., "2026-01-02")
            duration_minutes: Duration of desired slot in minutes
            working_hours_start: Start of working hours in HH:MM format (default: "09:00")
            working_hours_end: End of working hours in HH:MM format (default: "17:00")

        Returns:
            List of available time slots
        """
        try:
            # Parse date and working hours
            day_start = datetime.fromisoformat(f"{date}T{working_hours_start}:00")
            day_end = datetime.fromisoformat(f"{date}T{working_hours_end}:00")

            # Get all events for the day
            results = service.events().list(
                calendarId=calendar_id,
                timeMin=day_start.isoformat() + "Z",
                timeMax=day_end.isoformat() + "Z",
                singleEvents=True,
                orderBy="startTime",
            ).execute()

            events = results.get("items", [])

            # Find free slots
            free_slots = []
            current_time = day_start

            for event in events:
                event_start = datetime.fromisoformat(
                    event["start"].get("dateTime", event["start"].get("date"))
                )

                # Check if there's a free slot before this event
                time_gap = (event_start - current_time).total_seconds() / 60
                if time_gap >= duration_minutes:
                    free_slots.append(
                        {
                            "start": current_time.isoformat(),
                            "end": (current_time + timedelta(minutes=duration_minutes)).isoformat(),
                            "duration_minutes": duration_minutes,
                        }
                    )

                # Move current time to end of this event
                event_end = datetime.fromisoformat(
                    event["end"].get("dateTime", event["end"].get("date"))
                )
                current_time = max(current_time, event_end)

            # Check if there's time remaining at the end of the day
            remaining_time = (day_end - current_time).total_seconds() / 60
            if remaining_time >= duration_minutes:
                free_slots.append(
                    {
                        "start": current_time.isoformat(),
                        "end": (current_time + timedelta(minutes=duration_minutes)).isoformat(),
                        "duration_minutes": duration_minutes,
                    }
                )

            logger.info(f"Found {len(free_slots)} free slots on {date}")

            return free_slots
        except HttpError as e:
            logger.error(f"Failed to find free slots: {e}")
            raise
        except ValueError as e:
            logger.error(f"Invalid date format: {e}")
            raise

    logger.info("Registered Google Calendar tools")
