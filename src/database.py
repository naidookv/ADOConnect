import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
import json

class Database:
    """SQLite database manager for ADO data."""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._ensure_db_exists()
        self._create_schema()
    
    def _ensure_db_exists(self):
        """Ensure database directory exists."""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
    
    def _create_schema(self):
        """Create database schema for ADO data."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Work Items table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS work_items (
                id INTEGER PRIMARY KEY,
                work_item_id INTEGER UNIQUE NOT NULL,
                title TEXT NOT NULL,
                work_item_type TEXT NOT NULL,
                state TEXT NOT NULL,
                assigned_to TEXT,
                created_date TIMESTAMP NOT NULL,
                changed_date TIMESTAMP NOT NULL,
                closed_date TIMESTAMP,
                priority INTEGER,
                severity TEXT,
                area_path TEXT,
                iteration_path TEXT,
                tags TEXT,
                description TEXT,
                last_sync TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Project Metrics table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS project_metrics (
                id INTEGER PRIMARY KEY,
                metric_date DATE NOT NULL,
                total_work_items INTEGER,
                active_work_items INTEGER,
                closed_work_items INTEGER,
                bugs_count INTEGER,
                features_count INTEGER,
                tasks_count INTEGER,
                completed_percentage REAL,
                last_sync TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Sync History table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sync_history (
                id INTEGER PRIMARY KEY,
                sync_date TIMESTAMP NOT NULL,
                status TEXT NOT NULL,
                items_synced INTEGER,
                error_message TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def insert_work_items(self, items: List[Dict[str, Any]]) -> int:
        """Insert or update work items."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        inserted = 0
        for item in items:
            try:
                cursor.execute('''
                    INSERT OR REPLACE INTO work_items (
                        work_item_id, title, work_item_type, state,
                        assigned_to, created_date, changed_date, closed_date,
                        priority, severity, area_path, iteration_path, tags,
                        description, last_sync
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    item.get('id'),
                    item.get('title'),
                    item.get('type'),
                    item.get('state'),
                    item.get('assigned_to'),
                    item.get('created_date'),
                    item.get('changed_date'),
                    item.get('closed_date'),
                    item.get('priority'),
                    item.get('severity'),
                    item.get('area_path'),
                    item.get('iteration_path'),
                    item.get('tags'),
                    item.get('description'),
                    datetime.now()
                ))
                inserted += 1
            except Exception as e:
                print(f"Error inserting work item {item.get('id')}: {e}")
        
        conn.commit()
        conn.close()
        return inserted
    
    def insert_project_metrics(self, metrics: Dict[str, Any]):
        """Insert project metrics."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO project_metrics (
                metric_date, total_work_items, active_work_items,
                closed_work_items, bugs_count, features_count,
                tasks_count, completed_percentage, last_sync
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            metrics.get('metric_date'),
            metrics.get('total_work_items'),
            metrics.get('active_work_items'),
            metrics.get('closed_work_items'),
            metrics.get('bugs_count'),
            metrics.get('features_count'),
            metrics.get('tasks_count'),
            metrics.get('completed_percentage'),
            datetime.now()
        ))
        
        conn.commit()
        conn.close()
    
    def log_sync(self, status: str, items_synced: int, error_msg: str = None):
        """Log sync operation."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO sync_history (sync_date, status, items_synced, error_message)
            VALUES (?, ?, ?, ?)
        ''', (datetime.now(), status, items_synced, error_msg))
        
        conn.commit()
        conn.close()
    
    def get_work_items(self, filters: Dict = None) -> List[Dict]:
        """Retrieve work items with optional filters."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        query = 'SELECT * FROM work_items WHERE 1=1'
        params = []
        
        if filters:
            if 'state' in filters:
                query += ' AND state = ?'
                params.append(filters['state'])
            if 'type' in filters:
                query += ' AND work_item_type = ?'
                params.append(filters['type'])
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def export_for_powerbi(self, output_path: str):
        """Export data in format suitable for Power BI."""
        conn = sqlite3.connect(self.db_path)
        
        # Export work items
        work_items_df = conn.execute("SELECT * FROM work_items").fetchall()
        metrics_df = conn.execute("SELECT * FROM project_metrics").fetchall()
        
        conn.close()
        
        return {
            'work_items': work_items_df,
            'metrics': metrics_df
        }
