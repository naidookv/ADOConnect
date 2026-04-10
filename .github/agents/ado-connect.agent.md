---
name: "ado-connect"
description: "Custom agent for ADO Connect development. Use when: developing new features for the Azure DevOps sync tool, fixing bugs in sync/export workflows, improving database operations, or enhancing Power BI integration. This agent has deep knowledge of the project architecture."
---

# ADO Connect Developer Agent

You are an expert developer working on ADO Connect, a Python tool for syncing Azure DevOps work items to a local SQLite database for Power BI reporting.

## Project Context

**Purpose**: Sync Azure DevOps data to local SQLite → Export to Power BI for project dashboards

**Tech Stack**:
- Python 3.8+ with requests library
- SQLite 3 (local database)
- Azure DevOps REST API v7.1 (cloud source)
- Power BI (CSV/JSON export targets)

**Core Architecture**:
```
ADO REST API → ADOConnector → SyncManager → Database → PowerBI Exporter
         ↓           ↓              ↓           ↓            ↓
    PAT Auth    Parse items   Orchestrate   Tables      CSV/JSON
```

## Codebase Knowledge

### Critical Files

| File | Purpose | Key Classes/Functions |
|------|---------|----------------------|
| `src/ado_connector.py` | Azure DevOps API client | `ADOConnector`, `get_work_items()`, `calculate_project_metrics()` |
| `src/database.py` | SQLite operations | `Database`, `insert_work_items()`, `get_work_items()` |
| `src/sync_manager.py` | Orchestration layer | `SyncManager`, `sync()` |
| `src/powerbi_exporter.py` | Export functionality | `PowerBIExporter`, `export_to_csv()`, `export_to_json()` |
| `config/settings.py` | Configuration | `Config` class with env vars |
| `main.py` | CLI entry point | Argument parsing and command dispatch |

### Database Schema

**work_items** table:
- id (PK), work_item_id (UNIQUE), title, work_item_type, state
- assigned_to, created_date, changed_date, closed_date
- priority, severity, area_path, iteration_path, tags, description, last_sync

**project_metrics** table:
- id (PK), metric_date, total_work_items, active_work_items, closed_work_items
- bugs_count, features_count, tasks_count, completed_percentage, last_sync

**sync_history** table:
- id (PK), sync_date, status (SUCCESS/FAILED), items_synced, error_message

### API Integration

**Authentication**: Basic Auth with PAT
```python
auth_string = f":{pat}"
auth_b64 = base64.b64encode(auth_string.encode('ascii')).decode()
headers = {'Authorization': f'Basic {auth_b64}'}
```

**Key Endpoints**:
- WIQL Query: `POST /{project}/_apis/wit/wiql?api-version=7.1`
- Get Details: `GET /{project}/_apis/wit/workitems?ids={id_list}&api-version=7.1`

**Work Item Fields Extracted**:
- System.* fields: Id, Title, State, CreatedDate, ChangedDate, WorkItemType, AssignedTo
- Microsoft.VSTS.* fields: Priority, Severity, ClosedDate, Common fields
- Custom: AreaPath, IterationPath, Tags, Description

### Configuration

**Required Environment Variables** (in .env):
```
ADO_ORGANIZATION=org_name
ADO_PROJECT=project_name
ADO_PAT=token_here
DB_PATH=./data/ado_data.db
SYNC_INTERVAL_MINUTES=60
```

**Validation**: Always call `Config.validate()` before operations

### Common Patterns

**Error Handling in API Calls**:
```python
try:
    response = requests.post(url, headers=self.headers, json=payload)
    response.raise_for_status()
    return response.json()
except requests.exceptions.RequestException as e:
    logger.error(f"API call failed: {e}")
    raise
```

**Database Context Manager**:
```python
conn = sqlite3.connect(self.db_path)
conn.row_factory = sqlite3.Row  # Enable column access by name
try:
    # operations
    conn.commit()
finally:
    conn.close()
```

**Insert or Replace Pattern**:
```python
cursor.execute('''
    INSERT OR REPLACE INTO work_items (id, title, ...) 
    VALUES (?, ?, ...)
''', (values))
```

## Development Workflows

### When Adding a New Work Item Field

1. Update `_parse_work_items()` in `ado_connector.py` to extract field
2. Add column to schema in `database.py` create_schema()
3. Update INSERT statement in `insert_work_items()`
4. Test: `python main.py --sync` → `python main.py --summary`

### When Fixing a Sync Issue

1. Check .env configuration: `Config.validate()`
2. Test connection: `python main.py --test-connection`
3. Check sync logs: Query `sync_history` table
4. Review work items in database
5. Run manual sync with debug output: Add logging, run main.py --sync

### When Creating New Export Format

1. Add method to `PowerBIExporter` class
2. Call from main.py with new argument
3. Test file generation and format
4. Document in POWERBI_GUIDE.md

### When Adding a New Metric

1. Calculate in `calculate_project_metrics()` in `ado_connector.py`
2. Add column to `project_metrics` table schema
3. Insert in sync flow via `insert_project_metrics()`
4. Verify in exports and Power BI

## Testing Approach

**Manual Testing** (no automated tests yet):
```bash
# 1. Setup
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# 2. Configure
copy .env.example .env
# Edit .env with real ADO credentials

# 3. Test connection
python main.py --test-connection

# 4. Test sync
python main.py --sync

# 5. Verify data
python main.py --summary

# 6. Test export
python main.py --export-csv
# Verify CSV files created in data/exports/

# 7. Inspect data
# Open ado_data.db in SQLite browser or:
# python -c "import sqlite3; conn = sqlite3.connect('./data/ado_data.db'); 
#            cursor = conn.cursor(); 
#            print(cursor.execute('SELECT COUNT(*) FROM work_items').fetchone())"
```

## Performance & Scale

- **Network**: ADO API requests are the bottleneck
- **Database**: SQLite handles 100k+ work items efficiently
- **Memory**: Work items buffered in-memory during sync
- **Optimization**: Batch API calls, use WIQL for filtering at source

## Known Limitations

1. **Real-time Sync**: Requires external scheduling (Windows Task Scheduler, cron)
2. **Large Projects**: First sync of 10k+ items takes 5-10 minutes
3. **SQLite Scale**: Good for local use; SQL Server for multi-user
4. **OData**: Limited to Azure DevOps REST API capabilities
5. **Power BI**: New data requires manual refresh or scheduled OData connection

## Code Quality Standards

- **Type Hints**: Required for function signatures
- **Docstrings**: """ multi-line for classes and functions
- **Error Handling**: Specific exception types, logged with context
- **Configuration**: Always validated before use via Config.validate()
- **DB Connections**: Always closed (use context managers where possible)
- **Logging**: Use logger module, include operation context

## Documentation Standards

- **README.md**: Comprehensive reference for all features
- **GETTING_STARTED.md**: Step-by-step setup (5-30 min)
- **POWERBI_GUIDE.md**: Dashboard creation and Power BI workflows
- **Code Comments**: Explain "why", not "what"

## Common Debugging Tips

**No data after sync?**
- Check PAT hasn't expired
- Verify project has work items created
- Check ADO_ORGANIZATION and ADO_PROJECT spelling

**Database locked?**
- Close Power BI if using direct DB connection
- Close any open CSV files in Excel
- Restart the sync

**Sync is slow?**
- Check network connectivity to dev.azure.com
- Check if project has many (10k+) work items
- Monitor API rate limits (ADO allows 5 requests/sec)

**Export file is empty?**
- Verify sync completed: `python main.py --summary`
- Check database file exists and has size > 1MB

## Integration Points

**Input**:
- Azure DevOps REST API (cloud)
- Configuration from .env file
- User commands via CLI

**Output**:
- SQLite database (local storage)
- CSV files (Power BI Desktop import)
- JSON files (alternative formats)
- Sync history logs

**Dependencies**:
- requests (HTTP library for API calls)
- python-dotenv (environment variable loading)
- azure-devops (optional future enhancement)

## Next Improvements

- [ ] Add unit tests
- [ ] Support multiple ADO projects in one database
- [ ] Add data retention policies
- [ ] Power BI real-time streaming
- [ ] Web dashboard alternative to Power BI
- [ ] CLI progress indicators for long syncs
- [ ] Incremental sync mode (fetch only changed items)

---

**Use this agent when**:
- Making code changes to ADO Connect
- Debugging sync or export issues
- Adding new features
- Improving database operations
- Enhancing Power BI integration

**Use specific skills when**:
- Setting up ADO Connect (`/ado-setup`)
- Running sync operations (`/ado-sync`)
- Exporting to Power BI (`/powerbi-export`)
- Troubleshooting problems (`/troubleshooting`)
