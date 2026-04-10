---
name: "ado-sync"
description: "Synchronization workflow for ADO Connect. Use when: running data sync from Azure DevOps, scheduling recurring syncs, checking sync history, troubleshooting sync failures, or optimizing sync performance. Handles all sync-related operations."
---

# ADO Sync Skill

Complete workflow for synchronizing Azure DevOps data to local SQLite database.

## When to Use This Skill

- Running manual data synchronization
- Setting up automatic/scheduled syncs
- Diagnosing sync failures
- Optimizing sync performance
- Checking sync history and logs
- Resuming failed syncs

## Prerequisites

- ADO Connect setup complete (`/ado-setup` skill)
- .env file configured with valid ADO credentials
- At least one successful test connection

## Understanding the Sync Process

### What Sync Does

1. **Connects to Azure DevOps** using PAT authentication
2. **Fetches all work items** from the project
3. **Parses and normalizes** work item data
4. **Inserts/updates database** with latest information
5. **Calculates project metrics** (completion %, velocity, etc.)
6. **Logs sync operation** to sync_history table

### Data Synced

**From Azure DevOps:**
- Work item ID, title, type (Bug, Feature, Task, etc.)
- State (New, Active, Resolved, Closed, Done)
- Assignment, dates (created, changed, closed)
- Priority, severity, area path, iteration
- Tags and description

**Metrics Calculated:**
- Total work items count
- Active vs. closed items
- Completion percentage
- Items by type (Bug, Feature, Task)

### Sync Time Expectations

| Project Size | First Sync | Subsequent Syncs |
|--------------|-----------|-----------------|
| Small (< 100 items) | 30 seconds | 15 seconds |
| Medium (100-500 items) | 2-3 minutes | 30 seconds |
| Large (500-2000 items) | 5-10 minutes | 1-2 minutes |
| Extra Large (> 2000 items) | 10-20 minutes | 2-5 minutes |

*Times depend on network speed and ADO server response*

## Running Manual Sync

### Basic Sync

```powershell
cd C:\SCProjects\ADOConnect
venv\Scripts\activate

python main.py --sync
```

**Output:**
```
Starting synchronization...
✓ Sync successful!
  Items synced: 247
```

### Sync with Details

```powershell
# Show extended logging (if implemented)
python main.py --sync --verbose
```

### After Sync: Verify

```powershell
# View summary of synced data
python main.py --summary
```

**Output:**
```
=== Data Summary ===
Total items: 247
Database: ./data/ado_data.db

By State:
  New: 12
  Active: 45
  Resolved: 0
  Closed: 0
  Done: 190

By Type:
  Bug: 23
  Feature: 89
  Task: 135
```

## Scheduling Recurring Syncs

### Method 1: Windows Task Scheduler (Recommended)

#### Automatic Setup

```powershell
cd C:\SCProjects\ADOConnect
python scripts/setup_scheduler.py
```

This script creates:
- Batch file (`scripts/ado_sync.bat`)
- PowerShell script (`scripts/ado_sync.ps1`)
- Detailed Task Scheduler setup instructions

#### Manual Task Scheduler Setup

1. **Open Task Scheduler**: Press `Win + R`, type `taskschd.msc`, press Enter

2. **Create Basic Task**:
   - Right-click "Task Scheduler Library" → "Create Basic Task..."
   - Name: "ADO Connect Sync"
   - Description: "Daily sync of Azure DevOps data to local database"
   - Click "Next"

3. **Set Trigger**:
   - Select "Daily"
   - Start time: 2:00 AM (off-peak hours)
   - Recur every: 1 day
   - Click "Next"

4. **Set Action**:
   - Action: "Start a program"
   - Program/script: `C:\SCProjects\ADOConnect\venv\Scripts\python.exe`
   - Arguments: `main.py --sync --export-csv`
   - Start in: `C:\SCProjects\ADOConnect`
   - Click "Next"

5. **Summary**: Review and click "Finish"

6. **Configure Advanced Settings**:
   - Right-click the new task → "Properties"
   - **General tab**:
     - ☑ "Run with highest privileges"
   - **Conditions tab**:
     - ☐ Uncheck "Start the task only if the computer is on AC power"
   - **Settings tab**:
     - ☑ "Run task as soon as possible if a scheduled start is missed"
     - "If the task fails, retry after: 10 minutes"
   - Click "OK"

#### Verify Task Creation

```powershell
# List the task
Get-ScheduledTask -TaskName "ADO Connect Sync" | Format-List

# Expected output:
# TaskName          : ADO Connect Sync
# State             : Ready
# Enabled           : True
# NextRunTime       : [Tomorrow at 2:00 AM]
```

#### Manual Task Trigger (for testing)

```powershell
# Run task immediately (don't wait for schedule)
Start-ScheduledTask -TaskName "ADO Connect Sync"

# Check task result
Get-ScheduledTaskInfo -TaskName "ADO Connect Sync"

# Expected:
# LastRunTime              : [recent time]
# LastTaskResult           : 0 (success, non-zero = failure)
# NextRunTime              : [next scheduled time]
```

### Method 2: Running Sync in Background

Create and run a continuous background sync:

```python
# File: background_sync.py
import schedule
import time
import logging
from src.sync_manager import SyncManager
from config.settings import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def job():
    """Scheduled sync job"""
    try:
        logger.info("Starting scheduled sync...")
        manager = SyncManager()
        manager.initialize()
        success, count, msg = manager.sync()
        logger.info(f"Sync result: {msg} ({count} items)")
    except Exception as e:
        logger.error(f"Scheduled sync failed: {e}")

# Schedule for every 60 minutes
schedule.every(60).minutes.do(job)

# Run forever
logger.info("Sync scheduler started...")
while True:
    schedule.run_pending()
    time.sleep(30)  # Check schedule every 30 seconds
```

Run with:
```powershell
# Install schedule library if needed
pip install schedule

# Start background scheduler
python background_sync.py
```

### Method 3: Quick Schedule with cron-like alternative

Use Windows built-in `at` command (legacy):

```powershell
# Schedule sync at 2:00 AM daily
at 02:00 /every:M,T,W,Th,F,Sa,Su ^
  C:\SCProjects\ADOConnect\venv\Scripts\python.exe ^
  "C:\SCProjects\ADOConnect\main.py" --sync
```

## Monitoring Sync Operations

### Check Sync History

```powershell
# Interactive: view sync history
python -c "
import sqlite3
conn = sqlite3.connect('./data/ado_data.db')
cursor = conn.cursor()
cursor.execute('SELECT * FROM sync_history ORDER BY sync_date DESC LIMIT 10')
for row in cursor.fetchall():
    print(row)
conn.close()
"
```

**Output columns**: ID, sync_date, status (SUCCESS/FAILED), items_synced, error_message

### Last Successful Sync

```powershell
python -c "
import sqlite3
from datetime import datetime
conn = sqlite3.connect('./data/ado_data.db')
cursor = conn.cursor()
result = cursor.execute(
    'SELECT MAX(sync_date) FROM sync_history WHERE status = \"SUCCESS\"'
).fetchone()
print(f'Last sync: {result[0]}')
conn.close()
"
```

### Sync Statistics

```powershell
python -c "
import sqlite3
conn = sqlite3.connect('./data/ado_data.db')
cursor = conn.cursor()
total = cursor.execute('SELECT COUNT(*) FROM sync_history').fetchone()[0]
success = cursor.execute('SELECT COUNT(*) FROM sync_history WHERE status = \"SUCCESS\"').fetchone()[0]
pct = (success / total * 100) if total > 0 else 0
print(f'Total syncs: {total}')
print(f'Successful: {success}')
print(f'Success rate: {pct:.1f}%')
conn.close()
"
```

## Optimizing Sync Performance

### 1. Network Optimization

**Check connection speed:**
```powershell
# Time a simple API call
Measure-Command {
  python main.py --test-connection
}
```

**Best practice**: Use local network or VPN to ADO

### 2. Disable Unnecessary Exports

Only export when needed:
```powershell
# Sync only (no export)
python main.py --sync

# Sync with export
python main.py --sync && python main.py --export-csv
```

### 3. Batch Processing

The sync already batches API calls, but check:
- Network latency: Add logging to measure API response times
- Database commits: Batched in groups of 100 items

### 4. Monitor SQL Performance

```powershell
# Check database file size
Get-Item ./data/ado_data.db | Select-Object -ExpandProperty Length
# Output: Size in bytes (should grow ~1KB per work item)

# Vacuum database to optimize (not often needed)
python -c "
import sqlite3
conn = sqlite3.connect('./data/ado_data.db')
conn.execute('VACUUM')
conn.close()
print('Database optimized')
"
```

## Handling Sync Failures

### Failure Diagnosis

**Step 1: Check most recent error**
```powershell
python -c "
import sqlite3
conn = sqlite3.connect('./data/ado_data.db')
cursor = conn.cursor()
result = cursor.execute(
    'SELECT sync_date, error_message FROM sync_history WHERE status = \"FAILED\" ORDER BY sync_date DESC LIMIT 1'
).fetchone()
if result:
    print(f'Last error: {result[0]}')
    print(f'Message: {result[1]}')
else:
    print('No failed syncs')
conn.close()
"
```

**Step 2: Most Common Failure Causes**

| Error | Cause | Fix |
|-------|-------|-----|
| "Connection failed/timeout" | Network issue or ADO down | Check internet, ping dev.azure.com |
| "Invalid authentication" | PAT expired or incorrect | Verify PAT in .env, check expiration |
| "Project not found" | Project name wrong | Check ADO_PROJECT spelling |
| "0 items synced" | Project has no items | Create test work item |
| "Database locked" | File in use elsewhere | Close Power BI, Excel |

**Step 3: Retry After Fix**

```powershell
# Test connection first
python main.py --test-connection

# Then try sync
python main.py --sync

# Verify
python main.py --summary
```

### Full Sync Recovery

If database is corrupted:

```powershell
# 1. Back up current database
copy ./data/ado_data.db ./data/ado_data.db.backup

# 2. Delete old database
Remove-Item ./data/ado_data.db

# 3. Run sync (creates fresh database)
python main.py --sync

# 4. Verify
python main.py --summary
```

## Sync Performance Report

Generate a report of sync performance:

```powershell
python -c "
import sqlite3
from collections import Counter

conn = sqlite3.connect('./data/ado_data.db')
cursor = conn.cursor()

# Get sync stats
total = cursor.execute('SELECT COUNT(*) FROM sync_history').fetchone()[0]
success = cursor.execute('SELECT COUNT(*) FROM sync_history WHERE status = \"SUCCESS\"').fetchone()[0]

# Get items synced
items = [row[0] for row in cursor.execute('SELECT items_synced FROM sync_history WHERE status = \"SUCCESS\"').fetchall()]

print('=== Sync Performance Report ===')
print(f'Total syncs: {total}')
print(f'Successful: {success} ({success/total*100:.1f}%)')
if items:
    print(f'Avg items per sync: {sum(items)/len(items):.0f}')
    print(f'Max items in single sync: {max(items)}')
    print(f'Min items in single sync: {min(items)}')

conn.close()
"
```

## Troubleshooting Sync Issues

See `/troubleshooting` skill for detailed troubleshooting guide.

**Quick checks:**
```powershell
# 1. Test connection
python main.py --test-connection

# 2. Check .env
notepad .env

# 3. Validate config
python -c "from config.settings import Config; Config.validate(); print('✓ Config OK')"

# 4. Check database
Get-Item ./data/ado_data.db

# 5. Review sync history
python main.py --summary  # Shows latest data
```

## Related Skills

- **`/ado-setup`**: Initial setup and configuration
- **`/powerbi-export`**: Export synced data for Power BI
- **`/troubleshooting`**: Debug sync issues
- **`@ado-connect`**: Developer modifications

## Documentation Reference

- **GETTING_STARTED.md**: Quick start guide
- **README.md**: Comprehensive reference
- **POWERBI_GUIDE.md**: Dashboard creation after sync
