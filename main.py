#!/usr/bin/env python3
"""
ADO Connect - Azure DevOps to Local Datastore Sync Tool
Fetches ADO work items and metrics into SQLite for reporting.
"""

import argparse
import sys
from config.settings import Config
from src.sync_manager import SyncManager
from src.powerbi_exporter import PowerBIExporter

def main():
    parser = argparse.ArgumentParser(description='ADO Connect - Sync Azure DevOps to local database')
    parser.add_argument('--sync', action='store_true', help='Run synchronization')
    parser.add_argument('--test-connection', action='store_true', help='Test connection to Azure DevOps')
    parser.add_argument('--summary', action='store_true', help='Show data summary')
    parser.add_argument('--export-csv', action='store_true', help='Export data to CSV for Power BI')
    parser.add_argument('--export-json', action='store_true', help='Export data to JSON')
    parser.add_argument('--export-dir', default='./data/exports', help='Export directory')
    
    args = parser.parse_args()
    
    try:
        # Validate configuration
        Config.validate()
        
        # Create sync manager
        sync_manager = SyncManager()
        
        if args.test_connection:
            print("Testing connection to Azure DevOps...")
            if sync_manager.initialize():
                print("✓ Connection successful!")
            else:
                print("✗ Connection failed!")
                sys.exit(1)
        
        elif args.sync:
            print("Starting synchronization...")
            if not sync_manager.initialize():
                print("Failed to initialize connection")
                sys.exit(1)
            
            success, count, message = sync_manager.sync()
            if success:
                print(f"✓ {message}")
                print(f"  Items synced: {count}")
            else:
                print(f"✗ {message}")
                sys.exit(1)
        
        elif args.summary:
            if not sync_manager.initialize():
                print("Failed to initialize connection")
                sys.exit(1)
            
            summary = sync_manager.get_summary()
            print("\n=== Data Summary ===")
            print(f"Total items: {summary.get('total_items', 0)}")
            print(f"Database: {summary.get('database_path')}")
            print("\nBy State:")
            for state, count in summary.get('by_state', {}).items():
                print(f"  {state}: {count}")
            print("\nBy Type:")
            for item_type, count in summary.get('by_type', {}).items():
                print(f"  {item_type}: {count}")
        
        elif args.export_csv:
            print(f"Exporting to CSV (output dir: {args.export_dir})...")
            exporter = PowerBIExporter(Config.DB_PATH, args.export_dir)
            paths = exporter.export_to_csv()
            print("✓ Export complete!")
            for table, path in paths.items():
                print(f"  {table}: {path}")
        
        elif args.export_json:
            print(f"Exporting to JSON (output dir: {args.export_dir})...")
            exporter = PowerBIExporter(Config.DB_PATH, args.export_dir)
            paths = exporter.export_to_json()
            print("✓ Export complete!")
            for table, path in paths.items():
                print(f"  {table}: {path}")
        
        else:
            parser.print_help()
    
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
