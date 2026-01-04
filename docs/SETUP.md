# Google MCP Server Setup Guide

Complete setup instructions for the Google Services MCP Server.

## Prerequisites

- Python 3.10 or higher
- Google Cloud account (free tier is sufficient)
- Claude Code with MCP support

---

## Step 1: Install Dependencies

```bash
cd /Users/nbhat/dsa/python/google_mcp_server

# Create and activate virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux
# OR
.\venv\Scripts\activate  # On Windows

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

---

## Step 2: Google Cloud Setup

### 2.1 Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click "Select a project" → "New Project"
3. Project name: `dsa-mcp-server` (or any name you prefer)
4. Click "Create"

### 2.2 Enable Required APIs

1. In the Cloud Console, navigate to **APIs & Services** → **Library**
2. Search for and enable these APIs:
   - **Gmail API**
   - **Google Tasks API**
   - **Google Calendar API**

For each API:
- Click on the API name
- Click "Enable"
- Wait for enablement (usually instant)

### 2.3 Create Service Account

1. Navigate to **IAM & Admin** → **Service Accounts**
2. Click "**+ CREATE SERVICE ACCOUNT**"
3. Service account details:
   - **Name**: `mcp-server-sa`
   - **ID**: `mcp-server-sa` (auto-filled)
   - **Description**: `MCP server for Google services`
4. Click "**Create and Continue**"
5. **Skip** "Grant this service account access to project" (not needed for user data)
6. Click "**Continue**" → "**Done**"

### 2.4 Create and Download JSON Key

1. Find your new service account in the list
2. Click the **three dots (⋮)** → "**Manage keys**"
3. Click "**Add Key**" → "**Create new key**"
4. Select **JSON** format
5. Click "**Create**"
6. The JSON key file will download automatically
7. **Save this file securely** - it grants access to your Google services!

---

## Step 3: Configure Service Account Credentials

### 3.1 Create Config Directory

```bash
mkdir -p ~/.config/google-mcp-server
chmod 700 ~/.config/google-mcp-server
```

### 3.2 Move Service Account Key

```bash
# Move the downloaded JSON file
mv ~/Downloads/dsa-mcp-server-*.json ~/.config/google-mcp-server/service-account.json

# Secure the file (important!)
chmod 600 ~/.config/google-mcp-server/service-account.json
```

### 3.3 Set Environment Variable

Add to your shell configuration (`~/.zshrc` or `~/.bashrc`):

```bash
# Google MCP Server Configuration
export GOOGLE_SERVICE_ACCOUNT_FILE="$HOME/.config/google-mcp-server/service-account.json"
```

Then reload your shell:

```bash
source ~/.zshrc  # or ~/.bashrc
```

---

## Step 4: Grant Service Account Access (Important!)

### Option A: For Personal Use (Recommended for DSA Learning)

The service account needs permission to access YOUR Google data.

#### Using Domain-Wide Delegation (For Google Workspace)

1. Go to [Google Admin Console](https://admin.google.com) (requires admin access)
2. Navigate to **Security** → **API Controls** → **Domain-wide Delegation**
3. Click "**Add new**"
4. Get your service account's **Client ID**:
   - In Cloud Console → IAM & Admin → Service Accounts
   - Click on your service account
   - Copy the **Client ID** (numeric value)
5. In Domain-wide Delegation:
   - **Client ID**: Paste your service account's client ID
   - **OAuth Scopes**: Enter these (comma-separated):
     ```
     https://www.googleapis.com/auth/gmail.readonly,
     https://www.googleapis.com/auth/gmail.send,
     https://www.googleapis.com/auth/gmail.modify,
     https://www.googleapis.com/auth/tasks,
     https://www.googleapis.com/auth/calendar,
     https://www.googleapis.com/auth/calendar.events
     ```
6. Click "**Authorize**"

Then set your email in the environment:

```bash
export GOOGLE_DELEGATE_EMAIL="your-email@example.com"
```

#### Alternative: Share Calendar/Tasks Directly (For Personal Gmail)

If you don't have Google Workspace admin access:

1. **For Calendar**:
   - Open [Google Calendar](https://calendar.google.com)
   - Settings → Your calendar → Share with specific people
   - Add service account email (found in service-account.json as `client_email`)
   - Set permission to "**Make changes to events**"

2. **For Tasks**:
   - Google Tasks doesn't support service account sharing
   - **You'll need to use OAuth instead** (see Alternative Setup below)

3. **For Gmail**:
   - Gmail doesn't support service account sharing for personal accounts
   - **You'll need to use OAuth instead** (see Alternative Setup below)

### Option B: OAuth User Authentication (Alternative)

If service accounts don't work for your use case, you can use OAuth:

1. In Cloud Console → APIs & Services → Credentials
2. Create OAuth 2.0 Client ID
3. Download credentials
4. Modify the auth module to use OAuth flow

*This is more complex and not covered in this guide. The service account method is recommended.*

---

## Step 5: Configure MCP Integration

### 5.1 Update ~/.mcp.json

Edit your MCP configuration file:

```bash
nano ~/.mcp.json
```

Add the `google-services` server:

```json
{
  "mcpServers": {
    "markitdown": {
      "command": "docker",
      "args": ["run", "--rm", "-i", "markitdown-mcp:latest"]
    },
    "browsermcp": {
      "command": "npx",
      "args": ["@browsermcp/mcp@latest"]
    },
    "jira": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-jira"],
      "env": {
        "JIRA_URL": "${JIRA_URL}",
        "JIRA_EMAIL": "${JIRA_EMAIL}",
        "JIRA_API_TOKEN": "${JIRA_API_TOKEN}"
      }
    },
    "google-services": {
      "command": "python3",
      "args": ["-m", "src.main"],
      "cwd": "/Users/nbhat/dsa/python/google_mcp_server",
      "env": {
        "GOOGLE_SERVICE_ACCOUNT_FILE": "${GOOGLE_SERVICE_ACCOUNT_FILE}",
        "GOOGLE_DELEGATE_EMAIL": "${GOOGLE_DELEGATE_EMAIL}",
        "PYTHONPATH": "/Users/nbhat/dsa/python/google_mcp_server"
      }
    }
  }
}
```

### 5.2 Update Project Settings

Edit your project's MCP settings:

```bash
nano /Users/nbhat/dsa/python/.claude/settings.local.json
```

Enable the google-services server:

```json
{
  "permissions": {
    "allow": ["Bash(tree:*)", "WebSearch"]
  },
  "enableAllProjectMcpServers": true,
  "enabledMcpjsonServers": ["markitdown", "browsermcp", "jira", "google-services"]
}
```

---

## Step 6: Test the Installation

### 6.1 Test Server Startup

```bash
cd /Users/nbhat/dsa/python/google_mcp_server
source venv/bin/activate  # If using venv

python -m src.main
```

You should see output like:

```
2026-01-01 12:00:00 - __main__ - INFO - ============================================================
2026-01-01 12:00:00 - __main__ - INFO - Starting Google Services MCP Server
2026-01-01 12:00:00 - __main__ - INFO - ============================================================
2026-01-01 12:00:00 - __main__ - INFO - Service Account File: /Users/.../.config/google-mcp-server/service-account.json
2026-01-01 12:00:00 - __main__ - INFO - ✓ Authentication initialized
2026-01-01 12:00:00 - __main__ - INFO - ✓ Gmail tools registered (8 tools)
2026-01-01 12:00:00 - __main__ - INFO - ✓ Google Tasks tools registered (7 tools)
2026-01-01 12:00:00 - __main__ - INFO - ✓ Google Calendar tools registered (9 tools)
2026-01-01 12:00:00 - __main__ - INFO - ✓ All tools registered successfully (24 total)
2026-01-01 12:00:00 - __main__ - INFO - Server ready - waiting for MCP requests...
```

Press `Ctrl+C` to stop.

### 6.2 Test with Claude Code

1. Restart Claude Code (to load new MCP configuration)
2. Open your DSA project
3. Try a command:

```
"List my Google Tasks task lists"
```

Claude should use the `tasks_list_tasklists` tool and return your task lists!

---

## Troubleshooting

### Error: "Service account file not found"

**Solution**: Verify the file path:

```bash
ls -la ~/.config/google-mcp-server/service-account.json
echo $GOOGLE_SERVICE_ACCOUNT_FILE
```

Ensure the environment variable is set correctly.

### Error: "Permission denied" or "Insufficient permissions"

**Solution**:
1. Verify APIs are enabled in Google Cloud Console
2. Check domain-wide delegation is configured (if using Workspace)
3. Ensure service account email has access to your calendar/tasks
4. Verify scopes match what's configured in delegation

### Error: "Failed to build service"

**Solution**:
1. Check that APIs are enabled
2. Verify JSON key file is valid (not corrupted)
3. Ensure internet connection is working

### Claude Code doesn't see the tools

**Solution**:
1. Restart Claude Code completely
2. Check `~/.mcp.json` syntax is valid (use a JSON validator)
3. Verify `enabledMcpjsonServers` includes "google-services"
4. Check server logs for startup errors

### Tools work but get "403 Forbidden" errors

**Solution**:
- For Gmail/Tasks: Use OAuth instead of service account (personal Gmail limitation)
- For Calendar: Share calendar with service account email
- For Workspace: Ensure domain-wide delegation is properly configured

---

## Security Best Practices

1. **Never commit** `service-account.json` to version control
2. **Restrict file permissions**: `chmod 600 service-account.json`
3. **Store outside project**: Use `~/.config/` not project directory
4. **Rotate keys periodically**: Create new keys every 90 days
5. **Monitor usage**: Check Cloud Console for unexpected API calls
6. **Minimum scopes**: Only grant necessary permissions
7. **Delete unused keys**: Remove old keys from Cloud Console

---

## Next Steps

1. ✅ Server is running
2. ✅ Tools are available in Claude Code
3. ✅ Test basic operations

Now you can:
- Create tasks for your DSA learning
- Schedule practice sessions on calendar
- Send progress emails via Gmail

See:
- **API_REFERENCE.md** - Complete tool documentation
- **EXAMPLES.md** - Usage examples and workflows

---

## Support

If you encounter issues:

1. Check server logs (stderr output)
2. Verify Google Cloud Console setup
3. Test authentication with a simple Python script
4. Review Google API quotas and limits

---

**Happy automating! 🚀**
