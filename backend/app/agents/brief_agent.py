from typing import Dict, List
from datetime import datetime
import google.generativeai as genai
from app.connectors.crm_connector import crm_connector
from app.connectors.email_connector import email_connector
from app.connectors.calendar_connector import calendar_connector
from app.models.schemas import Brief
from app.utils.config import config

class BriefGeneratorAgent:
    """Agent responsible for generating one-page renewal briefs"""
    
    def __init__(self):
        genai.configure(api_key=config.GOOGLE_API_KEY)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
        self.name = "Brief Generator Agent"
    
    def generate_brief(self, policy_id: str) -> Brief:
        """Generate comprehensive one-page renewal brief"""
        print(f"\n🤖 {self.name}: Generating brief for policy {policy_id}...")
        
        # Gather data from all connectors
        policy = crm_connector.get_policy_by_id(policy_id)
        if not policy:
            raise ValueError(f"Policy {policy_id} not found")
        
        emails = email_connector.get_emails_by_policy(policy_id)
        events = calendar_connector.get_events_by_policy(policy_id)
        
        # Build context for LLM
        email_context = "\n".join([
            f"- [{e.date}] {e.subject}: {e.body_snippet[:100]}..."
            for e in emails[:5]
        ]) if emails else "No recent communications found."
        
        event_context = "\n".join([
            f"- [{e.date}] {e.title} with {', '.join(e.attendees[:3])}"
            for e in events[:3]
        ]) if events else "No upcoming meetings scheduled."
        
        # Generate brief using GenAI
        prompt = f"""You are an expert insurance broker assistant. Generate a concise, professional one-page renewal brief.

POLICY INFORMATION:
- Policy ID: {policy.policy_id}
- Client: {policy.client_name}
- Carrier: {policy.carrier}
- Policy Type: {policy.policy_type}
- Premium: ${policy.premium:,.2f}
- Expiry Date: {policy.expiry_date}
- Status: {policy.status}

RECENT COMMUNICATIONS:
{email_context}

UPCOMING MEETINGS:
{event_context}

Generate a structured brief with these sections:
1. EXECUTIVE SUMMARY (2-3 sentences)
2. KEY FACTS (bullet points)
3. RECENT ACTIVITY (summary of communications)
4. RISK ASSESSMENT (potential issues or opportunities)
5. RECOMMENDED NEXT ACTIONS (3-4 specific actions)

Keep it professional, concise, and action-oriented. Focus on business value.
"""
        
        try:
            response = self.model.generate_content(prompt)
            brief_text = response.text
        except Exception as e:
            brief_text = f"Brief for {policy.client_name} - Policy {policy.policy_id}\n\nEXECUTIVE SUMMARY\nRenewal for {policy.policy_type} policy expiring {policy.expiry_date}.\n\nRECOMMENDED ACTIONS\n1. Review policy details\n2. Contact client\n3. Prepare renewal proposal"
        
        # Extract recommended actions
        actions = self._extract_actions(brief_text)
        
        # Build sources list
        sources = [
            {"system": "CRM", "record_id": policy.policy_id, "type": "Policy Data"},
            *[{"system": "Email", "record_id": e.email_id, "type": "Communication"} for e in emails[:3]],
            *[{"system": "Calendar", "record_id": e.event_id, "type": "Meeting"} for e in events[:2]]
        ]
        
        brief = Brief(
            policy_id=policy.policy_id,
            client_name=policy.client_name,
            policy_details={
                "carrier": policy.carrier,
                "policy_type": policy.policy_type,
                "premium": policy.premium,
                "expiry_date": policy.expiry_date,
                "status": policy.status
            },
            recent_communications=[
                {
                    "date": e.date,
                    "subject": e.subject,
                    "snippet": e.body_snippet[:150],
                    "source": e.source
                } for e in emails[:5]
            ],
            upcoming_meetings=[
                {
                    "date": e.date,
                    "title": e.title,
                    "attendees": e.attendees,
                    "source": e.source
                } for e in events[:3]
            ],
            recommended_actions=actions,
            sources=sources,
            generated_at=datetime.now().isoformat()
        )
        
        print(f"✓ {self.name}: Brief generated successfully")
        return brief
    
    def _extract_actions(self, brief_text: str) -> List[str]:
        """Extract recommended actions from brief text"""
        # Simple extraction - look for numbered actions
        actions = []
        lines = brief_text.split('\n')
        in_actions_section = False
        
        for line in lines:
            if 'RECOMMENDED' in line.upper() or 'NEXT ACTIONS' in line.upper():
                in_actions_section = True
                continue
            
            if in_actions_section and line.strip():
                # Remove numbering and clean
                clean_line = line.strip().lstrip('0123456789.-) ')
                if clean_line and len(clean_line) > 10:
                    actions.append(clean_line)
                
                if len(actions) >= 5:
                    break
        
        # Fallback actions if extraction fails
        if not actions:
            actions = [
                "Schedule renewal discussion call with client",
                "Request updated information from carrier",
                "Prepare renewal proposal with multiple options",
                "Review claims history and risk factors"
            ]
        
        return actions[:5]

# Global instance
brief_agent = BriefGeneratorAgent()
