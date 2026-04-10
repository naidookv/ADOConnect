---
name: "powerbi-export"
description: "Power BI export and dashboard workflow for ADO Connect. Use when: exporting data to CSV/JSON for Power BI, creating Power BI dashboards, connecting Power BI to local data, building visualizations, or sharing reports. Complete Power BI integration guide."
---

# Power BI Export Skill

Complete workflow for exporting ADO Connect data to Power BI and creating project dashboards.

## When to Use This Skill

- Exporting synced data for Power BI consumption
- Creating Power BI dashboards and reports
- Connecting Power BI Desktop to local database
- Building visualizations for project metrics
- Sharing reports with stakeholders
- Setting up automated Power BI refresh

## Prerequisites

- ADO Connect setup and sync complete (`/ado-setup` and `/ado-sync`)
- Power BI Desktop installed (free version works)
- Data exported from ADO Connect
- Optional: Power BI Service account for cloud sharing

## Export Methods

### Method 1: Export to CSV (Recommended for Desktop)

**Simplest method, works with Power BI Desktop:**

```powershell
cd C:\SCProjects\ADOConnect
venv\Scripts\activate

# Create CSV exports
python main.py --export-csv
```

**Files created:** `./data/exports/`
- `work_items_YYYYMMDD_HHMMSS.csv`
- `project_metrics_YYYYMMDD_HHMMSS.csv`  
- `sync_history_YYYYMMDD_HHMMSS.csv`

**Custom export directory:**
```powershell
python main.py --export-csv --export-dir C:\Reports\powerbi
```

### Method 2: Export to JSON

**Use if Power BI requires JSON format:**

```powershell
python main.py --export-json --export-dir C:\Reports\powerbi
```

**Files created:**
- `work_items_YYYYMMDD_HHMMSS.json`
- `metrics_YYYYMMDD_HHMMSS.json`

### Method 3: Direct SQLite Connection

**Connect Power BI directly to database (requires ODBC driver):**

1. Download SQLite ODBC Driver:
   https://www.ch-werner.de/sqliteodbc/

2. Install and create DSN

3. In Power BI: Get Data → ODBC → Select DSN

*More complex but enables live connection and auto-refresh*

## Creating Power BI Dashboards

### Quick Start (5 Minutes)

#### Step 1: Launch Power BI and Load CSV

1. Open **Power BI Desktop**
2. Click **"Get Data"** (or File → New)
3. Select **"Text/CSV"**
4. Navigate to export directory (e.g., `C:\Reports\powerbi`)
5. Select **`work_items_*.csv`** file
6. Click **"Load"**

Power BI loads the data! You'll see columns:
- work_item_id, title, work_item_type, state
- assigned_to, created_date, changed_date, closed_date
- priority, severity, area_path, iteration_path, tags, description

#### Step 2: Load Metrics Table (Optional)

1. Click **"Get Data"** again
2. Select **"Text/CSV"**
3. Select **`project_metrics_*.csv`**
4. Click **"Load"**

#### Step 3: Create Basic Visualization

1. Click **new blank page** (at bottom)
2. Name page: "Dashboard"
3. Drag **"work_item_id"** field to "Values" in visualization
4. A default Card shows total count
5. Rename measure to "Total Work Items"

#### Step 4: Add Filter

1. Drag **"state"** field to "Filters" section
2. Users can now filter by state (Done, Active, New, etc.)

#### Step 5: Save

1. Click **File** → **Save**
2. Name: "ADO Dashboard"
3. Choose location: `C:\Reports\` or similar

**✓ Your first dashboard is ready!**

### Recommended Dashboard: Executive Summary

**Layout:**
```
┌─────────────────────────────────────────────┐
│  PROJECT STATUS - EXECUTIVE DASHBOARD       │
├─────────────────────────────────────────────┤
│  [Date Filter ▼]  [Team ▼]                  │
├─────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐           │
│  │ Total Items │  │ Completed % │           │
│  │    247      │  │     77%     │           │
│  └─────────────┘  └─────────────┘           │
│                                             │
│  ┌──────────────────────────────────────┐  │
│  │  Completion Trend (Last 30 Days)    │  │
│  │  [Line Chart]                       │  │
│  │     0%                              │  │
│  │   / \                               │  │
│  │  /   \________                      │  │
│  └──────────────────────────────────────┘  │
│                                             │
│  ┌────────────────┐  ┌─────────────────┐  │
│  │ Status Pie     │  │ Work by Type    │  │
│  │ • Done: 190    │  │ • Feature: 89   │  │
│  │ • Active: 45   │  │ • Task: 135     │  │
│  │ • New: 12      │  │ • Bug: 23       │  │
│  └────────────────┘  └─────────────────┘  │
└─────────────────────────────────────────────┘
```

**How to Build:**

1. **Total Items Card**
   - Visualization: Card
   - Drag: work_item_id → Values (Count)
   - Title: "Total Items"

2. **Completion % Card**
   - Visualization: Card
   - Drag: state → Filters (select "Done")
   - Drag: work_item_id → Values (Count)
   - Format as percentage of total
   - Title: "Completed %"

3. **Completion Trend Line**
   - Get data from project_metrics table
   - Visualization: Line chart
   - Axis: metric_date
   - Values: completed_percentage

4. **Status Pie Chart**
   - Visualization: Pie chart
   - Drag: state → Legend
   - Drag: work_item_id → Values

5. **Work by Type Bar**
   - Visualization: Horizontal bar chart
   - Axis: work_item_type
   - Values: work_item_id (Count)

6. **Add Filters**
   - Drag state, work_item_type to Filters area
   - Users can now filter all charts

### Advanced: Multi-Page Report

**Page 1: Executive Summary** (as above)

**Page 2: Work Item Details**
- Detailed table/matrix view
- Drill-through to individual items
- Filters: Type, State, Assigned To

**Page 3: Team Productivity**
- Items per team member
- Completion rate by person
- Average time to close

**Page 4: Trends**
- Historical metrics
- Velocity trend
- Burndown chart

**Add interactivity:**
- Slicers (dropdown filters)
- Drill-through actions
- Bookmarks for saved filter states

## Calculated Columns & Measures

### Using DAX (Power BI Expression Language)

**Add calculated column:**
1. Go to "Data" view
2. Click table → "New Column"
3. Enter DAX formula
4. Press Enter

**Useful calculations:**

```dax
// Days open (from created to now, or to closed)
Days_Open = 
    IF(
        ISBLANK([closed_date]),
        DATEDIFF([created_date], TODAY(), DAY),
        DATEDIFF([created_date], [closed_date], DAY)
    )

// Is Overdue (if you had target dates)
Is_Overdue = 
    IF([target_date] < TODAY() && [state] <> "Done", 1, 0)

// Quarter calculation
Quarter = 
    FORMAT([created_date], "YYYY-Q")

// Days Since Changed
Days_Since_Updated = 
    DATEDIFF([changed_date], TODAY(), DAY)

// Priority Label
Priority_Label = 
    SWITCH([priority], 1, "Critical", 2, "High", 3, "Medium", 4, "Low", "Unknown")
```

## Publishing to Power BI Service

**Share reports with team (online access):**

### Prerequisites

- Power BI Service account (free or pro)
- Report saved in Power BI Desktop

### Steps

1. **In Power BI Desktop**: Click **Publish** (top right)
2. **Select workspace**: Choose where to publish
3. **Wait for upload** to complete
4. **Navigate to Power BI Service** (app.powerbi.com)
5. **Share with team**:
   - Find report in workspace
   - Click "Share"
   - Enter email addresses
   - Set permissions (View, Edit, etc.)
   - Click "Send"

### Set Up Automatic Refresh

1. In Power BI Service (app.powerbi.com)
2. Find dataset → Settings ⚙️
3. "Scheduled refresh" → Enable
4. Set time (e.g., 3:00 AM daily)
5. Select refresh frequency

**Note**: Requires Power BI Pro or Premium for live refresh

### Alternative: Export to Excel

If Power BI Service not available:

1. In Power BI Desktop
2. File → Export as .pptx or .xlsx
3. Share file with team (OneDrive, SharePoint, email)
4. Team can view and interact (Excel slicers still work)

## Troubleshooting Power BI Issues

### Issue: "Data not showing in visualizations"

**Cause**: Data not loaded or field mapped incorrectly

**Fix**:
1. Check "Data" tab - see columns listed?
2. Verify CSV file has data (not empty)
3. In visualization: Confirm fields are assigned
4. Try removing and re-adding field

### Issue: "Dates showing as text, not numbers"

**Cause**: Power BI detected wrong data type

**Fix**:
```
In Power Query Editor:
1. Select date column
2. Data Type → Date (dropdown)
3. Click OK to convert
4. Load data
```

### Issue: "Sorting doesn't work on bars"

**Cause**: Categorical data not sortable

**Fix**:
```
In Power BI:
1. Select visualization
2. In Data section: Sort axis by measure (count/sum)
3. Choose ascending/descending
```

### Issue: "Export CSV file is empty or corrupted"

**Cause**: Database locked or sync incomplete

**Fix**:
```powershell
# 1. Close Power BI if it's open
# 2. Verify sync completed
python main.py --summary

# 3. Export again
python main.py --export-csv

# 4. Check file size (should be > 1KB)
Get-Item ./data/exports/work_items_*.csv | Select-Object Length
```

### Issue: "Power BI won't refresh"

**Cause**: File moved, permissions, or network issue

**Fix**:
1. Verify CSV file location hasn't changed
2. Check file permissions (readable by your account)
3. Verify network drive accessible (if applicable)
4. Try "Refresh" button in Power BI

## Automation: Scheduled Exports

**Auto-export data for Power BI to use:**

Create batch file `export_for_powerbi.bat`:
```batch
@echo off
cd /d C:\SCProjects\ADOConnect
call venv\Scripts\activate
python main.py --sync
python main.py --export-csv --export-dir "\\server\powerbi_data"
```

Schedule in Task Scheduler (runs nightly):
```powershell
# See /ado-sync skill for Task Scheduler setup
# Adapt to run the export_for_powerbi.bat file instead
```

Then in Power BI Service:
- Set scheduled refresh to follow export schedule
- Auto-refresh dashboards daily

## Best Practices

### Dashboard Design

✅ **Do:**
- Use focused, single-purpose pages
- Limit visualizations per page (3-5 recommended)
- Use contrasting colors for clarity
- Add meaningful titles and descriptions
- Provide filters for interactivity

❌ **Don't:**
- Overcrowd with visualizations
- Use confusing/artistic colors
- Leave charts without titles
- Forget to add date filters
- Create circular slicing (confusing)

### Data Management

✅ **Do:**
- Export fresh data regularly
- Archive old exports (keep 6 months)
- Back up .pbix files
- Document data source (ADO project name)
- Include data timestamp on reports

❌ **Don't:**
- Share unencrypted sensitive reports
- Edit exported CSVs manually (use Power BI transformations)
- Use stale data (sync before exporting)
- Save credentials in Power BI file

### Performance

✅ **Do:**
- Filter data by date range (last 6-12 months)
- Simplify calculations where possible
- Use aggregated metrics tables
- Limit to necessary columns

❌ **Don't:**
- Load all historical data (performance impact)
- Create complex nested calculations
- Use multiple filters on same field
- Refresh more than hourly (wastes resources)

## Power BI Licensing

| Feature | Free Desktop | Pro Service |
|---------|-------------|-------------|
| Create dashboards | ✅ | ✅ |
| Share reports | ❌ | ✅ |
| Scheduled refresh | ❌ | ✅ |
| Premium features | ❌ | ✅ |
| Real-time data | ❌ | ✅ |
| Datasets API | Limited | ✅ |

**Recommendation**: Start with free Power BI Desktop, upgrade to Pro only if cloud sharing needed

## Related Skills

- **`/ado-sync`**: Ensure data is synced before exporting
- **`/ado-setup`**: Initial configuration
- **`/troubleshooting`**: Debug export issues
- **`@ado-connect`**: Modify export functionality

## Documentation Reference

- **POWERBI_GUIDE.md**: Comprehensive Power BI guide
- **GETTING_STARTED.md**: Quick start overview
- **README.md**: Full project reference
- [Power BI Docs](https://learn.microsoft.com/en-us/power-bi/)
- [DAX Function Reference](https://learn.microsoft.com/en-us/dax/)
