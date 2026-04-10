---
name: "ado-setup"
description: "Setup and configuration workflow for ADO Connect. Use when: setting up Azure DevOps connection, configuring PAT tokens, creating .env files, validating connection to ADO, or initializing the database. Helps complete initial project setup."
---

# ADO Connect Setup Skill

Complete workflow for setting up and configuring Azure DevOps connection for ADO Connect.

## When to Use This Skill

- First-time setup of ADO Connect
- Configuring Azure DevOps authentication
- Creating or updating .env configuration
- Setting up new ADO projects with ADO Connect
- Validating ADO credentials and connectivity

## Prerequisites

- Python 3.8+ installed
- Azure DevOps organization and project
- Admin access to create Personal Access Tokens (PATs)

## Step-by-Step Setup

### Step 1: Create Personal Access Token (PAT)

1. Navigate to Azure DevOps: `https://dev.azure.com/{organization}/_usersSettings/tokens`
2. Click **"New Token"** button
3. Fill in the form:
   - **Name**: `ADOConnect` (or your preferred name)
   - **Organization**: Select your organization
   - **Expiration**: 1 year (or your security policy)
   - **Scopes**: Scroll down and select "**Work Items (Read)**"
   - Alternative: Select "**Full access**" if issues with limited scope
4. Click **"Create"** button
5. **Copy the token immediately** - you won't see it again after closing this dialog
6. Store securely (not in code, only in .env)

### Step 2: Prepare Configuration File

1. Navigate to project root: `C:\SCProjects\ADOConnect`
2. Look for `.env.example` file
3. Create a copy named `.env`:
   ```powershell
   copy .env.example .env
   ```
4. Open `.env` in your editor:
   ```powershell
   notepad .env
   ```

### Step 3: Fill in Configuration

Edit `.env` with your values:

```
ADO_ORGANIZATION=your_org_name
ADO_PROJECT=your_project_name
ADO_PAT=your_pat_token_here
DB_PATH=./data/ado_data.db
SYNC_INTERVAL_MINUTES=60
```

**Where to find these values:**

| Variable | Where to Find | Example |
|----------|---------------|---------|
| ADO_ORGANIZATION | URL: `https://dev.azure.com/{org}/` | `contoso` |
| ADO_PROJECT | URL or ADO project name | `MyProject` |
| ADO_PAT | Just created in Step 1 | `phs6a...` (long string) |
| ADO_TEAM | (Optional) Azure DevOps Area Path / Team | `Backend` or `Frontend` |
| DB_PATH | Local path for database | `./data/ado_data.db` |
| SYNC_INTERVAL_MINUTES | How often to sync (optional) | `60` (recommended) |

### Step 4: Install Dependencies

```powershell
# Navigate to project
cd C:\SCProjects\ADOConnect

# Create virtual environment (recommended)
python -m venv venv

# Activate environment
venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

### Step 5: Validate Configuration

```powershell
# Test the connection
python main.py --test-connection
```

**Expected output if successful:**
```
Testing connection to Azure DevOps...
✓ Connection successful!
```

**If connection fails:**
- Check organization name: Visit `https://dev.azure.com/{your_org}` in browser
- Check project name: Go to organization and verify exact project name
- Check PAT: Verify token hasn't expired and has correct scopes
- Check network: Can you reach `https://dev.azure.com` from your network?

### Step 6: Initialize Database

```powershell
# Run initial sync to create database
python main.py --sync
```

**What happens:**
- Connects to Azure DevOps
- Fetches all work items from project
- Creates SQLite database at `./data/ado_data.db`
- Stores work items and calculates metrics
- Logs sync operation to sync_history table

**Expected output:**
```
Starting synchronization...
✓ Sync successful!
  Items synced: 247
```

### Step 7: Verify Setup

```powershell
# View summary of synced data
python main.py --summary
```

**Expected output:**
```
=== Data Summary ===
Total items: 247
Database: ./data/ado_data.db

By State:
  New: 12
  Active: 45
  Done: 190

By Type:
  Bug: 23
  Feature: 89
  Task: 135
```

✓ **Setup Complete!** Your ADO data is now in the local database.

## Optional: Filter by Team

If you want to sync work items from only a specific team:

1. **Find your team's Area Path** in Azure DevOps:
   - Go to: `https://dev.azure.com/{org}/{project}/_settings/areas`
   - Find your team in the list (e.g., "Backend", "Frontend")
   - Copy the exact name

2. **Update .env**:
   ```
   ADO_TEAM=Backend
   ```
   Or:
   ```
   ADO_TEAM=Frontend
   ```

3. **Re-run sync**:
   ```powershell
   python main.py --sync
   ```

4. **Verify filtered results**:
   ```powershell
   python main.py --summary
   # Should show only items from the specified team
   ```

**Note**: Leave `ADO_TEAM` empty in .env to sync all teams (default behavior)

## Common Configuration Issues

### Issue: "ADO_ORGANIZATION not set in .env"

**Cause**: Variable not in .env file or has empty value

**Fix**:
```powershell
# Open .env
notepad .env

# Verify lines like:
ADO_ORGANIZATION=contoso    # Should not be empty
ADO_PROJECT=MyProject       # Should not be empty
ADO_PAT=phs6a...            # Should not be empty

# Save file
# Try again: python main.py --test-connection
```

### Issue: "Invalid authentication credentials"

**Cause**: PAT is expired, incorrect, or lacks required scope

**Fix**:
1. Go to `https://dev.azure.com/_usersSettings/tokens`
2. Find the ADOConnect token
3. Check expiration date (not expired?)
4. Check scopes (includes "Work Items (Read)"?)
5. If issues: Delete and create a new token
6. Copy new token to .env
7. Try: `python main.py --test-connection`

### Issue: "Project not found"

**Cause**: Project name is incorrect or typo

**Fix**:
1. Go to `https://dev.azure.com/{organization}`
2. See your projects listed on left side
3. Copy exact project name (case-sensitive)
4. Update ADO_PROJECT in .env
5. Try: `python main.py --test-connection`

### Issue: ".env file not found"

**Cause**: Didn't create .env from .env.example

**Fix**:
```powershell
cd C:\SCProjects\ADOConnect
copy .env.example .env
notepad .env
# Fill in values
```

### Issue: "Synced 0 items"

**Cause**: Project has no work items, or permissions issue

**Fix**:
```powershell
# 1. Verify project has work items
# Go to https://dev.azure.com/{org}/{project}/_workitems
# Do you see any work items?

# 2. Create a test work item if needed
# Go to: https://dev.azure.com/{org}/{project}/_workitems
# Click "New item" > "Bug" > Add title > Save

# 3. Try sync again
python main.py --sync

# 4. Check summary
python main.py --summary
```

### Issue: "Team filter syncs 0 items or too few"

**Cause**: Team name doesn't match Area Path exactly, or team has no items

**Fix**:
1. Verify team name in Azure DevOps:
   - Go to: `https://dev.azure.com/{org}/{project}/_settings/areas`
   - Find exact team name (case-sensitive)
   - Example: "Backend" not "BACKEND"

2. Update .env with exact case-sensitive name:
   ```
   ADO_TEAM=Backend
   ```

3. Verify team has work items:
   - Go to: `https://dev.azure.com/{org}/{project}/_workitems?type=All&area={project}\\{team}`
   - See items listed?

4. Try sync again:
   ```powershell
   python main.py --sync
   python main.py --summary
   ```

5. Temporarily remove team filter to verify project has items:
   ```
   ADO_TEAM=
   ```
   Then sync to see total count.

## Configuration Reference

### Full .env Template

```
# Azure DevOps Configuration
# Your organization name from https://dev.azure.com/{org}
ADO_ORGANIZATION=your_org_name

# Your project name
ADO_PROJECT=your_project_name

# Personal Access Token (keep secure!)
# Create at https://dev.azure.com/_usersSettings/tokens
ADO_PAT=your_pat_token_here

# Optional: Filter work items by team
# Leave empty to sync all teams, or set to your team name
# Team name must match the Area Path in Azure DevOps
# Example: ADO_TEAM=Backend or ADO_TEAM=Frontend
ADO_TEAM=

# Local Database
# Path to SQLite database file
DB_PATH=./data/ado_data.db

# Sync Settings
# How many minutes between automatic syncs
SYNC_INTERVAL_MINUTES=60
```

### Environment Variable Validation

The application validates these required variables:
- `ADO_ORGANIZATION`: Must not be empty
- `ADO_PROJECT`: Must not be empty
- `ADO_PAT`: Must not be empty

Optional variables:
- `ADO_TEAM`: Leave empty for all teams, or set to team name (must match Area Path in ADO)
- `DB_PATH`: Optional (defaults to ./data/ado_data.db)
- `SYNC_INTERVAL_MINUTES`: Optional (defaults to 60)

**Validation happens at runtime:** `Config.validate()` is called before any operation

## Next Steps After Setup

Once configured successfully:

1. **View Data Summary**: `python main.py --summary`
2. **Explore Database**: Open `./data/ado_data.db` with SQLite browser
3. **Export to Power BI**: Use `/powerbi-export` skill
4. **Schedule Syncs**: Use `/schedule-sync` skill
5. **Create Dashboard**: See POWERBI_GUIDE.md
6. **Troubleshoot Issues**: Use `/troubleshooting` skill

## Security Best Practices

- **PAT Tokens**:
  - Treat like passwords
  - Never commit `.env` to git (it's in .gitignore)
  - Rotate tokens periodically (every 6-12 months)
  - Use minimal required scopes ("Work Items (Read)" only)

- **Database File**:
  - `./data/ado_data.db` contains work item data
  - Treat as confidential
  - Don't share with untrusted parties
  - Back up periodically

- **Export Files**:
  - CSV/JSON exports may contain sensitive data
  - Store in secure location
  - Don't accidentally commit to git

## Troubleshooting Command Reference

```powershell
# Validate .env configuration
python -c "from config.settings import Config; Config.validate(); print('✓ Config valid')"

# Test connection without sync
python main.py --test-connection

# Run full setup validation
python quickstart.py

# Check environment variables (shows values)
python -c "import os; from dotenv import load_dotenv; load_dotenv(); [print(f'{k}={v}') for k,v in os.environ.items() if 'ADO' in k]"

# Verify database created
python -c "import os; print(f'DB exists: {os.path.exists(\"./data/ado_data.db\")}')"

# Count items in database
python -c "import sqlite3; conn=sqlite3.connect('./data/ado_data.db'); print(f'Items: {conn.execute(\"SELECT COUNT(*) FROM work_items\").fetchone()[0]}'); conn.close()"
```

## Related Skills

- **`/ado-sync`**: Run data synchronization
- **`/powerbi-export`**: Export data for Power BI
- **`/troubleshooting`**: Debugging common issues
- **`@ado-connect`**: Developer agent for code changes

## Documentation Reference

- **GETTING_STARTED.md**: Complete step-by-step guide
- **README.md**: Full reference documentation
- **copilot-instructions.md**: Project conventions
