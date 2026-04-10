import logging
from datetime import datetime
from typing import Tuple
from config.settings import Config
from src.ado_connector import ADOConnector
from src.database import Database

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class SyncManager:
    """Manages synchronization between Azure DevOps and local database."""
    
    def __init__(self):
        self.config = Config
        self.db = Database(self.config.DB_PATH)
        self.ado = None
    
    def initialize(self) -> bool:
        """Initialize and test connections."""
        try:
            logger.info("Initializing ADO Connector...")
            self.ado = ADOConnector(
                self.config.ADO_ORGANIZATION,
                self.config.ADO_PROJECT,
                self.config.ADO_PAT,
                self.config.ADO_TEAM
            )
            
            if not self.ado.test_connection():
                logger.error("Failed to connect to Azure DevOps")
                return False
            
            logger.info("Connection to Azure DevOps successful")
            return True
        
        except Exception as e:
            logger.error(f"Initialization error: {e}")
            return False
    
    def sync(self) -> Tuple[bool, int, str]:
        """Perform full sync of ADO data to local database."""
        try:
            logger.info("Starting sync...")
            
            # Fetch work items from ADO
            logger.info("Fetching work items from Azure DevOps...")
            work_items = self.ado.get_work_items()
            logger.info(f"Retrieved {len(work_items)} work items")
            
            # Insert into database
            logger.info("Inserting work items into database...")
            inserted_count = self.db.insert_work_items(work_items)
            logger.info(f"Inserted {inserted_count} work items")
            
            # Calculate and store metrics
            logger.info("Calculating project metrics...")
            metrics = self.ado.calculate_project_metrics(work_items)
            self.db.insert_project_metrics(metrics)
            logger.info(f"Project metrics: {metrics}")
            
            # Log sync
            self.db.log_sync('SUCCESS', inserted_count)
            
            logger.info("Sync completed successfully")
            return True, inserted_count, "Sync completed successfully"
        
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Sync failed: {error_msg}")
            self.db.log_sync('FAILED', 0, error_msg)
            return False, 0, error_msg
    
    def get_summary(self) -> dict:
        """Get summary of current data."""
        try:
            work_items = self.db.get_work_items()
            
            return {
                'total_items': len(work_items),
                'by_state': self._count_by_field(work_items, 'state'),
                'by_type': self._count_by_field(work_items, 'work_item_type'),
                'database_path': self.config.DB_PATH
            }
        
        except Exception as e:
            logger.error(f"Error getting summary: {e}")
            return {}
    
    @staticmethod
    def _count_by_field(items: list, field: str) -> dict:
        """Count items by a specific field."""
        counts = {}
        for item in items:
            key = item.get(field, 'Unknown')
            counts[key] = counts.get(key, 0) + 1
        return counts
