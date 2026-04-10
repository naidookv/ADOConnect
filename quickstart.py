#!/usr/bin/env python3
"""
Quick Start Guide - ADO Connect Setup
Interactive script to configure and test your ADO Connect setup
"""

import os
import sys
from pathlib import Path

def print_header():
    """Print welcome header."""
    print("""
╔════════════════════════════════════════════════════════════════╗
║           ADO Connect - Quick Start Setup                      ║
║     Azure DevOps to Local Database for Project Reporting      ║
╚════════════════════════════════════════════════════════════════╝
""")

def check_python_version():
    """Check Python version."""
    print("1. Checking Python version...")
    version = sys.version_info
    if version.major == 3 and version.minor >= 8:
        print(f"   ✓ Python {version.major}.{version.minor} detected")
        return True
    else:
        print(f"   ✗ Python 3.8+ required (found {version.major}.{version.minor})")
        return False

def check_dependencies():
    """Check if required packages are installed."""
    print("\n2. Checking dependencies...")
    required = ['requests', 'dotenv']
    missing = []
    
    for pkg in required:
        try:
            __import__(pkg)
            print(f"   ✓ {pkg} installed")
        except ImportError:
            print(f"   ✗ {pkg} NOT installed")
            missing.append(pkg)
    
    if missing:
        print(f"\n   Install with: pip install -r requirements.txt")
        return False
    return True

def check_env_file():
    """Check if .env file exists."""
    print("\n3. Checking configuration file (.env)...")
    env_path = Path('.env')
    
    if env_path.exists():
        print("   ✓ .env file found")
        return True
    else:
        print("   ✗ .env file not found")
        print("\n   Creating .env from template...")
        
        if Path('.env.example').exists():
            os.system('copy .env.example .env')
            print("   ✓ Created .env file")
            print("\n   NEXT STEP: Edit .env with your Azure DevOps details:")
            print("   - ADO_ORGANIZATION: your organization name")
            print("   - ADO_PROJECT: your project name")
            print("   - ADO_PAT: your personal access token")
            return False
        else:
            print("   ✗ .env.example not found")
            return False

def check_ado_config():
    """Check if ADO configuration is complete."""
    print("\n4. Checking Azure DevOps configuration...")
    from dotenv import load_dotenv
    
    load_dotenv()
    org = os.getenv('ADO_ORGANIZATION')
    proj = os.getenv('ADO_PROJECT')
    pat = os.getenv('ADO_PAT')
    
    missing = []
    
    if org:
        print(f"   ✓ Organization: {org}")
    else:
        print("   ✗ ADO_ORGANIZATION not set")
        missing.append("ADO_ORGANIZATION")
    
    if proj:
        print(f"   ✓ Project: {proj}")
    else:
        print("   ✗ ADO_PROJECT not set")
        missing.append("ADO_PROJECT")
    
    if pat:
        print(f"   ✓ PAT: {'*' * 20}")
    else:
        print("   ✗ ADO_PAT not set")
        missing.append("ADO_PAT")
    
    if missing:
        print(f"\n   Edit .env file and set: {', '.join(missing)}")
        return False
    
    return True

def test_ado_connection():
    """Test connection to Azure DevOps."""
    print("\n5. Testing Azure DevOps connection...")
    try:
        from config.settings import Config
        from src.sync_manager import SyncManager
        
        manager = SyncManager()
        if manager.initialize():
            print("   ✓ Connection successful!")
            return True
        else:
            print("   ✗ Connection failed")
            return False
    except Exception as e:
        print(f"   ✗ Connection test failed: {e}")
        return False

def test_sync():
    """Test synchronization."""
    print("\n6. Testing data synchronization...")
    try:
        from config.settings import Config
        from src.sync_manager import SyncManager
        
        manager = SyncManager()
        if not manager.initialize():
            print("   ✗ Failed to initialize")
            return False
        
        success, count, message = manager.sync()
        if success:
            print(f"   ✓ Sync successful! ({count} items)")
            return True
        else:
            print(f"   ✗ Sync failed: {message}")
            return False
    except Exception as e:
        print(f"   ✗ Sync test failed: {e}")
        return False

def print_next_steps():
    """Print next steps after successful setup."""
    print("""
╔════════════════════════════════════════════════════════════════╗
║                     SETUP COMPLETE!                           ║
╚════════════════════════════════════════════════════════════════╝

NEXT STEPS:

1. EXPORT DATA FOR POWER BI
   $ python main.py --export-csv
   
   This creates CSV files ready for Power BI import.

2. CREATE POWER BI DASHBOARD
   - Open Power BI Desktop
   - Get Data → Text/CSV
   - Select exported CSV files from data/exports/
   - See POWERBI_GUIDE.md for detailed instructions

3. SCHEDULE RECURRING SYNCS
   $ python scripts/setup_scheduler.py
   
   This creates a Windows Task Scheduler entry for automatic syncing.

4. VIEW DATA SUMMARY ANYTIME
   $ python main.py --summary

═══════════════════════════════════════════════════════════════

USEFUL COMMANDS:

• Test connection:    python main.py --test-connection
• Run sync:          python main.py --sync
• Show summary:      python main.py --summary
• Export CSV:        python main.py --export-csv
• Export JSON:       python main.py --export-json

═══════════════════════════════════════════════════════════════

DOCUMENTATION:

• README.md              - Full documentation
• POWERBI_GUIDE.md       - Power BI integration guide
• config/.env.example    - Configuration template

═══════════════════════════════════════════════════════════════

Need help? Check the README.md troubleshooting section.
""")

def main():
    """Run setup wizard."""
    print_header()
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Config File", check_env_file),
    ]
    
    all_ok = True
    for name, check in checks:
        if not check():
            all_ok = False
            break
    
    if not all_ok:
        print("\n⚠ Setup incomplete. Please fix issues above and run again.")
        return 1
    
    # Try to check ADO config
    if not check_ado_config():
        print("\n⚠ Please configure your .env file and run again.")
        return 1
    
    # Try connection test
    if not test_ado_connection():
        print("\n⚠ Connection test failed. Check your .env configuration.")
        return 1
    
    # Try sync
    if not test_sync():
        print("\n⚠ Sync test failed. Check your network and permissions.")
        return 1
    
    print_next_steps()
    return 0

if __name__ == '__main__':
    sys.exit(main())
