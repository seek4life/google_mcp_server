# Credentials Directory

This directory is for reference only. **DO NOT store credentials here.**

## Secure Credential Storage

Store your Google service account JSON key file at:

```
~/.config/google-mcp-server/service-account.json
```

## Why Not Store Here?

1. **Security Risk**: Project directories may be committed to git
2. **Separation of Concerns**: Credentials should be separate from code
3. **Permission Control**: Easier to set restrictive file permissions
4. **Portability**: Same credentials can be used by multiple projects

## Setup Instructions

See **[docs/SETUP.md](../docs/SETUP.md)** for complete credential setup.

## Quick Setup

```bash
# Create config directory
mkdir -p ~/.config/google-mcp-server
chmod 700 ~/.config/google-mcp-server

# Move your downloaded service account key
mv ~/Downloads/your-project-*.json ~/.config/google-mcp-server/service-account.json

# Secure the file
chmod 600 ~/.config/google-mcp-server/service-account.json

# Set environment variable
export GOOGLE_SERVICE_ACCOUNT_FILE="$HOME/.config/google-mcp-server/service-account.json"
```

## File Format

The service account JSON should look like:

```json
{
  "type": "service_account",
  "project_id": "your-project",
  "private_key_id": "...",
  "private_key": "-----BEGIN PRIVATE KEY-----\n...",
  "client_email": "mcp-server-sa@your-project.iam.gserviceaccount.com",
  "client_id": "...",
  "auth_uri": "https://accounts.google.com/o/oauth2/auth",
  "token_uri": "https://oauth2.googleapis.com/token",
  ...
}
```

## Security Checklist

- [ ] File stored outside project directory
- [ ] File permissions set to 600 (owner read/write only)
- [ ] Path added to .gitignore (if not already)
- [ ] Environment variable set correctly
- [ ] Old/unused keys deleted from Google Cloud Console

---

**Never commit credentials to version control!**
