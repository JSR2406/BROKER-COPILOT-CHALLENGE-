import pandas as pd
from typing import List, Optional
from app.utils.config import config
from app.models.schemas import CalendarEvent

class CalendarConnector:
    """Simulates connection to Calendar system via CSV"""
    
    def __init__(self):
        self.source_name = "Outlook Calendar"
        self.data = None
        self._load_data()
    
    def _load_data(self):
        """Load calendar events from CSV"""
        try:
            self.data = pd.read_csv(config.CALENDAR_CSV)
            print(f"✓ Calendar Connector: Loaded {len(self.data)} events")
        except Exception as e:
            print(f"✗ Calendar Connector Error: {e}")
            self.data = pd.DataFrame()
    
    def get_events_by_policy(self, policy_id: str) -> List[CalendarEvent]:
        """Get calendar events for a policy"""
        events = self.data[self.data['policy_id'] == policy_id]
        
        records = []
        for _, row in events.iterrows():
            attendees = row['attendees'].split(';') if pd.notna(row['attendees']) else []
            records.append(CalendarEvent(
                event_id=row['event_id'],
                title=row['title'],
                date=row['date'],
                attendees=attendees,
                notes=row.get('notes'),
                policy_id=row['policy_id'],
                source=f"{self.source_name} - Event #{row['event_id']}"
            ))
        return records
    
    def get_upcoming_events(self, days: int = 30) -> List[CalendarEvent]:
        """Get upcoming events"""
        from datetime import datetime, timedelta
        
        cutoff_date = (datetime.now() + timedelta(days=days)).strftime('%Y-%m-%d')
        upcoming = self.data[self.data['date'] <= cutoff_date]
        
        records = []
        for _, row in upcoming.iterrows():
            attendees = row['attendees'].split(';') if pd.notna(row['attendees']) else []
            records.append(CalendarEvent(
                event_id=row['event_id'],
                title=row['title'],
                date=row['date'],
                attendees=attendees,
                notes=row.get('notes'),
                policy_id=row.get('policy_id'),
                source=f"{self.source_name} - Event #{row['event_id']}"
            ))
        return records

# Global instance
calendar_connector = CalendarConnector()
