import requests
import base64
from datetime import datetime
from typing import List, Dict, Any
import json

class ADOConnector:
    """Connector for Azure DevOps REST API."""
    
    def __init__(self, organization: str, project: str, pat: str, team: str = ''):
        self.organization = organization
        self.project = project
        self.pat = pat
        self.team = team
        self.base_url = f"https://dev.azure.com/{organization}"
        self.api_version = "7.1"
        self._setup_auth()
    
    def _setup_auth(self):
        """Setup Basic Auth with PAT."""
        auth_string = f":{self.pat}"
        auth_bytes = auth_string.encode('ascii')
        auth_b64 = base64.b64encode(auth_bytes).decode('ascii')
        self.headers = {
            'Authorization': f'Basic {auth_b64}',
            'Content-Type': 'application/json'
        }
    
    def get_work_items(self) -> List[Dict[str, Any]]:
        """Fetch all work items from the project."""
        try:
            # Use WIQL to get work items
            query = f"SELECT [System.Id] FROM workitems WHERE [System.TeamProject] = '{self.project}'"
            
            # Add team filter if specified (team name matches area path)
            if self.team:
                query += f" AND [System.AreaPath] UNDER '{self.project}\\\\{self.team}'"
            
            wiql_query = {"query": query}
            
            url = f"{self.base_url}/{self.project}/_apis/wit/wiql?api-version={self.api_version}"
            response = requests.post(url, headers=self.headers, json=wiql_query)
            response.raise_for_status()
            
            query_result = response.json()
            work_item_ids = [item['id'] for item in query_result.get('workItems', [])]
            
            if not work_item_ids:
                return []
            
            # Fetch detailed information for each work item
            ids_str = ','.join(map(str, work_item_ids))
            detail_url = f"{self.base_url}/{self.project}/_apis/wit/workitems?ids={ids_str}&api-version={self.api_version}"
            detail_response = requests.get(detail_url, headers=self.headers)
            detail_response.raise_for_status()
            
            work_items_data = detail_response.json()
            return self._parse_work_items(work_items_data.get('value', []))
        
        except Exception as e:
            print(f"Error fetching work items: {e}")
            raise
    
    def _parse_work_items(self, items: List[Dict]) -> List[Dict[str, Any]]:
        """Parse and normalize work items data."""
        parsed_items = []
        
        for item in items:
            fields = item.get('fields', {})
            
            parsed_item = {
                'id': item.get('id'),
                'title': fields.get('System.Title', ''),
                'type': fields.get('System.WorkItemType', ''),
                'state': fields.get('System.State', ''),
                'assigned_to': fields.get('System.AssignedTo', '').split('<')[0].strip() if fields.get('System.AssignedTo') else None,
                'created_date': fields.get('System.CreatedDate'),
                'changed_date': fields.get('System.ChangedDate'),
                'closed_date': fields.get('Microsoft.VSTS.Common.ClosedDate'),
                'priority': fields.get('Microsoft.VSTS.Common.Priority'),
                'severity': fields.get('Microsoft.VSTS.Common.Severity'),
                'area_path': fields.get('System.AreaPath', ''),
                'iteration_path': fields.get('System.IterationPath', ''),
                'tags': fields.get('System.Tags', ''),
                'description': fields.get('System.Description', '')
            }
            
            parsed_items.append(parsed_item)
        
        return parsed_items
    
    def calculate_project_metrics(self, work_items: List[Dict]) -> Dict[str, Any]:
        """Calculate project-level metrics from work items."""
        total = len(work_items)
        
        by_state = {}
        by_type = {}
        
        for item in work_items:
            state = item.get('state', 'Unknown')
            item_type = item.get('type', 'Unknown')
            
            by_state[state] = by_state.get(state, 0) + 1
            by_type[item_type] = by_type.get(item_type, 0) + 1
        
        closed_count = by_state.get('Closed', 0) + by_state.get('Done', 0)
        active_count = total - closed_count
        completed_pct = (closed_count / total * 100) if total > 0 else 0
        
        return {
            'metric_date': datetime.now().date(),
            'total_work_items': total,
            'active_work_items': active_count,
            'closed_work_items': closed_count,
            'bugs_count': by_type.get('Bug', 0),
            'features_count': by_type.get('Feature', 0),
            'tasks_count': by_type.get('Task', 0),
            'completed_percentage': round(completed_pct, 2)
        }
    
    def test_connection(self) -> bool:
        """Test connection to Azure DevOps."""
        try:
            url = f"{self.base_url}/{self.project}/_apis/projects?api-version={self.api_version}"
            response = requests.get(url, headers=self.headers)
            return response.status_code == 200
        except Exception as e:
            print(f"Connection test failed: {e}")
            return False
