"""
Google Tasks MCP Tools
Provides CRUD operations for Google Tasks
"""

import logging
from typing import Any, Optional

from fastmcp import FastMCP
from googleapiclient.errors import HttpError

from ..auth.service_account import GoogleServiceAuth

logger = logging.getLogger(__name__)


def register_tasks_tools(mcp: FastMCP, auth: GoogleServiceAuth):
    """Register all Google Tasks tools with the MCP server."""

    # Build service once and reuse
    service = auth.build_service("tasks", "v1")

    @mcp.tool()
    def tasks_list_tasklists() -> list[dict[str, Any]]:
        """
        List all Google Tasks task lists.

        Returns:
            List of task lists with id, title, and updated timestamp
        """
        try:
            results = service.tasklists().list().execute()
            task_lists = results.get("items", [])

            logger.info(f"Retrieved {len(task_lists)} task lists")

            return [
                {"id": tl.get("id"), "title": tl.get("title"), "updated": tl.get("updated")}
                for tl in task_lists
            ]
        except HttpError as e:
            logger.error(f"Failed to list task lists: {e}")
            raise

    @mcp.tool()
    def tasks_create_tasklist(title: str) -> dict[str, Any]:
        """
        Create a new Google Tasks task list.

        Args:
            title: Name of the task list (e.g., "DSA Week 2")

        Returns:
            Created task list details
        """
        try:
            task_list = {"title": title}
            result = service.tasklists().insert(body=task_list).execute()

            logger.info(f"Created task list: {title}")

            return {
                "id": result.get("id"),
                "title": result.get("title"),
                "updated": result.get("updated"),
            }
        except HttpError as e:
            logger.error(f"Failed to create task list: {e}")
            raise

    @mcp.tool()
    def tasks_list_tasks(
        tasklist_id: str, show_completed: bool = False, show_hidden: bool = False
    ) -> list[dict[str, Any]]:
        """
        List tasks in a specific task list.

        Args:
            tasklist_id: ID of the task list
            show_completed: Include completed tasks (default: False)
            show_hidden: Include hidden (deleted) tasks (default: False)

        Returns:
            List of tasks with details
        """
        try:
            results = service.tasks().list(
                tasklist=tasklist_id, showCompleted=show_completed, showHidden=show_hidden
            ).execute()

            tasks = results.get("items", [])
            logger.info(f"Retrieved {len(tasks)} tasks from list {tasklist_id}")

            return [
                {
                    "id": task.get("id"),
                    "title": task.get("title"),
                    "status": task.get("status"),
                    "notes": task.get("notes"),
                    "due": task.get("due"),
                    "updated": task.get("updated"),
                }
                for task in tasks
            ]
        except HttpError as e:
            logger.error(f"Failed to list tasks: {e}")
            raise

    @mcp.tool()
    def tasks_create_task(
        tasklist_id: str,
        title: str,
        notes: Optional[str] = None,
        due: Optional[str] = None,
        parent: Optional[str] = None,
    ) -> dict[str, Any]:
        """
        Create a new task in a task list.

        Args:
            tasklist_id: ID of the task list
            title: Task title (e.g., "Two Sum (LC 1)")
            notes: Optional task notes/description
            due: Optional due date in RFC 3339 format (e.g., "2026-01-15T00:00:00Z")
            parent: Optional parent task ID for subtasks

        Returns:
            Created task details
        """
        try:
            task_body = {"title": title}

            if notes:
                task_body["notes"] = notes
            if due:
                task_body["due"] = due

            result = service.tasks().insert(
                tasklist=tasklist_id, body=task_body, parent=parent
            ).execute()

            logger.info(f"Created task: {title}")

            return {
                "id": result.get("id"),
                "title": result.get("title"),
                "status": result.get("status"),
                "notes": result.get("notes"),
                "due": result.get("due"),
                "updated": result.get("updated"),
            }
        except HttpError as e:
            logger.error(f"Failed to create task: {e}")
            raise

    @mcp.tool()
    def tasks_update_task(
        tasklist_id: str,
        task_id: str,
        title: Optional[str] = None,
        notes: Optional[str] = None,
        due: Optional[str] = None,
        status: Optional[str] = None,
    ) -> dict[str, Any]:
        """
        Update an existing task.

        Args:
            tasklist_id: ID of the task list
            task_id: ID of the task to update
            title: New task title (optional)
            notes: New task notes (optional)
            due: New due date in RFC 3339 format (optional)
            status: New status ("needsAction" or "completed") (optional)

        Returns:
            Updated task details
        """
        try:
            # Get current task
            task = service.tasks().get(tasklist=tasklist_id, task=task_id).execute()

            # Update fields if provided
            if title is not None:
                task["title"] = title
            if notes is not None:
                task["notes"] = notes
            if due is not None:
                task["due"] = due
            if status is not None:
                task["status"] = status

            result = service.tasks().update(tasklist=tasklist_id, task=task_id, body=task).execute()

            logger.info(f"Updated task: {task_id}")

            return {
                "id": result.get("id"),
                "title": result.get("title"),
                "status": result.get("status"),
                "notes": result.get("notes"),
                "due": result.get("due"),
                "updated": result.get("updated"),
            }
        except HttpError as e:
            logger.error(f"Failed to update task: {e}")
            raise

    @mcp.tool()
    def tasks_complete_task(tasklist_id: str, task_id: str) -> dict[str, Any]:
        """
        Mark a task as completed.

        Args:
            tasklist_id: ID of the task list
            task_id: ID of the task to complete

        Returns:
            Updated task with completed status
        """
        try:
            # Update task status to 'completed'
            task = service.tasks().get(tasklist=tasklist_id, task=task_id).execute()
            task["status"] = "completed"

            result = service.tasks().update(tasklist=tasklist_id, task=task_id, body=task).execute()

            logger.info(f"Completed task: {task_id}")

            return {
                "id": result.get("id"),
                "title": result.get("title"),
                "status": result.get("status"),
                "completed": result.get("completed"),
            }
        except HttpError as e:
            logger.error(f"Failed to complete task: {e}")
            raise

    @mcp.tool()
    def tasks_delete_task(tasklist_id: str, task_id: str) -> dict[str, str]:
        """
        Delete a task from a task list.

        Args:
            tasklist_id: ID of the task list
            task_id: ID of the task to delete

        Returns:
            Success status message
        """
        try:
            service.tasks().delete(tasklist=tasklist_id, task=task_id).execute()

            logger.info(f"Deleted task: {task_id}")

            return {"status": "success", "message": f"Task {task_id} deleted successfully"}
        except HttpError as e:
            logger.error(f"Failed to delete task: {e}")
            raise

    logger.info("Registered Google Tasks tools")
