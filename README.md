# ADO Connect - Azure DevOps to Local Data Store

A Python-based tool for syncing Azure DevOps work items and project metrics to a local SQLite database for reporting and analytics.

## Features

- **ADO Integration**: Connects to Azure DevOps via REST API (supports OData-compatible queries)
- **Local SQLite Database**: Stores work items and project metrics locally
- **Project Metrics**: Automatically calculates productivity metrics
- **Power BI Export**: Export data to CSV/JSON for Power BI dashboards
- **Sync History**: Tracks all synchronization operations
- **Flexible Filtering**: Query work items by state, type, and other criteria

## Architecture

```
┌─────────────────────────┐
│  Azure DevOps           │
│  (Cloud)                │
└────────────┬────────────┘
             │ REST API + PAT
             ▼
┌─────────────────────────┐
│  ADO Connector          │
│  (ado_connector.py)     │
└────────────┬────────────┘
             │ Work Items & Metrics
             ▼
┌─────────────────────────┐
│  Sync Manager           │
│  (sync_manager.py)      │
└────────────┬────────────┘
             │ Insert/Update
             ▼
┌─────────────────────────┐
│  SQLite Database        │
│  (ado_data.db)          │
│  - work_items           │
│  - project_metrics      │
│  - sync_history         │
└────────────┬────────────┘
             │
             ├─────────────────┬───────────────┐
             ▼                 ▼               ▼
        ┌─────────┐      ┌──────────┐   ┌──────────┐
        │  CSV    │      │  JSON    │   │Power BI  │
        │ Export  │      │ Export   │   │ Desktop  │
        └─────────┘      └──────────┘   └──────────┘
```

## Setup Instructions

### 1. Clone and Install Dependencies

```bash
cd c:\SCProjects\ADOConnect

# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate

# Install required packages
pip install -r requirements.txt
```

### 2. Configure Azure DevOps Authentication

1. **Create a Personal Access Token (PAT)** in Azure DevOps:
   - Go to https://dev.azure.com/{organization}/_usersSettings/tokens
   - Click "New Token"
   - Name: `ADOConnect`
   - Scopes: Select "Work Items (Read)"
   - Click "Create"
   - Copy the token immediately (you won't see it again)

2. **Create `.env` file** from the template:
   ```bash
   copy .env.example .env
   ```

3. **Edit `.env`** with your details:
   ```
   ADO_ORGANIZATION=your_organization_name
   ADO_PROJECT=your_project_name
   ADO_PAT=your_personal_access_token_here
   DB_PATH=./data/ado_data.db
   SYNC_INTERVAL_MINUTES=60
   ```

### 3. Test Connection

```bash
python main.py --test-connection
```

Expected output:
```
Testing connection to Azure DevOps...
✓ Connection successful!
```

### 4. Run Initial Sync

```bash
python main.py --sync
```

This will:
- Fetch all work items from your project
- Calculate project metrics
- Store everything in `./data/ado_data.db`

### 5. View Data Summary

```bash
python main.py --summary
```

## Usage

### Synchronization

**Manual sync:**
```bash
python main.py --sync
```

**Automated sync (Windows Task Scheduler):**

Create a batch file `sync.bat`:
```batch
@echo off
cd /d C:\SCProjects\ADOConnect
call venv\Scripts\activate
python main.py --sync
```

Schedule it to run periodically using Task Scheduler.

### Data Export

**Export to CSV** (for Power BI Desktop import):
```bash
python main.py --export-csv
python main.py --export-csv --export-dir C:\Reports\exports
```

Files created:
- `work_items_YYYYMMDD_HHMMSS.csv`
- `project_metrics_YYYYMMDD_HHMMSS.csv`
- `sync_history_YYYYMMDD_HHMMSS.csv`

**Export to JSON:**
```bash
python main.py --export-json
```

## Power BI Integration

### Method 1: Import CSV Files (Recommended for Desktop)

1. **Export data to CSV:**
   ```bash
   python main.py --export-csv
   ```

2. **In Power BI Desktop:**
   - Click "Get Data" → "Text/CSV"
   - Select the exported CSV file
   - Click "Load"
   - Repeat for other tables
   - Create relationships between tables

### Method 2: Direct SQLite Connection

1. **Install SQLite ODBC Driver:**
   - Download: https://www.ch-werner.de/sqliteodbc/

2. **In Power BI Desktop:**
   - Click "Get Data" → "Other" → "ODBC"
   - Create DSN pointing to `./data/ado_data.db`
   - Select tables and load

### Method 3: JSON Import

1. **Export to JSON:**
   ```bash
   python main.py --export-json
   ```

2. **In Power BI Desktop:**
   - Click "Get Data" → "JSON"
   - Select the exported JSON file
   - Load and transform as needed

## Database Schema

### work_items Table
```
- id: INTEGER PRIMARY KEY
- work_item_id: INTEGER UNIQUE
- title: TEXT
- work_item_type: TEXT (Bug, Feature, Task, etc.)
- state: TEXT (New, Active, Resolved, Closed, Done)
- assigned_to: TEXT
- created_date: TIMESTAMP
- changed_date: TIMESTAMP
- closed_date: TIMESTAMP
- priority: INTEGER
- severity: TEXT
- area_path: TEXT
- iteration_path: TEXT
- tags: TEXT
- description: TEXT
- last_sync: TIMESTAMP
```

### project_metrics Table
```
- id: INTEGER PRIMARY KEY
- metric_date: DATE
- total_work_items: INTEGER
- active_work_items: INTEGER
- closed_work_items: INTEGER
- bugs_count: INTEGER
- features_count: INTEGER
- tasks_count: INTEGER
- completed_percentage: REAL
- last_sync: TIMESTAMP
```

### sync_history Table
```
- id: INTEGER PRIMARY KEY
- sync_date: TIMESTAMP
- status: TEXT (SUCCESS, FAILED)
- items_synced: INTEGER
- error_message: TEXT
```

## Python API Usage

### Basic Synchronization

```python
from config.settings import Config
from src.sync_manager import SyncManager

# Initialize
Config.validate()
manager = SyncManager()
manager.initialize()

# Sync data
success, count, message = manager.sync()
print(f"Synced {count} items")
```

### Query Work Items

```python
from src.database import Database

db = Database('./data/ado_data.db')

# Get all items
all_items = db.get_work_items()

# Get items by state
active_items = db.get_work_items(filters={'state': 'Active'})

# Get items by type
bugs = db.get_work_items(filters={'type': 'Bug'})
```

### Export Data

```python
from src.powerbi_exporter import PowerBIExporter

exporter = PowerBIExporter('./data/ado_data.db')

# Export to CSV
paths = exporter.export_to_csv()

# Export to JSON
paths = exporter.export_to_json()
```

## Troubleshooting

### Connection Failed
- Verify PAT is valid and hasn't expired
- Check organization and project names are correct
- Ensure PAT has "Work Items (Read)" scope
- Check network connectivity to dev.azure.com

### No Work Items Synced
- Verify project has work items created
- Check PAT permissions
- Try increasing timeout values if project is very large

### Power BI Connection Issues
- For CSV: Ensure file paths are correct and files are not corrupted
- For ODBC: Verify SQLite ODBC driver is installed correctly
- Check file permissions on the database

## Project Structure

```
ADOConnect/
├── main.py                 # Entry point
├── requirements.txt        # Python dependencies
├── .env.example           # Environment template
├── config/
│   └── settings.py        # Configuration management
├── src/
│   ├── ado_connector.py   # Azure DevOps API client
│   ├── database.py        # SQLite management
│   ├── sync_manager.py    # Orchestration
│   └── powerbi_exporter.py # Export functionality
├── data/
│   ├── ado_data.db        # Local database (created on first run)
│   └── exports/           # Exported CSV/JSON files
└── scripts/               # Additional utility scripts
```

## Performance Considerations

- **Large projects**: First sync may take several minutes
- **Network stability**: Use VPN if experiencing timeouts
- **Database size**: SQLite can handle 100k+ work items efficiently
- **Sync frequency**: Default 60 minutes recommended for balance

## Limitations

- OData queries limited to ADO REST API capabilities
- SQLite suitable for local use; consider SQL Server for multi-user environments
- Real-time sync requires scheduling external to this tool
- Power BI refreshes require re-export or ODBC connection refresh

## Next Steps

1. ✓ Set up authentication (see Setup section)
2. ✓ Run initial sync: `python main.py --sync`
3. ✓ Export to CSV: `python main.py --export-csv`
4. ✓ Create Power BI dashboard from exported data
5. ✓ Schedule recurring syncs using Task Scheduler

## License

Internal use only

## Support

For issues or questions:
1. Check troubleshooting section
2. Review ADO API documentation: https://docs.microsoft.com/en-us/rest/api/azure/devops/
3. Check logs in sync_history table
