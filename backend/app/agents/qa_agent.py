from typing import Dict, List
from datetime import datetime
import google.generativeai as genai
from app.connectors.crm_connector import crm_connector
from app.connectors.email_connector import email_connector
from app.connectors.calendar_connector import calendar_connector
from app.utils.config import config

class QAAgent:
    """Agent responsible for answering broker questions using live data"""
    
    def __init__(self):
        genai.configure(api_key=config.GOOGLE_API_KEY)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
        self.name = "QA Agent"

    
    def _search_policies(self, query: str) -> str:
        """Tool: Search policies"""
        policies = crm_connector.search_by_client(query)
        if not policies:
            return f"No policies found for query: {query}"
        
        result = f"Found {len(policies)} policies:\n"
        for p in policies[:5]:
            result += f"- {p.policy_id}: {p.client_name}, ${p.premium:,.0f}, expires {p.expiry_date}\n"
        
        return result
    
    def _search_emails(self, query: str) -> str:
        """Tool: Search emails"""
        emails = email_connector.search_emails(query)
        if not emails:
            return f"No emails found for query: {query}"
        
        result = f"Found {len(emails)} emails:\n"
        for e in emails[:5]:
            result += f"- [{e.date}] {e.subject}: {e.body_snippet[:80]}...\n"
        
        return result
    
    def _get_policy_details(self, policy_id: str) -> str:
        """Tool: Get policy details"""
        policy = crm_connector.get_policy_by_id(policy_id)
        if not policy:
            return f"Policy {policy_id} not found"
        
        return f"""Policy Details:
- ID: {policy.policy_id}
- Client: {policy.client_name}
- Premium: ${policy.premium:,.2f}
- Expiry: {policy.expiry_date}
- Carrier: {policy.carrier}
- Type: {policy.policy_type}
- Status: {policy.status}
"""
    
    def answer_question(self, question: str) -> Dict:
        """Answer broker questions using live connector data"""
        print(f"\n🤖 {self.name}: Processing question: {question}")
        
        # Determine which tools to use based on question
        context = self._gather_context(question)
        
        # Generate answer using GenAI
        prompt = f"""You are an expert insurance broker assistant with access to live data systems.

BROKER QUESTION: {question}

RETRIEVED DATA:
{context}

Provide a clear, concise answer based ONLY on the retrieved data above.
- If you don't have enough information, say so clearly
- Cite specific sources (e.g., "According to Policy #P001 from CRM...")
- Be specific with numbers, dates, and details
- Keep the answer professional and actionable

Answer:"""
        
        try:
            response = self.model.generate_content(prompt)
            answer_text = response.text
        except Exception as e:
            answer_text = f"Based on the available data: {context[:200]}..."
        
        # Calculate confidence based on data availability
        confidence = self._calculate_confidence(context)
        
        # Extract sources
        sources = self._extract_sources(context)
        
        print(f"✓ {self.name}: Answer generated (confidence: {confidence}%)")
        
        return {
            "question": question,
            "answer": answer_text,
            "confidence": confidence,
            "sources": sources,
            "timestamp": datetime.now().isoformat()
        }
    
    def _gather_context(self, question: str) -> str:
        """Gather relevant context from connectors based on question"""
        context_parts = []
        
        # Detect keywords and fetch relevant data
        question_lower = question.lower()
        
        # Check for policy-related queries
        if any(word in question_lower for word in ['policy', 'client', 'renewal', 'expiry', 'premium']):
            # Try to extract policy ID or client name
            words = question.split()
            for word in words:
                if word.startswith('P') and len(word) == 4:  # Policy ID pattern
                    policy = crm_connector.get_policy_by_id(word)
                    if policy:
                        context_parts.append(f"[CRM Data] {self._get_policy_details(word)}")
                        # Get related emails
                        emails = email_connector.get_emails_by_policy(word)
                        if emails:
                            context_parts.append(f"[Email Data] Found {len(emails)} related emails")
                            for e in emails[:3]:
                                context_parts.append(f"  - [{e.date}] {e.subject}")
        
        # Check for email queries
        if any(word in question_lower for word in ['email', 'communication', 'contact']):
            # Extract key terms
            key_terms = [w for w in question.split() if len(w) > 4]
            if key_terms:
                search_result = self._search_emails(' '.join(key_terms[:3]))
                context_parts.append(f"[Email Search] {search_result}")
        
        # Check for general queries
        if 'how many' in question_lower or 'list' in question_lower:
            if 'renew' in question_lower:
                policies = crm_connector.get_expiring_policies(90)
                context_parts.append(f"[CRM Data] {len(policies)} policies expiring in next 90 days")
        
        # If no specific context found, provide summary
        if not context_parts:
            all_policies = crm_connector.get_all_policies()
            context_parts.append(f"[CRM Data] Total {len(all_policies)} policies in system")
            recent_emails = email_connector.get_recent_emails(5)
            context_parts.append(f"[Email Data] {len(recent_emails)} recent communications")
        
        return "\n\n".join(context_parts)
    
    def _calculate_confidence(self, context: str) -> float:
        """Calculate confidence score based on available data"""
        # Simple heuristic based on context length and data sources
        if not context or len(context) < 50:
            return 40.0
        
        sources_found = 0
        if '[CRM Data]' in context:
            sources_found += 1
        if '[Email' in context:
            sources_found += 1
        if '[Calendar' in context:
            sources_found += 1
        
        # Base confidence on data richness
        base_confidence = 50
        base_confidence += sources_found * 15
        base_confidence += min(len(context) / 50, 20)  # More data = higher confidence
        
        return min(round(base_confidence, 1), 95.0)  # Cap at 95%
    
    def _extract_sources(self, context: str) -> List[Dict]:
        """Extract source citations from context"""
        sources = []
        
        if '[CRM Data]' in context:
            sources.append({
                "system": "Salesforce CRM",
                "type": "Policy Data",
                "record_count": context.count('Policy #')
            })
        
        if '[Email' in context:
            sources.append({
                "system": "Outlook Email",
                "type": "Communications",
                "record_count": context.count('Email #')
            })
        
        if '[Calendar' in context:
            sources.append({
                "system": "Outlook Calendar",
                "type": "Meetings",
                "record_count": context.count('Event #')
            })
        
        return sources

# Global instance
qa_agent = QAAgent()
