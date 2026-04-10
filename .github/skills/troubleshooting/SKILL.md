---
name: "troubleshooting"
description: "Troubleshooting and debugging workflow for ADO Connect issues. Use when: diagnosing sync failures, resolving connection problems, fixing database errors, debugging export issues, or investigating performance problems. Comprehensive diagnostic and fix guide."
---

# ADO Connect Troubleshooting Skill

Complete guide for diagnosing and resolving common ADO Connect issues.

## When to Use This Skill

- ADO connection fails
- Sync reports 0 items or errors
- Power BI export files are empty
- Database is locked or corrupted
- Sync is unusually slow
- Task Scheduler jobs fail silently
- Need to recover from failures

## Diagnosis Flowchart

```
Issue occurs
    ↓
[Test Connection] → Fails?
    ↓ No                 Yes → Fix connection (Section A)
[Check Sync Status]     
    ↓
[Check Database]
    ↓
Check export files
    ↓
[Monitor Performance]
OR
[Specific Issue] → (Jump to relevant section)
```

## Quick Diagnosis Checklist

Run this in sequence:

```powershell
# 1. Check Python
python --version

# 2. Check dependencies
pip list | findstr "requests dotenv"

# 3. Verify config file exists
Test-Path .env

# 4. Test ADO connection
python main.py --test-connection

# 5. Check database exists
Test-Path ./data/ado_data.db

# 6. View data summary
python main.py --summary

# 7. Check sync history
python -c "import sqlite3; conn = sqlite3.connect('./data/ado_data.db'); print([row for row in conn.execute('SELECT * FROM sync_history ORDER BY sync_date DESC LIMIT 3').fetchall()]); conn.close()"
```

If any step fails, jump to that section below.

---

## Section A: Connection Issues

### Issue: "Connection failed" or "Connection timeout"

**Symptoms:**
- `python main.py --test-connection` fails
- Error: "Connection refused" or "timeout"
- Network appears unreachable

**Root Causes:**
1. Network connectivity problem
2. ADO server down
3. PAT token expired
4. Wrong organization name
5. Firewall blocking

**Diagnosis:**

```powershell
# 1. Test basic network connectivity
ping dev.azure.com
# Expected: Replies from dev.azure.com (pings successful)
# If: "Request timed out" → Network issue

# 2. Check if organization URL is accessible
$url = "https://dev.azure.com/{YOUR_ORG}"
Invoke-WebRequest -Uri $url -UseBasicParsing
# Expected: Status 200 (page loads)

# 3. Verify .env file
notepad .env
# Check: ADO_ORGANIZATION is not empty
# Check: ADO_PROJECT is not empty
# Check: ADO_PAT is not empty (and not truncated)

# 4. Validate configuration
python -c "from config.settings import Config; Config.validate(); print('✓ Config valid')"
```

**Fixes:**

| Problem | Solution |
|---------|----------|
| Network timeout | Check internet connection, try VPN, check if dev.azure.com is accessible |
| Invalid organization | Go to dev.azure.com, find organization name in URL, update .env |
| PAT expired | Visit https://dev.azure.com/_usersSettings/tokens, create new token, update .env |
| PAT incorrect | Verify entire token copied (no truncation), check scopes include "Work Items (Read)" |
| Firewall blocking | Add dev.azure.com to firewall allowlist or try from different network |

**Recovery:**

```powershell
# 1. Edit configuration
notepad .env

# 2. Verify values (visit https://dev.azure.com/{org} to confirm)
# ADO_ORGANIZATION=correct_org
# ADO_PROJECT=correct_project
# ADO_PAT=full_token_here

# 3. Save and test
python main.py --test-connection

# 4. If still fails
# Go to https://dev.azure.com/_usersSettings/tokens
# Delete old token
# Create new token with "Full access" scope
# Update .env with new token
# Retry: python main.py --test-connection
```

---

## Section B: Sync Issues

### Issue: "Sync reports 0 items synced"

**Symptoms:**
- Sync completes but shows: `Items synced: 0`
- No work items in database
- Summary shows empty tables

**Root Causes:**
1. Project has no work items created
2. PAT lacks required permissions
3. Project name is incorrect
4. Work items exist but WIQL query filters them out

**Diagnosis:**

```powershell
# 1. Verify project has items
# Go to: https://dev.azure.com/{ORG}/{PROJECT}/_workitems
# Do you see work items listed?

# 2. Check if created recently
# Items > 2 days old should sync fine
# New items might have indexing delay

# 3. Verify project name is exact
# Check: https://dev.azure.com/{ORG}
# List projects on left sidebar
# Compare with ADO_PROJECT in .env (case matters)

# 4. Test with specific queries
python -c "
from src.ado_connector import ADOConnector
from config.settings import Config
Config.validate()
ado = ADOConnector(Config.ADO_ORGANIZATION, Config.ADO_PROJECT, Config.ADO_PAT)
items = ado.get_work_items()
print(f'Items found: {len(items)}')
print(f'First few: {items[:2]}')
"
```

**Fixes:**

| Problem | Solution |
|---------|----------|
| No work items | Create test item: Go to project → New Work Item → Task → Add title → Save |
| Wrong project | Update ADO_PROJECT in .env to exact project name |
| Permissions | Create new PAT with "Full access" instead of limited scope |
| Slow indexing | Wait 5 minutes, try sync again |

**Recovery:**

```powershell
# 1. Create test work item
# - Go to https://dev.azure.com/{org}/{project}
# - Click "+ New item"
# - Select "Task"
# - Title: "Test Item from ADO Connect"
# - Click "Save"

# 2. Wait 30 seconds for indexing

# 3. Try sync
python main.py --sync

# 4. Verify
python main.py --summary
```

### Issue: "Sync fails with error message"

**Symptoms:**
- Sync ends with error
- Status in sync_history shows "FAILED"
- Error message in sync_history table

**Root Causes:**
- Specific API error from Azure DevOps
- Database corruption
- Network interruption mid-sync
- Out of disk space

**Diagnosis:**

```powershell
# 1. Review last error
python -c "
import sqlite3
conn = sqlite3.connect('./data/ado_data.db')
result = conn.execute('SELECT sync_date, status, error_message FROM sync_history ORDER BY sync_date DESC LIMIT 1').fetchone()
print(f'Last sync: {result[0]}')
print(f'Status: {result[1]}')
print(f'Error: {result[2]}')
conn.close()
"

# 2. Check disk space
Get-Volume | Select-Object DriveLetter, SizeRemaining

# 3. Try manual sync with verbose output
python main.py --sync
# Look for error message printed to console
```

**Fixes:**

| Error | Fix |
|-------|-----|
| "Database is locked" | Close Power BI, close Explorer showing .db file, retry sync |
| "Work Items (Read) scope not granted" | Create new PAT with "Full access" scope |
| "Project with name X does not exist" | Verify ADO_PROJECT spelling, check project exists in ADO |
| "Invalid Personal Access Token" | PAT expired or invalid, create new token |
| "Disk full" | Free up disk space, retry sync |
| "Connection reset by peer" | Network interruption, retry sync |

**Recovery:**

```powershell
# 1. Stop any running operations
# Close Power BI, Excel, any file browsers

# 2. Check database is not locked
# Close any tools accessing ./data/ado_data.db

# 3. Retry sync
python main.py --sync

# 4. If still fails, reset database
# WARNING: This deletes all data!
Remove-Item ./data/ado_data.db
python main.py --sync
# This creates fresh database

# 5. Verify
python main.py --summary
```

---

## Section C: Database Issues

### Issue: "Database is locked" or "database disk image is malformed"

**Symptoms:**
- Operations fail with "database is locked"
- Or: "database disk image is malformed"
- Sync won't complete

**Root Causes:**
1. Another process has database open (Power BI, file explorer, etc.)
2. Database file is corrupted
3. Interrupted operation left lock file

**Diagnosis:**

```powershell
# 1. Check database file exists
Test-Path ./data/ado_data.db
Get-Item ./data/ado_data.db | Select-Object -ExpandProperty Length
# Should be > 1000 bytes

# 2. Check for lock file
Test-Path ./data/ado_data.db-shm
Test-Path ./data/ado_data.db-wal

# 3. Test database integrity
python -c "
import sqlite3
try:
    conn = sqlite3.connect('./data/ado_data.db')
    conn.execute('SELECT COUNT(*) FROM work_items')
    print('✓ Database OK')
    conn.close()
except Exception as e:
    print(f'✗ Database error: {e}')
"

# 4. Check what has the file open (Windows)
# Open Resource Monitor → Handles → Search: ado_data.db
# Or use: Get-Process | Where-Object {$_.Handles -gt 1000}
```

**Fixes:**

```powershell
# Fix 1: Close files and processes
# 1. Close Power BI Desktop
# 2. Close any file explorer showing ./data/
# 3. Close spreadsheet applications
# 4. Retry sync: python main.py --sync

# Fix 2: Remove lock files
# If still locked:
Remove-Item ./data/ado_data.db-shm -ErrorAction SilentlyContinue
Remove-Item ./data/ado_data.db-wal -ErrorAction SilentlyContinue
python main.py --sync

# Fix 3: Database recovery
# If corrupted (use with caution):
Remove-Item ./data/ado_data.db
# This deletes existing data - back up first!
python main.py --sync  # Creates fresh database

# Fix 4: Vacuum optimize
python -c "
import sqlite3
conn = sqlite3.connect('./data/ado_data.db')
print('Optimizing database...')
conn.execute('VACUUM')
print('✓ Done')
conn.close()
"
```

### Issue: "Database grows very large"

**Symptoms:**
- `./data/ado_data.db` is 100MB+ in size
- Disk space getting low
- Queries are slow

**Root Causes:**
1. Duplicate data entries
2. Unused data accumulation
3. No maintenance/cleanup

**Fixes:**

```powershell
# 1. Check database size
Get-Item ./data/ado_data.db | Select-Object -ExpandProperty Length
# Size in bytes - compare to expectations

# 2. Vacuum optimize
python -c "
import sqlite3
conn = sqlite3.connect('./data/ado_data.db')
print('Before VACUUM:')
size_before = conn.execute('SELECT page_count * page_size FROM pragma_page_count(), pragma_page_size()').fetchone()[0]
print(f'  Size: {size_before / 1024 / 1024:.1f} MB')
conn.execute('VACUUM')
print('After VACUUM:')
size_after = conn.execute('SELECT page_count * page_size FROM pragma_page_count(), pragma_page_size()').fetchone()[0]
print(f'  Size: {size_after / 1024 / 1024:.1f} MB')
conn.close()
"

# 3. Check for duplicates (should not happen)
python -c "
import sqlite3
conn = sqlite3.connect('./data/ado_data.db')
dupes = conn.execute('''
  SELECT work_item_id, COUNT(*) as cnt 
  FROM work_items 
  GROUP BY work_item_id 
  HAVING cnt > 1
''').fetchall()
if dupes:
    print(f'Found {len(dupes)} duplicate work items!')
    # Recommend reset
else:
    print('✓ No duplicates')
conn.close()
"

# 4. Delete old history (keep last 30 days)
python -c "
import sqlite3
from datetime import datetime, timedelta
conn = sqlite3.connect('./data/ado_data.db')
cutoff = (datetime.now() - timedelta(days=30)).isoformat()
deleted = conn.execute('''
  DELETE FROM sync_history 
  WHERE sync_date < ?
''', (cutoff,))
print(f'Deleted {deleted.rowcount} old sync records')
conn.commit()
conn.close()
"
```

---

## Section D: Export Issues

### Issue: "Exported CSV is empty or very small"

**Symptoms:**
- CSV file created but has no data (< 1 KB)
- Power BI shows "No data"
- Only headers visible in CSV

**Root Causes:**
1. Sync hasn't run yet
2. No work items in database
3. Export function failed silently
4. File permissions issue

**Diagnosis:**

```powershell
# 1. Check database has data
python -c "
import sqlite3
conn = sqlite3.connect('./data/ado_data.db')
count = conn.execute('SELECT COUNT(*) FROM work_items').fetchone()[0]
print(f'Work items in DB: {count}')
conn.close()
"

# 2. Check latest sync status
python main.py --summary

# 3. Verify export files
Get-Item ./data/exports/*.csv | Select-Object Name, Length

# 4. Check file permissions
(Get-Item ./data/ado_data.db).Access
```

**Fixes:**

```powershell
# Fix 1: Run sync first
python main.py --sync
python main.py --summary  # Verify has items

# Fix 2: Export again
python main.py --export-csv

# Fix 3: Check export file
Get-Item ./data/exports/work_items_*.csv | Select-Object -First 1 -ExpandProperty FullName
notepad [path_from_above]
# Should see data rows

# Fix 4: Custom export with debugging
python -c "
from src.powerbi_exporter import PowerBIExporter
from config.settings import Config
exp = PowerBIExporter(Config.DB_PATH)
print('Exporting to CSV...')
paths = exp.export_to_csv()
print('Files created:')
for name, path in paths.items():
    size = __import__('os').path.getsize(path)
    print(f'  {name}: {path} ({size} bytes)')
"
```

### Issue: "Power BI can't open exported CSV"

**Symptoms:**
- Power BI shows encoding error
- Columns misaligned
- Data appears corrupted

**Root Causes:**
1. File encoding issues (UTF-8 vs others)
2. Special characters in data
3. Line ending differences (Windows vs Unix)
4. File is being written to while loading

**Fixes:**

```powershell
# Fix 1: Close file before opening in Power BI
# - Ensure export completed
# - Close CSV in any editors
# - Wait 5 seconds
# - Open in Power BI

# Fix 2: Re-export with clean copy
python main.py --export-csv
# Wait for completion
python -c "
import os
import time
files = sorted([f for f in os.listdir('./data/exports/') if 'work_items' in f], reverse=True)
if files:
    newest = f'./data/exports/{files[0]}'
    size = os.path.getsize(newest)
    print(f'Latest file: {newest}')
    print(f'Size: {size} bytes')
    print(f'Ready: {\"Yes\" if size > 1000 else \"No (empty)\"}')
"

# Fix 3: Force UTF-8 encoding
python -c "
import csv
import sqlite3
from config.settings import Config

conn = sqlite3.connect(Config.DB_PATH)
cursor = conn.cursor()
rows = cursor.execute('SELECT * FROM work_items').fetchall()
headers = [d[0] for d in cursor.description]

with open('./data/exports/work_items_manual.csv', 'w', encoding='utf-8-sig', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(headers)
    writer.writerows(rows)

print(f'✓ Created work_items_manual.csv with UTF-8 encoding')
conn.close()
"

# Fix 4: Open in Excel first, save as xlsx, then use xlsx in Power BI
# Excel handles encoding better than Power BI's CSV parser
```

---

## Section E: Performance Issues

### Issue: "Sync is very slow"

**Symptoms:**
- Sync takes 20+ minutes
- CPU/network seems idle during sync
- Previously was fast, now slow

**Root Causes:**
1. Large number of work items
2. Slow network/ADO server response
3. Database getting large
4. System resource constraints

**Diagnosis:**

```powershell
# 1. Check work item count trend
python -c "
import sqlite3
conn = sqlite3.connect('./data/ado_data.db')
count = conn.execute('SELECT COUNT(*) FROM work_items').fetchone()[0]
print(f'Current work items: {count}')
# Large counts (10k+) naturally take longer
conn.close()
"

# 2. Measure sync time
Measure-Command { python main.py --sync }

# 3. Check system resources
Get-Process | Where-Object {$_.ProcessName -eq 'python'} | Select-Object ProcessName, Handles, WorkingSet

# 4. Check network speed
Measure-Command { Invoke-WebRequest https://dev.azure.com -UseBasicParsing }
# Should complete in < 5 seconds
```

**Optimization:**

```powershell
# Fix 1: Vacuum database
python -c "
import sqlite3
print('Optimizing database...')
conn = sqlite3.connect('./data/ado_data.db')
conn.execute('VACUUM')
conn.close()
print('✓ Done')
"

# Fix 2: Increase timeouts (if hitting network limits)
# Edit src/ado_connector.py
# Add: timeout=30 to requests.post() and requests.get()

# Fix 3: Run during off-peak hours
# Schedule syncs at 2 AM instead of business hours
# Edit Task Scheduler task or background_sync.py

# Fix 4: Clear old data
python -c "
import sqlite3
from datetime import datetime, timedelta

conn = sqlite3.connect('./data/ado_data.db')

# Keep last 6 months only
cutoff = (datetime.now() - timedelta(days=180)).isoformat()

# Optional: Delete older sync history
conn.execute('DELETE FROM sync_history WHERE sync_date < ?', (cutoff,))
deleted = conn.rowcount
print(f'Deleted {deleted} old sync records')

conn.commit()
conn.close()
"

# Fix 5: Run sync in background (doesn't block system)
python scripts/ado_sync.bat
# Or start as service if implementing that
```

---

## Section F: Specific Error Messages

### "urllib3.exceptions.MaxRetryError: HTTPConnectionPool"

**Cause**: Network timeout or connectivity issue

**Fix**:
```powershell
# 1. Check DNS
nslookup dev.azure.com

# 2. Check connection
ping dev.azure.com

# 3. Increase timeout (edit src/ado_connector.py)
# Change: response = requests.post(url, headers=self.headers, json=payload)
# To: response = requests.post(url, headers=self.headers, json=payload, timeout=60)

# 4. Try sync again
python main.py --sync
```

### "InsecureRequestWarning"

**Cause**: SSL certificate verification warning (usually harmless)

**Fix**:
```python
# In src/ado_connector.py, add near top:
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
```

### "No module named 'requests'"

**Cause**: Package not installed

**Fix**:
```powershell
pip install -r requirements.txt
# Or specifically:
pip install requests==2.31.0
```

---

## Emergency Recovery Procedures

### Procedure: Full Reset

**Use only if database is severely corrupted:**

```powershell
# 1. Back up current database
if (Test-Path ./data/ado_data.db) {
    Copy-Item ./data/ado_data.db ./ado_data.db.backup
    Write-Host "Backup created: ./ado_data.db.backup"
}

# 2. Delete database
Remove-Item ./data/ado_data.db
Remove-Item ./data/ado_data.db-shm -ErrorAction SilentlyContinue
Remove-Item ./data/ado_data.db-wal -ErrorAction SilentlyContinue

# 3. Recreate from scratch
python main.py --sync

# 4. Verify
python main.py --summary
```

### Procedure: Restore from Backup

```powershell
# 1. Check backup exists
Test-Path ./ado_data.db.backup

# 2. Restore if current is corrupted
Remove-Item ./data/ado_data.db
Copy-Item ./ado_data.db.backup ./data/ado_data.db

# 3. Verify
python main.py --summary
```

---

## Getting Help

**If none of these steps work:**

1. **Collect diagnostic info:**
```powershell
# Create diagnostic report
Write-Host "=== ADO Connect Diagnostic Report ===" | Out-File diagnostic.txt
Write-Host "Python: $(python --version)" | Out-File diagnostic.txt -Append
Write-Host "Database size: $(if (Test-Path ./data/ado_data.db) { (Get-Item ./data/ado_data.db).Length } else { 'N/A' })" | Out-File diagnostic.txt -Append
Write-Host "Last sync:" | Out-File diagnostic.txt -Append
python -c "import sqlite3; conn = sqlite3.connect('./data/ado_data.db'); print(conn.execute('SELECT * FROM sync_history ORDER BY sync_date DESC LIMIT 1').fetchone()); conn.close()" | Out-File diagnostic.txt -Append
```

2. **Review logs:**
   - Check sync_history table for error messages
   - Look at console output from `python main.py --sync`
   - Check Windows Event Viewer if Task Scheduler job fails

3. **Try alternate approaches:**
   - Export as JSON instead of CSV
   - Use direct SQLite connection instead of CSV
   - Run sync in different time window

---

## Related Skills

- **`/ado-setup`**: Reconfigure from scratch
- **`/ado-sync`**: Understanding sync workflow
- **`/powerbi-export`**: Export-related troubleshooting
- **`@ado-connect`**: Code-level debugging

## Documentation

- **README.md**: Reference for all features
- **GETTING_STARTED.md**: Setup troubleshooting
- **copilot-instructions.md**: Project conventions
