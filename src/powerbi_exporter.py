import csv
import sqlite3
from pathlib import Path
from typing import List, Dict
import json
from datetime import datetime

class PowerBIExporter:
    """Export data to formats compatible with Power BI."""
    
    def __init__(self, db_path: str, output_dir: str = './data/exports'):
        self.db_path = db_path
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def export_to_csv(self) -> Dict[str, str]:
        """Export work items and metrics to CSV files."""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            
            # Export work items
            work_items_path = self._export_table('work_items', conn)
            
            # Export metrics
            metrics_path = self._export_table('project_metrics', conn)
            
            # Export sync history
            history_path = self._export_table('sync_history', conn)
            
            conn.close()
            
            return {
                'work_items': str(work_items_path),
                'metrics': str(metrics_path),
                'sync_history': str(history_path)
            }
        
        except Exception as e:
            print(f"Error exporting to CSV: {e}")
            raise
    
    def _export_table(self, table_name: str, conn: sqlite3.Connection) -> Path:
        """Export a single table to CSV."""
        cursor = conn.cursor()
        cursor.execute(f"SELECT * FROM {table_name}")
        
        rows = cursor.fetchall()
        columns = [description[0] for description in cursor.description]
        
        output_path = self.output_dir / f"{table_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=columns)
            writer.writeheader()
            
            for row in rows:
                writer.writerow(dict(row))
        
        print(f"Exported {table_name} to {output_path}")
        return output_path
    
    def export_to_json(self) -> Dict[str, str]:
        """Export data to JSON for Power BI or other tools."""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            
            # Export work items
            work_items_data = self._query_to_json('SELECT * FROM work_items', conn)
            work_items_path = self.output_dir / f"work_items_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            with open(work_items_path, 'w', encoding='utf-8') as f:
                json.dump(work_items_data, f, indent=2, default=str)
            
            # Export metrics
            metrics_data = self._query_to_json('SELECT * FROM project_metrics', conn)
            metrics_path = self.output_dir / f"metrics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            with open(metrics_path, 'w', encoding='utf-8') as f:
                json.dump(metrics_data, f, indent=2, default=str)
            
            conn.close()
            
            return {
                'work_items': str(work_items_path),
                'metrics': str(metrics_path)
            }
        
        except Exception as e:
            print(f"Error exporting to JSON: {e}")
            raise
    
    def _query_to_json(self, query: str, conn: sqlite3.Connection) -> List[Dict]:
        """Execute query and return results as list of dicts."""
        cursor = conn.cursor()
        cursor.execute(query)
        
        columns = [description[0] for description in cursor.description]
        rows = cursor.fetchall()
        
        return [dict(zip(columns, row)) for row in rows]
    
    def get_power_bi_connection_string(self) -> str:
        """Generate connection string info for Power BI."""
        abs_path = Path(self.db_path).resolve()
        return f"Provider=Microsoft.Jet.OLEDB.4.0;Data Source={abs_path}"
