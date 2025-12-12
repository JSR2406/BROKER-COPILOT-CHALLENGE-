import pandas as pd
from typing import List, Optional
from app.utils.config import config
from app.models.schemas import EmailRecord

class EmailConnector:
    """Simulates connection to Email system via CSV"""
    
    def __init__(self):
        self.source_name = "Outlook Email"
        self.data = None
        self._load_data()
    
    def _load_data(self):
        """Load emails from CSV"""
        try:
            self.data = pd.read_csv(config.EMAILS_CSV)
            print(f"✓ Email Connector: Loaded {len(self.data)} emails")
        except Exception as e:
            print(f"✗ Email Connector Error: {e}")
            self.data = pd.DataFrame()
    
    def get_emails_by_policy(self, policy_id: str) -> List[EmailRecord]:
        """Get emails related to a policy"""
        emails = self.data[self.data['policy_id'] == policy_id]
        
        records = []
        for _, row in emails.iterrows():
            records.append(EmailRecord(
                email_id=row['email_id'],
                subject=row['subject'],
                date=row['date'],
                from_address=row['from_address'],
                to_address=row['to_address'],
                body_snippet=row['body_snippet'],
                policy_id=row['policy_id'],
                source=f"{self.source_name} - Email #{row['email_id']}"
            ))
        return records
    
    def get_recent_emails(self, limit: int = 10) -> List[EmailRecord]:
        """Get most recent emails"""
        recent = self.data.sort_values('date', ascending=False).head(limit)
        
        records = []
        for _, row in recent.iterrows():
            records.append(EmailRecord(
                email_id=row['email_id'],
                subject=row['subject'],
                date=row['date'],
                from_address=row['from_address'],
                to_address=row['to_address'],
                body_snippet=row['body_snippet'],
                policy_id=row.get('policy_id'),
                source=f"{self.source_name} - Email #{row['email_id']}"
            ))
        return records
    
    def search_emails(self, query: str) -> List[EmailRecord]:
        """Search emails by content"""
        results = self.data[
            self.data['subject'].str.contains(query, case=False, na=False) |
            self.data['body_snippet'].str.contains(query, case=False, na=False)
        ]
        
        records = []
        for _, row in results.iterrows():
            records.append(EmailRecord(
                email_id=row['email_id'],
                subject=row['subject'],
                date=row['date'],
                from_address=row['from_address'],
                to_address=row['to_address'],
                body_snippet=row['body_snippet'],
                policy_id=row.get('policy_id'),
                source=f"{self.source_name} - Email #{row['email_id']}"
            ))
        return records

# Global instance
email_connector = EmailConnector()
