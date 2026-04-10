# Getting Started with ADO Connect

Complete step-by-step guide to get your Azure DevOps data synced and reporting within 30 minutes.

## 5-Minute Setup

### Step 1: Install Python Dependencies

```powershell
cd C:\SCProjects\ADOConnect

# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

### Step 2: Configure Azure DevOps

#### Get Your Personal Access Token (PAT)

1. Go to: https://dev.azure.com/{your-org}/_usersSettings/tokens
2. Click **New Token**
3. Fill in:
   - **Name**: ADOConnect
   - **Scopes**: Check "Work Items (Read)"
4. Click **Create** and **copy the token immediately**
5. You won't see it again!

#### Create Configuration File

```powershell
# Copy template
copy .env.example .env

# Edit .env with your details
notepad .env
```

Edit the file:
```
ADO_ORGANIZATION=your_org_name
ADO_PROJECT=your_project_name
ADO_PAT=your_pat_token_here
DB_PATH=./data/ado_data.db
SYNC_INTERVAL_MINUTES=60
```

### Step 3: Test Connection

```powershell
python main.py --test-connection
```

Expected output:
```
Testing connection to Azure DevOps...
✓ Connection successful!
```

### Step 4: Run Initial Sync

```powershell
python main.py --sync
```

This will:
- Fetch all work items from your ADO project
- Calculate project metrics (total, completed, etc.)
- Store everything in a local SQLite database at `./data/ado_data.db`

### Step 5: View Your Data

```powershell
python main.py --summary
```

Output example:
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

**✓ Congratulations! Data is synced!**

---

## 10-Minute: Export for Power BI

### Export Your Data

```powershell
python main.py --export-csv
```

This creates CSV files in `./data/exports/`:
- `work_items_YYYYMMDD_HHMMSS.csv`
- `project_metrics_YYYYMMDD_HHMMSS.csv`
- `sync_history_YYYYMMDD_HHMMSS.csv`

### Open Power BI Desktop

1. Launch Power BI Desktop
2. Click **Get Data**
3. Select **Text/CSV**
4. Navigate to `C:\SCProjects\ADOConnect\data\exports\`
5. Select the latest `work_items_*.csv` file
6. Click **Load**

You'll see your work items! 📊

---

## 20-Minute: Create Your First Dashboard

### Create Basic Visualizations

**In Power BI Desktop:**

1. **New Page** - Name it "Dashboard"

2. **Add Card for Total Items**
   - Drag "work_item_id" to Visualizations → Card
   - Shows total count

3. **Add Donut Chart for Completion**
   - Drag field to Legend: "state"
   - Drag field to Values: "work_item_id"
   - Setup filter for "Done" vs others

4. **Add Bar Chart by Type**
   - Horizontal bar chart
   - Axis: "work_item_type"
   - Value: "work_item_id"

5. **Add Filters**
   - Drag "state" to Filters
   - Drag "work_item_type" to Filters
   - Users can now filter the dashboard

### Sample Dashboard Layout

```
┌───────────────────────────────────────────────────────┐
│  PROJECT STATUS DASHBOARD                             │
├───────────────────────────────────────────────────────┤
│                                                       │
│  Filters:  [Work Item Type ▼]  [State ▼]           │
│                                                       │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐          │
│  │ Total    │  │ Completed│  │ In       │          │
│  │ Items    │  │ %        │  │ Progress │          │
│  │ 247      │  │ 77%      │  │ 45       │          │
│  └──────────┘  └──────────┘  └──────────┘          │
│                                                       │
│  ┌──────────────────┐  ┌──────────────────┐        │
│  │ Items by Type    │  │ Status Breakdown │        │
│  │ [Bar Chart]      │  │ [Pie Chart]      │        │
│  │ • Feature: 89    │  │ • Done: 190      │        │
│  │ • Task: 135      │  │ • Active: 45     │        │
│  │ • Bug: 23        │  │ • New: 12        │        │
│  └──────────────────┘  └──────────────────┘        │
│                                                       │
└───────────────────────────────────────────────────────┘
```

### Publish to Power BI Service (Optional)

1. Click **Publish** (top right)
2. Select your workspace
3. Share report URL with your team
4. They can view without Power BI installation!

---

## 30-Minute: Automate Recurring Syncs

### Option A: Windows Task Scheduler (Recommended)

```powershell
# Setup scheduler script
python scripts/setup_scheduler.py
```

This creates:
- Batch file for syncing
- Task Scheduler setup instructions

**Manual Task Setup:**

1. Open **Task Scheduler**
2. Click **Create Basic Task**
3. Name: "ADO Connect Sync"
4. Trigger: Daily at 2:00 AM
5. Action: Run `C:\SCProjects\ADOConnect\venv\Scripts\python.exe main.py --sync`
6. Click Finish

Your data will now sync automatically every night!

### Option B: Scheduled Python Script

Or create a simple Python script to run periodically:

```python
import schedule
import time
from src.sync_manager import SyncManager
from config.settings import Config

def job():
    manager = SyncManager()
    manager.initialize()
    manager.sync()
    print("Sync completed")

schedule.every().day.at("02:00").do(job)

while True:
    schedule.run_pending()
    time.sleep(60)
```

Run this with Python and let it run in the background.

---

## Troubleshooting

### Connection Failed

**Problem:** "Connection test failed"

**Solutions:**
```powershell
# 1. Verify .env file
notepad .env
# Check: organization name, project name, PAT is not empty

# 2. Test each value
# - Go to https://dev.azure.com/{organization}
# - Does the org exist?
# - Go to https://dev.azure.com/{organization}/{project}
# - Does the project exist?

# 3. Verify PAT is valid
# - Check expiration date
# - Ensure it has "Work Items (Read)" scope
# - Create a new one if needed
```

### No Data After Sync

**Problem:** "Synced 0 items"

**Solutions:**
```powershell
# 1. Verify project has work items
# - Go to your ADO project → Work → All
# - See any items? If not, create some first

# 2. Check PAT permissions
# - Recreate PAT with higher scope
# - Try "Scopes: Full access"

# 3. Check internet connection
# - Is dev.azure.com reachable?
# - Try: ping dev.azure.com
```

### Power BI Won't Load CSV

**Problem:** "File is empty or corrupt"

**Solutions:**
```powershell
# 1. Re-export with correct path
python main.py --export-csv --export-dir C:\Temp

# 2. Check file size
# - CSV file should be > 1 KB
# - Open in notepad to verify content

# 3. Reload in Power BI
# - Get Data → same file again
# - Choose "Transform" instead of Load
# - Fix any issues in Power Query Editor
```

### Database Locked Error

**Problem:** "Database is locked"

**Solutions:**
```powershell
# 1. Close Power BI
# - If Power BI has the DB open, release the lock

# 2. Close any CSV editor
# - Excel or other tools might have the DB locked

# 3. Restart the sync
python main.py --sync
```

---

## Project Structure Overview

```
ADOConnect/
│
├── main.py                    # Entry point - use this to run commands
├── quickstart.py              # Interactive setup wizard
├── requirements.txt           # Python dependencies
├── .env.example              # Configuration template (copy to .env)
│
├── README.md                 # Comprehensive documentation
├── GETTING_STARTED.md        # This file
├── POWERBI_GUIDE.md          # Power BI setup guide
│
├── config/
│   ├── settings.py           # Configuration loader
│   └── __init__.py
│
├── src/
│   ├── ado_connector.py      # Azure DevOps API client
│   ├── database.py           # SQLite data management
│   ├── sync_manager.py       # Orchestration
│   ├── powerbi_exporter.py   # Export to Power BI
│   └── __init__.py
│
├── data/
│   ├── ado_data.db           # SQLite database (created by sync)
│   └── exports/              # CSV/JSON exports for Power BI
│
└── scripts/
    ├── setup_scheduler.py    # Schedule recurring syncs
    ├── ado_sync.bat          # Windows batch file for schedules
    └── ado_sync.ps1          # PowerShell version for schedules
```

---

## Common Commands Quick Reference

```powershell
# Setup
python quickstart.py                          # Run interactive setup

# Testing
python main.py --test-connection              # Test ADO connection
python main.py --summary                      # Show current data stats

# Synchronization
python main.py --sync                         # Fetch latest from ADO
python main.py --sync --verbose               # Sync with debug output

# Data Export
python main.py --export-csv                   # Export to CSV
python main.py --export-csv --export-dir C:\MyReports  # Custom location
python main.py --export-json                  # Export to JSON

# Scheduling
python scripts/setup_scheduler.py             # Setup auto-sync
```

---

## Architecture Overview

How your data flows from Azure DevOps to Power BI:

```
┌─────────────────────┐
│  Azure DevOps       │  Your project data in the cloud
│  (Cloud)            │
└──────────┬──────────┘
           │ (REST API + PAT)
           ▼
┌─────────────────────┐
│ ADO Connector       │  Fetches work items & metrics
│ (Python)            │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Sync Manager        │  Orchestrates the sync process
│ (Python)            │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ SQLite Database     │  Local data cache (ado_data.db)
│ 📊                  │  - work_items
│                     │  - project_metrics
└──────────┬──────────┘
           │
      ┌────┴────┐
      ▼         ▼
  ┌────────┐ ┌────────┐
  │  CSV   │ │ JSON   │
  │ Export │ │ Export │
  └────┬───┘ └───┬────┘
       │         │
       └────┬────┘
            ▼
    ┌──────────────┐
    │  Power BI    │  Create dashboards & reports
    │  Desktop     │
    └──────────────┘
```

---

## Next Steps After Setup

1. ✅ Run initial sync
2. ✅ Export to CSV
3. ✅ Create Power BI dashboard
4. ✅ Share with your team
5. ✅ Set up automatic syncs
6. ✅ Create additional reports for your specific needs
7. ✅ Track project metrics over time

---

## Need Help?

### Useful Resources

- **Full docs**: [README.md](README.md)
- **Power BI guide**: [POWERBI_GUIDE.md](POWERBI_GUIDE.md)
- **ADO API docs**: https://docs.microsoft.com/en-us/rest/api/azure/devops/
- **Power BI docs**: https://learn.microsoft.com/en-us/power-bi/

### Common Questions

**Q: Do I need Power BI Pro?**
A: Not for desktop. Only if you want to share online where everyone needs Pro.

**Q: How often should I sync?**
A: Daily is typical. Set to hourly if you need real-time dashboards.

**Q: Can I use other databases?**
A: Yes - modify `database.py` to use PostgreSQL, SQL Server, etc.

**Q: Is my data secure?**
A: Yes - stays on your machine. PAT only talks to your ADO instance.

---

**Last Updated:** April 2026
**Version:** 1.0
**Python:** 3.8+
**Status:** ✅ Ready to use
