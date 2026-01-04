# Google MCP Server

Unified MCP server for Gmail, Google Tasks, and Google Calendar integration with Claude Code.

## Features

✅ **24 MCP Tools** - Complete Google services integration
- 📧 **8 Gmail tools** - Read, send, search emails
- ✅ **7 Google Tasks tools** - Full CRUD for task lists and tasks
- 📅 **9 Google Calendar tools** - Event management and scheduling

✅ **Service Account Authentication** - Secure, automated access
✅ **FastMCP Framework** - Production-ready Python MCP implementation
✅ **DSA Workflow Integration** - Perfect for learning and productivity

## Quick Start

```bash
# 1. Install dependencies
cd /Users/nbhat/dsa/python/google_mcp_server
pip install -r requirements.txt

# 2. Set up Google Cloud (see docs/SETUP.md)
# 3. Configure credentials
# 4. Update ~/.mcp.json

# 5. Test
python -m src.main
```

## Documentation

- **[docs/SETUP.md](docs/SETUP.md)** - Complete setup instructions
- **[docs/API_REFERENCE.md](docs/API_REFERENCE.md)** - All 24 tools documented
- **[docs/EXAMPLES.md](docs/EXAMPLES.md)** - Usage examples and workflows

## Tools Overview

### Gmail (8 tools)
- `gmail_list_messages` - List emails with filters
- `gmail_get_message` - Get full email content
- `gmail_send_message` - Send emails
- `gmail_search_messages` - Advanced search
- `gmail_list_labels` - Get all labels
- `gmail_mark_as_read` - Mark messages as read
- `gmail_get_thread` - Get email conversation
- `gmail_draft_message` - Create draft

### Google Tasks (7 tools)
- `tasks_list_tasklists` - List all task lists
- `tasks_create_tasklist` - Create task list
- `tasks_list_tasks` - List tasks
- `tasks_create_task` - Create task
- `tasks_update_task` - Update task
- `tasks_complete_task` - Mark complete
- `tasks_delete_task` - Delete task

### Google Calendar (9 tools)
- `calendar_list_calendars` - List calendars
- `calendar_create_calendar` - Create calendar
- `calendar_list_events` - List events
- `calendar_get_event` - Get event details
- `calendar_create_event` - Create event
- `calendar_update_event` - Update event
- `calendar_delete_event` - Delete event
- `calendar_check_availability` - Check if time is free
- `calendar_find_free_slots` - Find available times

## Example Usage

```
User: "Create a task list for DSA Week 2"
→ Uses tasks_create_tasklist

User: "Schedule a 2-hour practice session tomorrow at 2pm"
→ Uses calendar_create_event

User: "Email my mentor my progress this week"
→ Uses tasks_list_tasks + gmail_send_message
```

## Requirements

- Python 3.10+
- Google Cloud project with APIs enabled
- Service account JSON key
- Claude Code with MCP support

## License

MIT

## Author

Created for DSA learning automation with Claude Code.
