# Power BI Integration Guide

Complete guide to creating project dashboards with Power BI using ADO Connect data.

## Prerequisites

- Power BI Desktop installed
- ADO Connect synced at least once
- CSV export files available

## Quick Start (5 minutes)

### 1. Export Data

```bash
cd C:\SCProjects\ADOConnect
python main.py --export-csv --export-dir C:\Reports\powerbi
```

### 2. Create Power BI Report

1. Open Power BI Desktop
2. Click "Get Data" → "Text/CSV"
3. Navigate to `C:\Reports\powerbi\`
4. Select `work_items_*.csv` → Load
5. Repeat for `project_metrics_*.csv`

### 3. Create Relationships

In Power BI:
- Go to "Model" tab
- Drag relationship lines between tables (by date if available)
- Create visualizations

## Recommended Dashboard Reports

### Report 1: Executive Summary

**Visualizations:**
- Total Work Items (Card)
- Completed vs Active (Donut Chart)
- Completion Trend (Line Chart)
- Items by State (Bar Chart)

**Filters:**
- Date range picker
- Work Item Type filter

**Recommended Page Layout:**
```
┌─────────────────────────────────────┐
│   ADO Project Dashboard             │
├──────────┬──────────┬──────────┐    │
│ Total    │ Completed│ Active   │    │
│ Items    │ %        │ Items    │    │
│ [Card]   │ [Card]   │ [Card]   │    │
├──────────┴──────────┴──────────┤    │
│  Completion Trend              │    │
│  [Line Chart - 30 days]        │    │
├──────────┬──────────────────────┤    │
│ State    │ Items by Type        │    │
│ [Pie]    │ [Horizontal Bar]     │    │
└──────────┴──────────────────────┘    │
```

### Report 2: Work Item Details

**Visualizations:**
- Work Items Matrix
- Priority Distribution
- Assigned To (Bar Chart)
- Severity Breakdown

**Filters:**
- Work Item Type
- State
- Assigned To
- Area Path

**Sample Matrix:**
```
Work Item Details Table:
ID | Title | Type | State | Assigned | Priority | Days Open
```

### Report 3: Burndown Analysis

**Visualizations:**
- Completed vs Total (Area Chart)
- Days to Close (Histogram)
- Velocity Trend (Line Chart)
- On-Time Completion % (Gauge)

**Calculations (DAX):**
```dax
// Days to close
Days_To_Close = 
    IF(
        ISBLANK([closed_date]),
        DATEDIFF([created_date], TODAY(), DAY),
        DATEDIFF([created_date], [closed_date], DAY)
    )

// Completion rate
Completion_Rate = 
    DIVIDE(
        CALCULATE(COUNTA([ID]), [state] = "Done"),
        COUNTA([ID])
    )
```

### Report 4: Team Productivity

**Visualizations:**
- Items per Person (Bar Chart)
- Completion Rate by Team Member
- Average Resolution Time
- Assigned Items vs Completed

**Features:**
- Drill-through to individual work items
- Area/Iteration filters
- Time-based analysis

## Advanced: Real-Time Updates

### Method 1: Scheduled Refresh (Recommended)

1. Save Power BI file to OneDrive/SharePoint
2. Publish to Power BI Service
3. Configure gateway for on-premises SQLite
4. Set refresh schedule (daily/hourly)

### Method 2: Direct Database Connection

1. In Power BI: "Get Data" → "Databases" → "SQLite"
2. Choose local database file
3. Enable auto-refresh
4. Publish to cloud

### Method 3: Excel Bridge

1. Export Excel from Power BI
2. Schedule automatic refresh via Excel VBA
3. Share Excel for quick viewing

## DAX Formulas for Common Metrics

```dax
// Total Work Items
Total_Items = COUNTA([work_item_id])

// Open Items
Open_Items = CALCULATE(
    COUNTA([work_item_id]),
    [state] <> "Closed",
    [state] <> "Done"
)

// Closed Items
Closed_Items = CALCULATE(
    COUNTA([work_item_id]),
    [state] = "Closed" || [state] = "Done"
)

// Completion Percentage
Completion_Pct = DIVIDE([Closed_Items], [Total_Items], 0)

// Average Resolution Days
Avg_Resolution_Days = AVERAGE([Days_To_Close])

// Items by Priority
Items_High_Priority = CALCULATE(
    COUNTA([work_item_id]),
    [priority] = 1
)

// Overdue Items (if target date field exists)
Overdue_Items = CALCULATE(
    COUNTA([work_item_id]),
    [target_date] < TODAY(),
    [state] <> "Done"
)

// Velocity (items completed this week)
Weekly_Velocity = CALCULATE(
    COUNTA([work_item_id]),
    [state] = "Done",
    [closed_date] >= EDATE(TODAY(), -0.25)
)
```

## Step-by-Step: Build Your First Dashboard

### Phase 1: Data Preparation (5 min)

1. Run sync from ADO Connect
2. Export to CSV
3. Note the export file paths

### Phase 2: Load Data (10 min)

1. Launch Power BI Desktop
2. Get Data → CSV
3. Load work_items table
4. Get Data → CSV again
5. Load project_metrics table
6. Click "Model" tab and create relationships

### Phase 3: Create Visualizations (15 min)

1. Create new blank page: "Executive Summary"
2. Add Card visualization showing total items
3. Add Donut Chart for Done vs Active
4. Add Line Chart for trends
5. Add filters at page level

### Phase 4: Publish (5 min)

1. File → Publish
2. Select Power BI workspace
3. Share dashboard URL with team

## Troubleshooting

### Data Not Showing

**Problem:** Records not visible in Power BI
- Verify CSV files have header row
- Check file encoding is UTF-8
- Ensure date formats are consistent
- Reload data source

**Solution:**
```
In Power BI:
- Edit Queries → Data Source Settings
- Refresh or reload the connection
```

### Dates Not Recognized

**Problem:** Dates appear as text or numbers
- Check date columns in Power Query
- Set correct data type (Date/DateTime)
- Use locale settings matching your region

**Solution:**
```
In Power Query Editor:
- Select affected column
- Data Type: change to Date or DateTime
- Apply and load
```

### Performance Issues

**Problem:** Dashboard loads slowly or refresh hangs
- Filter data by date range
- Remove unnecessary columns
- Aggregate data before loading
- Use DirectQuery instead of Import

**Solution:**
```
In Power BI:
- Reduce row count
- Create aggregated tables
- Use parameters for dynamic filtering
```

### Missing Relationships

**Problem:** Visuals show wrong counts
- Verify relationship cardinality
- Check key column names match
- Create composite keys if needed

**Solution:**
```
In Power BI Model tab:
- Delete invalid relationships
- Create new relationships by dragging columns
- Set cardinality correctly (1:N for most cases)
```

## Sample Queries for Custom Analysis

Get items by team:
```
SELECT assigned_to, COUNT(*) as count, 
       SUM(CASE WHEN state='Done' THEN 1 ELSE 0 END) as completed
FROM work_items
GROUP BY assigned_to
ORDER BY count DESC
```

Get items stale for 30 days:
```
SELECT * FROM work_items
WHERE changed_date < date('now', '-30 days')
  AND state NOT IN ('Done', 'Closed')
ORDER BY changed_date
```

Get sprint velocity:
```
SELECT 
    strftime('%Y-W%W', closed_date) as week,
    COUNT(*) as completed
FROM work_items
WHERE closed_date IS NOT NULL
GROUP BY strftime('%Y-W%W', closed_date)
ORDER BY week DESC
LIMIT 12
```

## Tips & Best Practices

1. **Refresh Schedule**: Set to off-peak hours (2-4 AM)
2. **Retention**: Keep last 6 months of historical data
3. **Performance**: Filter large tables by recent dates
4. **Accessibility**: Use accessible color schemes
5. **Documentation**: Add descriptions to measures
6. **Sharing**: Use row-level security for sensitive data
7. **Backup**: Export dashboard as backup monthly

## Next Steps

1. ✓ Export your first dataset
2. ✓ Create basic dashboard
3. ✓ Share with team
4. ✓ Gather feedback
5. ✓ Add more advanced metrics
6. ✓ Set up automated refresh
7. ✓ Schedule recurring exports

## Resources

- Power BI Docs: https://learn.microsoft.com/en-us/power-bi/
- DAX Function Reference: https://learn.microsoft.com/en-us/dax/
- Power BI Community: https://community.powerbi.com/
