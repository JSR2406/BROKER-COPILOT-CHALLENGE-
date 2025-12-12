"""
API endpoint tests
Run with: pytest tests/test_api.py -v
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

class TestHealthEndpoints:
    """Test health and status endpoints"""
    
    def test_root_endpoint(self):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
        print("✓ Root endpoint working")
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "connectors" in data
        print("✓ Health check passed")


class TestPipelineEndpoints:
    """Test pipeline API endpoints"""
    
    def test_get_pipeline(self):
        """Test GET /api/pipeline"""
        response = client.get("/api/pipeline?days=90")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "renewals" in data
        assert "count" in data
        print(f"✓ Pipeline returned {data['count']} renewals")
    
    def test_get_pipeline_with_filters(self):
        """Test pipeline with filters"""
        response = client.get("/api/pipeline?days=30&status=Active")
        assert response.status_code == 200
        
        data = response.json()
        renewals = data["renewals"]
        assert all(r["status"] == "Active" for r in renewals)
        print(f"✓ Filtered pipeline: {len(renewals)} active renewals")
    
    def test_priority_explanation(self):
        """Test priority explanation endpoint"""
        response = client.get("/api/pipeline/priority/P001")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "data" in data
        print("✓ Priority explanation retrieved")


class TestBriefEndpoints:
    """Test brief generation endpoints"""
    
    def test_generate_brief(self):
        """Test POST /api/brief/{policy_id}"""
        response = client.post("/api/brief/P001")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "brief" in data
        
        brief = data["brief"]
        assert brief["policy_id"] == "P001"
        assert len(brief["sources"]) > 0
        print("✓ Brief generated successfully")
    
    def test_brief_invalid_policy(self):
        """Test brief generation with invalid policy"""
        response = client.post("/api/brief/INVALID")
        assert response.status_code == 404
        print("✓ Invalid policy handled correctly")
    
    def test_brief_contains_all_sections(self):
        """Test brief has all required sections"""
        response = client.post("/api/brief/P002")
        data = response.json()
        brief = data["brief"]
        
        assert "policy_details" in brief
        assert "recent_communications" in brief
        assert "upcoming_meetings" in brief
        assert "recommended_actions" in brief
        assert "sources" in brief
        print("✓ Brief contains all required sections")


class TestQAEndpoints:
    """Test QA endpoints"""
    
    def test_ask_question(self):
        """Test POST /api/qa"""
        payload = {"question": "How many policies are in the system?"}
        response = client.post("/api/qa", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "data" in data
        
        qa_data = data["data"]
        assert "answer" in qa_data
        assert "confidence" in qa_data
        assert "sources" in qa_data
        print(f"✓ Question answered with {qa_data['confidence']}% confidence")
    
    def test_multiple_questions(self):
        """Test multiple QA requests"""
        questions = [
            "What is the status of policy P001?",
            "Show me renewals expiring soon",
            "List policies for Acme Corporation"
        ]
        
        for question in questions:
            payload = {"question": question}
            response = client.post("/api/qa", json=payload)
            assert response.status_code == 200
            print(f"✓ Answered: {question[:40]}...")


class TestAnalyticsEndpoints:
    """Test analytics endpoints"""
    
    def test_analytics_summary(self):
        """Test GET /api/analytics/summary"""
        response = client.get("/api/analytics/summary")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        metrics = data["metrics"]
        
        assert "total_renewals" in metrics
        assert "high_priority_count" in metrics
        assert "total_premium_at_risk" in metrics
        assert "next_30_days" in metrics
        print("✓ Analytics summary retrieved")
    
    def test_metrics_calculations(self):
        """Test metric calculations"""
        response = client.get("/api/analytics/summary")
        metrics = response.json()["metrics"]
        
        # Verify logical relationships
        assert metrics["high_priority_count"] <= metrics["total_renewals"]
        assert metrics["total_premium_at_risk"] > 0
        print("✓ Metrics calculations validated")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
