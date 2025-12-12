import pandas as pd
from typing import List, Optional
from app.utils.config import config
from app.models.schemas import PolicyRecord

class CRMConnector:
    """Simulates connection to CRM system via CSV"""
    
    def __init__(self):
        self.source_name = "Salesforce CRM"
        self.data = None
        self._load_data()
    
    def _load_data(self):
        """Load policies from CSV"""
        try:
            self.data = pd.read_csv(config.POLICIES_CSV)
            print(f"✓ CRM Connector: Loaded {len(self.data)} policies")
        except Exception as e:
            print(f"✗ CRM Connector Error: {e}")
            self.data = pd.DataFrame()
    
    def get_all_policies(self) -> List[PolicyRecord]:
        """Fetch all policies"""
        records = []
        for _, row in self.data.iterrows():
            records.append(PolicyRecord(
                policy_id=row['policy_id'],
                client_name=row['client_name'],
                expiry_date=row['expiry_date'],
                premium=float(row['premium']),
                status=row['status'],
                carrier=row['carrier'],
                policy_type=row['policy_type'],
                source=f"{self.source_name} - Record #{row['policy_id']}"
            ))
        return records
    
    def get_policy_by_id(self, policy_id: str) -> Optional[PolicyRecord]:
        """Fetch specific policy"""
        policy_data = self.data[self.data['policy_id'] == policy_id]
        if policy_data.empty:
            return None
        
        row = policy_data.iloc[0]
        return PolicyRecord(
            policy_id=row['policy_id'],
            client_name=row['client_name'],
            expiry_date=row['expiry_date'],
            premium=float(row['premium']),
            status=row['status'],
            carrier=row['carrier'],
            policy_type=row['policy_type'],
            source=f"{self.source_name} - Record #{row['policy_id']}"
        )
    
    def get_expiring_policies(self, days: int = 90) -> List[PolicyRecord]:
        """Get policies expiring within N days"""
        from datetime import datetime, timedelta
        
        cutoff_date = (datetime.now() + timedelta(days=days)).strftime('%Y-%m-%d')
        expiring = self.data[self.data['expiry_date'] <= cutoff_date]
        
        records = []
        for _, row in expiring.iterrows():
            records.append(PolicyRecord(
                policy_id=row['policy_id'],
                client_name=row['client_name'],
                expiry_date=row['expiry_date'],
                premium=float(row['premium']),
                status=row['status'],
                carrier=row['carrier'],
                policy_type=row['policy_type'],
                source=f"{self.source_name} - Record #{row['policy_id']}"
            ))
        return records
    
    def search_by_client(self, client_name: str) -> List[PolicyRecord]:
        """Search policies by client name"""
        results = self.data[self.data['client_name'].str.contains(client_name, case=False, na=False)]
        
        records = []
        for _, row in results.iterrows():
            records.append(PolicyRecord(
                policy_id=row['policy_id'],
                client_name=row['client_name'],
                expiry_date=row['expiry_date'],
                premium=float(row['premium']),
                status=row['status'],
                carrier=row['carrier'],
                policy_type=row['policy_type'],
                source=f"{self.source_name} - Record #{row['policy_id']}"
            ))
        return records

# Global instance
crm_connector = CRMConnector()
