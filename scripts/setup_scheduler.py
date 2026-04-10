#!/usr/bin/env python3
"""
Automate recurring syncs with Windows Task Scheduler
Run this script to set up automatic synchronization
"""

import subprocess
import os
from pathlib import Path

def create_batch_file():
    """Create a batch file for Task Scheduler."""
    batch_content = r"""@echo off
REM ADO Connect Sync Script for Task Scheduler

cd /d C:\SCProjects\ADOConnect

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Run sync
python main.py --sync

REM Export data
python main.py --export-csv --export-dir C:\SCProjects\ADOConnect\data\exports

REM Log completion
echo Sync completed at %date% %time% >> sync_log.txt
"""
    
    batch_path = Path('scripts/ado_sync.bat')
    batch_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(batch_path, 'w') as f:
        f.write(batch_content)
    
    print(f"Created batch file: {batch_path}")
    return batch_path

def create_powershell_script():
    """Create PowerShell script for Task Scheduler."""
    ps_content = r"""# ADO Connect Sync Script
# Run from Task Scheduler with PowerShell

$ScriptPath = "C:\SCProjects\ADOConnect"
$VenvPath = "$ScriptPath\venv\Scripts\Activate.ps1"

# Activate virtual environment
& $VenvPath

# Change to project directory
Set-Location $ScriptPath

# Run sync
python main.py --sync

# Export data
python main.py --export-csv --export-dir .\data\exports

# Log completion
$timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
Add-Content -Path ".\sync_log.txt" -Value "Sync completed at $timestamp"
"""
    
    ps_path = Path('scripts/ado_sync.ps1')
    ps_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(ps_path, 'w') as f:
        f.write(ps_content)
    
    print(f"Created PowerShell script: {ps_path}")
    return ps_path

def print_task_scheduler_instructions():
    """Print instructions for setting up Task Scheduler."""
    instructions = """
╔══════════════════════════════════════════════════════════════════════╗
║        WINDOWS TASK SCHEDULER SETUP INSTRUCTIONS                    ║
╚══════════════════════════════════════════════════════════════════════╝

METHOD 1: Using Batch File
─────────────────────────────

1. Open Task Scheduler (taskschd.msc)

2. Click "Create Basic Task..."
   - Name: ADO Connect Sync
   - Description: Synchronizes Azure DevOps data to local database
   - Click Next

3. Set Trigger:
   - Select "Daily" (or your preferred schedule)
   - Set time: 2:00 AM (or your preference)
   - Repeat: Every 1 hour (optional)
   - Click Next

4. Set Action:
   - Action: "Start a program"
   - Program/script: C:\\SCProjects\\ADOConnect\\scripts\\ado_sync.bat
   - Click Next

5. Summary: Click "Finish"

6. Right-click the task → Properties:
   - General tab: Check "Run with highest privileges"
   - Conditions tab: Uncheck "Start the task only if the computer is on AC power"
   - Settings tab: Check "Run task as soon as possible after a scheduled start is missed"


METHOD 2: Using PowerShell
──────────────────────────

1. Open PowerShell as Administrator

2. Create scheduled task:

   $trigger = New-ScheduledTaskTrigger -Daily -At 2:00AM
   $action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument '-ExecutionPolicy Bypass -File C:\\SCProjects\\ADOConnect\\scripts\\ado_sync.ps1'
   Register-ScheduledTask -TaskName "ADO Connect Sync" -Trigger $trigger -Action $action -RunLevel Highest

3. Verify:

   Get-ScheduledTask -TaskName "ADO Connect Sync"


MANUAL TESTING
──────────────

Test before scheduling:

   # Test connection
   python main.py --test-connection

   # Test sync
   python main.py --sync

   # View results
   python main.py --summary
   python main.py --export-csv


TROUBLESHOOTING
───────────────

If scheduled task fails:

1. Check logs:
   - Event Viewer → Windows Logs → System
   - Look for "Task Scheduler" errors
   - Check sync_log.txt in project directory

2. Run sync_log.txt to see error details:

   python -c "from src.database import Database; from config.settings import Config; db = Database(Config.DB_PATH); print('\\n'.join([str(row) for row in db.get_sync_history()]))"

3. Verify:
   - .env file exists and is readable
   - Virtual environment is activated
   - Network connectivity to dev.azure.com
   - PAT token is still valid


ADVANCED: EMAIL NOTIFICATIONS
─────────────────────────────

Create notification_handler.py:

   import smtplib
   from datetime import datetime
   
   def send_sync_notification(success, count, error=None):
       # Configure email settings
       sender = "your-email@company.com"
       recipients = ["admin@company.com"]
       
       subject = f"ADO Sync {'SUCCESS' if success else 'FAILED'}"
       body = f"""
       Sync Timestamp: {datetime.now()}
       Status: {'✓ Success' if success else '✗ Failed'}
       Items Synced: {count}
       {'Error: ' + error if error else ''}
       """
       
       # Send email (use your SMTP settings)

Then modify ado_sync.bat to call the notification handler after sync.
"""
    
    print(instructions)

if __name__ == '__main__':
    print("\n=== ADO Connect - Task Scheduler Setup ===\n")
    
    # Create scripts
    batch_file = create_batch_file()
    ps_file = create_powershell_script()
    
    print(f"\n✓ Scripts created")
    print(f"  - Batch: {batch_file}")
    print(f"  - PowerShell: {ps_file}")
    
    # Print instructions
    print_task_scheduler_instructions()
    
    print("\n✓ Setup complete! Follow the instructions above to create the scheduled task.")
