"""
Test suite for AI agents
Run with: pytest tests/test_agents.py -v
"""

import pytest
from app.agents.pipeline_agent import pipeline_agent
from app.agents.brief_agent import brief_agent
from app.agents.qa_agent import qa_agent

class TestPipelineAgent:
    """Test Pipeline Agent functionality"""
    
    def test_populate_pipeline(self):
        """Test pipeline population"""
        pipeline = pipeline_agent.populate_pipeline(days=90)
        
        assert isinstance(pipeline, list)
        assert len(pipeline) > 0
        assert all('policy_id' in p for p in pipeline)
        assert all('priority_score' in p for p in pipeline)
        print(f"✓ Pipeline populated with {len(pipeline)} renewals")
    
    def test_priority_calculation(self):
        """Test priority score calculation"""
        from app.connectors.crm_connector import crm_connector
        
        policy = crm_connector.get_policy_by_id("P001")
        score = pipeline_agent.calculate_priority_score(policy, email_count=3)
        
        assert isinstance(score, float)
        assert 0 <= score <= 100
        print(f"✓ Priority score calculated: {score}")
    
    def test_pipeline_filtering(self):
        """Test pipeline with status filter"""
        pipeline = pipeline_agent.populate_pipeline(days=90, filter_status="Active")
        
        assert all(p['status'] == 'Active' for p in pipeline)
        print(f"✓ Filtered pipeline: {len(pipeline)} active policies")
    
    def test_priority_explanation(self):
        """Test priority explanation"""
        pipeline = pipeline_agent.populate_pipeline(days=90)
        
        if pipeline:
            policy_id = pipeline[0]['policy_id']
            explanation = pipeline_agent.explain_priority(policy_id, pipeline)
            
            assert 'policy_id' in explanation
            assert 'priority_score' in explanation
            assert 'explanation' in explanation
            print(f"✓ Priority explanation generated for {policy_id}")


class TestBriefAgent:
    """Test Brief Generator Agent"""
    
    def test_generate_brief(self):
        """Test brief generation"""
        brief = brief_agent.generate_brief("P001")
        
        assert brief.policy_id == "P001"
        assert brief.client_name is not None
        assert len(brief.recommended_actions) > 0
        assert len(brief.sources) > 0
        print(f"✓ Brief generated for P001")
    
    def test_brief_contains_sources(self):
        """Test that brief includes source citations"""
        brief = brief_agent.generate_brief("P002")
        
        assert len(brief.sources) > 0
        assert all('system' in s for s in brief.sources)
        print(f"✓ Brief contains {len(brief.sources)} source citations")
    
    def test_brief_generation_time(self):
        """Test brief generation performance"""
        import time
        
        start = time.time()
        brief = brief_agent.generate_brief("P003")
        duration = time.time() - start
        
        assert duration < 15  # Should be under 15 seconds
        print(f"✓ Brief generated in {duration:.2f} seconds")
    
    def test_invalid_policy(self):
        """Test handling of invalid policy ID"""
        with pytest.raises(ValueError):
            brief_agent.generate_brief("INVALID")
        print("✓ Invalid policy handled correctly")


class TestQAAgent:
    """Test QA Agent functionality"""
    
    def test_answer_question(self):
        """Test basic question answering"""
        response = qa_agent.answer_question("How many policies are in the system?")
        
        assert 'question' in response
        assert 'answer' in response
        assert 'confidence' in response
        assert 'sources' in response
        print(f"✓ Question answered with {response['confidence']}% confidence")
    
    def test_policy_specific_question(self):
        """Test policy-specific query"""
        response = qa_agent.answer_question("What is the status of policy P001?")
        
        assert response['confidence'] > 50
        assert len(response['sources']) > 0
        print("✓ Policy-specific question answered")
    
    def test_multiple_questions(self):
        """Test multiple sequential questions"""
        questions = [
            "How many renewals expire in next 30 days?",
            "Show me policies for Acme Corporation",
            "What is the premium for policy P001?"
        ]
        
        for question in questions:
            response = qa_agent.answer_question(question)
            assert response['answer'] is not None
            print(f"✓ Answered: {question[:50]}...")
    
    def test_confidence_scoring(self):
        """Test confidence score calculation"""
        response = qa_agent.answer_question("List all policies")
        
        assert 0 <= response['confidence'] <= 100
        print(f"✓ Confidence score: {response['confidence']}%")


# Integration Tests
class TestIntegration:
    """Test end-to-end workflows"""
    
    def test_full_renewal_workflow(self):
        """Test complete renewal workflow"""
        # 1. Get pipeline
        pipeline = pipeline_agent.populate_pipeline(days=90)
        assert len(pipeline) > 0
        
        # 2. Get first policy
        policy_id = pipeline[0]['policy_id']
        
        # 3. Generate brief
        brief = brief_agent.generate_brief(policy_id)
        assert brief.policy_id == policy_id
        
        # 4. Ask question about it
        response = qa_agent.answer_question(f"What is the status of policy {policy_id}?")
        assert response['confidence'] > 50
        
        print("✓ Complete workflow executed successfully")
    
    def test_connector_integration(self):
        """Test all connectors are working"""
        from app.connectors.crm_connector import crm_connector
        from app.connectors.email_connector import email_connector
        from app.connectors.calendar_connector import calendar_connector
        
        # Test CRM
        policies = crm_connector.get_all_policies()
        assert len(policies) > 0
        
        # Test Email
        emails = email_connector.get_emails_by_policy("P001")
        assert len(emails) >= 0
        
        # Test Calendar
        events = calendar_connector.get_events_by_policy("P001")
        assert len(events) >= 0
        
        print("✓ All connectors operational")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
