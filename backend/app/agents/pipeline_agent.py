from typing import List, Dict
from datetime import datetime
import google.generativeai as genai
from app.connectors.crm_connector import crm_connector
from app.connectors.email_connector import email_connector
from app.models.schemas import PolicyRecord
from app.utils.config import config

class PipelineAgent:
    """Agent responsible for populating and managing renewal pipeline"""
    
    def __init__(self):
        # Configure Google GenAI
        genai.configure(api_key=config.GOOGLE_API_KEY)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
        self.name = "Pipeline Agent"
    
    def calculate_priority_score(self, policy: PolicyRecord, email_count: int) -> float:
        """Calculate priority score based on multiple factors"""
        score = 0.0
        
        # Premium factor (30%)
        if policy.premium > 100000:
            score += 30
        elif policy.premium > 50000:
            score += 20
        else:
            score += 10
        
        # Time to expiry factor (25%)
        from datetime import datetime
        try:
            expiry = datetime.strptime(policy.expiry_date, '%Y-%m-%d')
            days_to_expiry = (expiry - datetime.now()).days
            
            if days_to_expiry <= 30:
                score += 25
            elif days_to_expiry <= 60:
                score += 20
            elif days_to_expiry <= 90:
                score += 15
            else:
                score += 10
        except:
            score += 10
        
        # Email engagement factor (20%)
        if email_count > 5:
            score += 20
        elif email_count > 2:
            score += 15
        else:
            score += 5
        
        # Status factor (15%)
        if policy.status == "Active":
            score += 15
        else:
            score += 5
        
        # Policy type factor (10%)
        if policy.policy_type in ["Commercial", "Enterprise"]:
            score += 10
        else:
            score += 5
        
        return round(score, 2)
    
    def populate_pipeline(self, days: int = 90, filter_status: str = None) -> List[Dict]:
        """Populate renewal pipeline with policies expiring within N days"""
        print(f"\n🤖 {self.name}: Populating renewal pipeline...")
        
        # Fetch expiring policies from CRM
        policies = crm_connector.get_expiring_policies(days=days)
        
        # Apply filters
        if filter_status:
            policies = [p for p in policies if p.status == filter_status]
        
        # Enrich with priority scores
        pipeline_records = []
        for policy in policies:
            # Get related emails
            emails = email_connector.get_emails_by_policy(policy.policy_id)
            email_count = len(emails)
            
            # Calculate priority
            priority_score = self.calculate_priority_score(policy, email_count)
            
            pipeline_records.append({
                "policy_id": policy.policy_id,
                "client_name": policy.client_name,
                "expiry_date": policy.expiry_date,
                "premium": policy.premium,
                "status": policy.status,
                "carrier": policy.carrier,
                "policy_type": policy.policy_type,
                "priority_score": priority_score,
                "email_count": email_count,
                "source": policy.source
            })
        
        # Sort by priority
        pipeline_records.sort(key=lambda x: x['priority_score'], reverse=True)
        
        print(f"✓ {self.name}: Found {len(pipeline_records)} renewals")
        return pipeline_records
    
    def explain_priority(self, policy_id: str, pipeline: List[Dict]) -> Dict:
        """Explain priority score for a specific policy"""
        policy_data = next((p for p in pipeline if p['policy_id'] == policy_id), None)
        
        if not policy_data:
            return {"error": "Policy not found"}
        
        # Use GenAI to generate human-readable explanation
        prompt = f"""You are an insurance renewal prioritization expert. 
        Explain why this policy has a priority score of {policy_data['priority_score']}/100.
        
        Policy Details:
        - Client: {policy_data['client_name']}
        - Premium: ${policy_data['premium']:,.2f}
        - Expiry: {policy_data['expiry_date']}
        - Policy Type: {policy_data['policy_type']}
        - Email Interactions: {policy_data['email_count']}
        - Status: {policy_data['status']}
        
        Provide a brief, clear explanation of the priority factors (2-3 sentences).
        Focus on business impact and urgency.
        """
        
        try:
            response = self.model.generate_content(prompt)
            explanation = response.text
        except Exception as e:
            explanation = f"Priority score is {policy_data['priority_score']}/100 based on premium value, time to expiry, and engagement level."
        
        return {
            "policy_id": policy_id,
            "priority_score": policy_data['priority_score'],
            "explanation": explanation,
            "factors": {
                "premium_at_risk": policy_data['premium'],
                "days_to_expiry": policy_data['expiry_date'],
                "engagement_level": policy_data['email_count'],
                "policy_type": policy_data['policy_type']
            }
        }

# Global instance
pipeline_agent = PipelineAgent()
