---
description: "General guidance for ADO Connect developers. Use when: working on any part of the ADO Connect project, need project conventions, or working with Azure DevOps integration tasks."
---

# ADO Connect Project Guidance

## Project Overview

ADO Connect is a Python tool that syncs Azure DevOps work items and metrics to a local SQLite database for project reporting via Power BI.

**Core Components:**
- `src/ado_connector.py` - Azure DevOps REST API client
- `src/database.py` - SQLite database management
- `src/sync_manager.py` - Orchestration and sync logic
- `src/powerbi_exporter.py` - Export to CSV/JSON for Power BI
- `config/settings.py` - Configuration management
- `main.py` - CLI entry point

## Tech Stack

- **Language**: Python 3.8+
- **Local DB**: SQLite with 3 tables (work_items, project_metrics, sync_history)
- **Cloud API**: Azure DevOps REST API v7.1
- **Reporting**: Power BI (CSV/JSON export)
- **Auth**: Personal Access Token (PAT) with Basic Auth

## Project Conventions

### Python Style

- Follow PEP 8
- Use type hints for all functions
- Docstrings: Use """ triple quotes for all classes and functions
- Exception handling: Catch specific exceptions, log errors
- Imports: Organize stdlib, third-party, then local in that order

### Database Operations

- Use context managers (with statements) for connections
- Always close database connections
- Use INSERT OR REPLACE for upserts
- Include created/last_sync timestamps on all tables
- Maintain referential integrity

### Configuration

- Always validate Config in main entry points: `Config.validate()`
- Use `os.getenv()` with defaults in settings.py
- Store secrets in `.env` file (never commit)
- Document all env vars in `.env.example`

### Testing & Validation

- Test ADO connection: `python main.py --test-connection`
- Verify sync before export: `python main.py --summary`
- Check database integrity after bulk operations
- Log sync operations via `database.log_sync()`

## Common Tasks

### Add New Work Item Field

1. Update `_parse_work_items()` in `ado_connector.py` to extract the field
2. Add column to `work_items` table schema in `database.py`
3. Update migration (or drop/recreate for dev)
4. Test with: `python main.py --sync` then `python main.py --summary`

### Modify Export Format

1. Update `powerbi_exporter.py` methods
2. Add tests: `python main.py --export-csv --export-dir ./test_export`
3. Verify CSV files open in Power BI Desktop

### Add New ADO Metric

1. Calculate in `calculate_project_metrics()` in `ado_connector.py`
2. Add to `project_metrics` table schema
3. Insert via `insert_project_metrics()` in `database.py`
4. Export and verify in Power BI

### Filter Work Items by Team

1. Set `ADO_TEAM=TeamName` in `.env` (matches Area Path in ADO)
2. WIQL query automatically adds: `AND [System.AreaPath] UNDER 'ProjectName\\TeamName'`
3. Only items under that team path are synced
4. Leave ADO_TEAM empty to sync all teams
5. Test: `python main.py --sync` then `python main.py --summary`

### Debug Issues

- Check `.env` configuration first
- Review logs in `sync_history` table
- Check last sync date: `SELECT MAX(sync_date) FROM sync_history`
- Test connection: `python main.py --test-connection`
- Export sample and inspect CSV files

## Key Patterns

### API Calls

```python
# Always use try/except for external API calls
try:
    response = requests.post(url, headers=self.headers, json=payload)
    response.raise_for_status()
    return response.json()
except requests.exceptions.RequestException as e:
    logger.error(f"API error: {e}")
    raise
```

### Database Operations

```python
# Always use context managers
conn = sqlite3.connect(self.db_path)
try:
    cursor = conn.cursor()
    # operations
    conn.commit()
finally:
    conn.close()
```

### Configuration Access

```python
# Always import and validate
from config.settings import Config

Config.validate()  # Raises ValueError if missing
db_path = Config.DB_PATH
org = Config.ADO_ORGANIZATION
```

## Directory Structure

```
ADOConnect/
├── .github/                          # GitHub customizations
│   ├── agents/
│   │   └── ado-connect.agent.md     # Custom ADO agent
│   └── skills/                       # Specialized workflows
│       ├── ado-setup/
│       ├── ado-sync/
│       ├── powerbi-export/
│       └── troubleshooting/
├── config/
│   ├── __init__.py
│   └── settings.py                   # Configuration loader
├── src/
│   ├── __init__.py
│   ├── ado_connector.py              # Azure DevOps API
│   ├── database.py                   # SQLite management
│   ├── sync_manager.py               # Orchestration
│   └── powerbi_exporter.py           # Power BI export
├── data/
│   ├── ado_data.db                   # SQLite database
│   └── exports/                      # CSV/JSON files
├── scripts/
│   ├── setup_scheduler.py            # Task scheduling
│   ├── ado_sync.bat                  # Windows batch
│   └── ado_sync.ps1                  # PowerShell script
├── main.py                           # CLI entry point
├── quickstart.py                     # Interactive setup
├── requirements.txt                  # Dependencies
├── .env.example                      # Config template
├── README.md                         # Full documentation
├── GETTING_STARTED.md                # Setup guide
└── POWERBI_GUIDE.md                  # Reporting guide
```

## Tips for Contributors

1. **Use the skills for complex workflows** - `/ado-setup`, `/ado-sync`, `/powerbi-export`, `/troubleshooting`
2. **Use the agent for context** - `@ado-connect` when working on multiple changes
3. **Always test locally** before making changes
4. **Check GETTING_STARTED.md** for user-facing features
5. **Check README.md** for comprehensive reference
6. **Check POWERBI_GUIDE.md** for reporting workflows

## Quick Commands Reference

```bash
# Development
python -m venv venv          # Create virtual environment
venv\Scripts\activate        # Activate (Windows)
pip install -r requirements.txt

# Testing
python main.py --test-connection     # Test ADO connection
python main.py --summary             # Show data summary

# Operations
python main.py --sync                # Fetch from ADO
python main.py --export-csv          # Export for Power BI
python main.py --export-json         # Export as JSON

# Scheduling
python scripts/setup_scheduler.py    # Setup auto-sync
```

## Performance Considerations

- **Sync Time**: First sync can take 5-10 min for large projects
- **Database Size**: SQLite handles 100k+ work items efficiently
- **Network**: Use local network or VPN to ADO
- **Refresh Frequency**: Default 60 min recommended

## Security Notes

- PAT tokens: Treat like passwords, rotate periodically
- Database file: Contains work item data, secure like any sensitive file
- .env file: NEVER commit to git (included in .gitignore)
- Export files: May contain sensitive work item data
