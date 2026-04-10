import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
load_dotenv()

class Config:
    """Configuration settings for ADO Connect."""
    
    # Azure DevOps
    ADO_ORGANIZATION = os.getenv('ADO_ORGANIZATION', '')
    ADO_PROJECT = os.getenv('ADO_PROJECT', '')
    ADO_PAT = os.getenv('ADO_PAT', '')
    ADO_TEAM = os.getenv('ADO_TEAM', '')  # Optional: filter by team/area path
    ADO_BASE_URL = f"https://dev.azure.com/{ADO_ORGANIZATION}"
    
    # Database
    DB_PATH = os.getenv('DB_PATH', './data/ado_data.db')
    
    # Sync Settings
    SYNC_INTERVAL_MINUTES = int(os.getenv('SYNC_INTERVAL_MINUTES', 60))
    
    @staticmethod
    def validate():
        """Validate required configuration."""
        if not Config.ADO_ORGANIZATION:
            raise ValueError("ADO_ORGANIZATION not set in .env")
        if not Config.ADO_PROJECT:
            raise ValueError("ADO_PROJECT not set in .env")
        if not Config.ADO_PAT:
            raise ValueError("ADO_PAT not set in .env")
        return True
