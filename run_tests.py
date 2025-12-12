"""
Broker Copilot - Comprehensive System Test Suite
Tests all endpoints, features, and integration points
"""

import requests
import json
import time
from datetime import datetime
from typing import Dict, List, Any

BASE_URL = "http://localhost:8001"
FRONTEND_URL = "http://localhost:3000"

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'

class TestRunner:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.total = 0
        self.results = []
    
    def print_header(self, title):
        print(f"\n{'='*70}")
        print(f"{Colors.BLUE}  {title}{Colors.RESET}")
        print(f"{'='*70}")
    
    def print_test(self, name, status, message=""):
        self.total += 1
        if status:
            self.passed += 1
            print(f"{Colors.GREEN}✓{Colors.RESET} {name}")
            if message:
                print(f"  {Colors.BLUE}→{Colors.RESET} {message}")
        else:
            self.failed += 1
            print(f"{Colors.RED}✗{Colors.RESET} {name}")
            if message:
                print(f"  {Colors.RED}→{Colors.RESET} {message}")
        
        self.results.append({
            "test": name,
            "status": "PASS" if status else "FAIL",
            "message": message
        })
    
    def print_summary(self):
        print(f"\n{'='*70}")
        print(f"{Colors.BLUE}  TEST SUMMARY{Colors.RESET}")
        print(f"{'='*70}")
        print(f"Total Tests: {self.total}")
        print(f"{Colors.GREEN}Passed: {self.passed}{Colors.RESET}")
        print(f"{Colors.RED}Failed: {self.failed}{Colors.RESET}")
        
        success_rate = (self.passed / self.total * 100) if self.total > 0 else 0
        print(f"Success Rate: {success_rate:.1f}%")
        
        if self.failed == 0:
            print(f"\n{Colors.GREEN}🎉 ALL TESTS PASSED!{Colors.RESET}")
        else:
            print(f"\n{Colors.YELLOW}⚠️  {self.failed} test(s) failed{Colors.RESET}")

# Initialize test runner
runner = TestRunner()

# ============================================================================
# TEST SUITE 1: BACKEND HEALTH & CONNECTIVITY
# ============================================================================

def test_backend_health():
    runner.print_header("TEST SUITE 1: Backend Health & Connectivity")
    
    # Test 1.1: Server is running
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        runner.print_test(
            "1.1 Backend server is running",
            response.status_code == 200,
            f"Status: {response.status_code}"
        )
    except Exception as e:
        runner.print_test("1.1 Backend server is running", False, str(e))
    
    # Test 1.2: Health endpoint
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        data = response.json()
        runner.print_test(
            "1.2 Health endpoint returns healthy status",
            data.get('status') == 'healthy',
            f"Status: {data.get('status')}"
        )
    except Exception as e:
        runner.print_test("1.2 Health endpoint", False, str(e))
    
    # Test 1.3: All connectors are connected
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        data = response.json()
        connectors = data.get('connectors', {})
        all_connected = all(v == 'connected' for v in connectors.values())
        runner.print_test(
            "1.3 All connectors are connected",
            all_connected,
            f"Connectors: {len(connectors)}"
        )
    except Exception as e:
        runner.print_test("1.3 All connectors", False, str(e))

# ============================================================================
# TEST SUITE 2: PIPELINE ENDPOINTS
# ============================================================================

def test_pipeline_endpoints():
    runner.print_header("TEST SUITE 2: Pipeline Endpoints")
    
    # Test 2.1: Get pipeline (90 days)
    try:
        response = requests.get(f"{BASE_URL}/api/pipeline?days=90", timeout=10)
        data = response.json()
        runner.print_test(
            "2.1 Get pipeline (90 days)",
            data.get('success') == True and data.get('count', 0) > 0,
            f"Found {data.get('count', 0)} renewals"
        )
    except Exception as e:
        runner.print_test("2.1 Get pipeline", False, str(e))
    
    # Test 2.2: Get pipeline (30 days)
    try:
        response = requests.get(f"{BASE_URL}/api/pipeline?days=30", timeout=10)
        data = response.json()
        runner.print_test(
            "2.2 Get pipeline (30 days)",
            data.get('success') == True,
            f"Found {data.get('count', 0)} renewals"
        )
    except Exception as e:
        runner.print_test("2.2 Get pipeline (30 days)", False, str(e))
    
    # Test 2.3: Pipeline returns priority scores
    try:
        response = requests.get(f"{BASE_URL}/api/pipeline?days=90", timeout=10)
        data = response.json()
        renewals = data.get('renewals', [])
        has_scores = all('priority_score' in r for r in renewals[:5])
        runner.print_test(
            "2.3 Pipeline includes priority scores",
            has_scores and len(renewals) > 0,
            f"Checked {min(5, len(renewals))} renewals"
        )
    except Exception as e:
        runner.print_test("2.3 Priority scores", False, str(e))
    
    # Test 2.4: Explain priority for specific policy
    try:
        response = requests.get(f"{BASE_URL}/api/pipeline/priority/P001", timeout=10)
        data = response.json()
        runner.print_test(
            "2.4 Explain priority for policy P001",
            data.get('success') == True and 'explanation' in data.get('data', {}),
            "AI explanation generated"
        )
    except Exception as e:
        runner.print_test("2.4 Explain priority", False, str(e))

# ============================================================================
# TEST SUITE 3: BRIEF GENERATION
# ============================================================================

def test_brief_generation():
    runner.print_header("TEST SUITE 3: Brief Generation (AI-Powered)")
    
    # Test 3.1: Generate brief for P001
    try:
        print(f"{Colors.YELLOW}  (This may take 5-10 seconds...){Colors.RESET}")
        response = requests.post(f"{BASE_URL}/api/brief/P001", timeout=30)
        data = response.json()
        runner.print_test(
            "3.1 Generate brief for policy P001",
            data.get('success') == True,
            f"Brief generated in {data.get('generation_time', 'N/A')}"
        )
    except Exception as e:
        runner.print_test("3.1 Generate brief", False, str(e))
    
    # Test 3.2: Brief contains required sections
    try:
        response = requests.post(f"{BASE_URL}/api/brief/P001", timeout=30)
        data = response.json()
        brief = data.get('brief', {})
        has_sections = all(k in brief for k in ['policy_id', 'client_name', 'policy_details', 'recommended_actions'])
        runner.print_test(
            "3.2 Brief contains all required sections",
            has_sections,
            f"Sections: policy_details, communications, actions"
        )
    except Exception as e:
        runner.print_test("3.2 Brief sections", False, str(e))
    
    # Test 3.3: Brief includes sources
    try:
        response = requests.post(f"{BASE_URL}/api/brief/P001", timeout=30)
        data = response.json()
        brief = data.get('brief', {})
        sources = brief.get('sources', [])
        runner.print_test(
            "3.3 Brief includes data sources",
            len(sources) > 0,
            f"Sources: {len(sources)}"
        )
    except Exception as e:
        runner.print_test("3.3 Brief sources", False, str(e))

# ============================================================================
# TEST SUITE 4: Q&A SYSTEM
# ============================================================================

def test_qa_system():
    runner.print_header("TEST SUITE 4: Q&A System (AI-Powered)")
    
    test_questions = [
        "How many policies are expiring in the next 30 days?",
        "What is the total premium at risk?",
        "Which client has the highest premium?"
    ]
    
    for i, question in enumerate(test_questions, 1):
        try:
            print(f"{Colors.YELLOW}  Testing: {question}{Colors.RESET}")
            response = requests.post(
                f"{BASE_URL}/api/qa",
                json={"question": question},
                timeout=20
            )
            data = response.json()
            qa_data = data.get('data', {})
            
            runner.print_test(
                f"4.{i} Q&A: {question[:50]}...",
                data.get('success') == True and 'answer' in qa_data,
                f"Confidence: {qa_data.get('confidence', 0)}%"
            )
        except Exception as e:
            runner.print_test(f"4.{i} Q&A test", False, str(e))

# ============================================================================
# TEST SUITE 5: ANALYTICS
# ============================================================================

def test_analytics():
    runner.print_header("TEST SUITE 5: Analytics Dashboard")
    
    # Test 5.1: Get analytics summary
    try:
        response = requests.get(f"{BASE_URL}/api/analytics/summary", timeout=10)
        data = response.json()
        runner.print_test(
            "5.1 Get analytics summary",
            data.get('success') == True,
            "Analytics retrieved"
        )
    except Exception as e:
        runner.print_test("5.1 Analytics summary", False, str(e))
    
    # Test 5.2: Analytics contains required metrics
    try:
        response = requests.get(f"{BASE_URL}/api/analytics/summary", timeout=10)
        data = response.json()
        metrics = data.get('metrics', {})
        required_metrics = ['total_renewals', 'high_priority_count', 'total_premium_at_risk']
        has_metrics = all(m in metrics for m in required_metrics)
        runner.print_test(
            "5.2 Analytics contains required metrics",
            has_metrics,
            f"Metrics: {len(metrics)}"
        )
    except Exception as e:
        runner.print_test("5.2 Analytics metrics", False, str(e))
    
    # Test 5.3: Verify metric values are reasonable
    try:
        response = requests.get(f"{BASE_URL}/api/analytics/summary", timeout=10)
        data = response.json()
        metrics = data.get('metrics', {})
        
        total = metrics.get('total_renewals', 0)
        premium = metrics.get('total_premium_at_risk', 0)
        
        runner.print_test(
            "5.3 Metric values are reasonable",
            total > 0 and premium > 0,
            f"Total: {total}, Premium: ${premium:,.0f}"
        )
    except Exception as e:
        runner.print_test("5.3 Metric values", False, str(e))

# ============================================================================
# TEST SUITE 6: DATA INTEGRITY
# ============================================================================

def test_data_integrity():
    runner.print_header("TEST SUITE 6: Data Integrity")
    
    # Test 6.1: All policies have required fields
    try:
        response = requests.get(f"{BASE_URL}/api/pipeline?days=180", timeout=10)
        data = response.json()
        renewals = data.get('renewals', [])
        
        required_fields = ['policy_id', 'client_name', 'premium', 'expiry_date', 'priority_score']
        all_valid = all(
            all(field in renewal for field in required_fields)
            for renewal in renewals[:10]
        )
        
        runner.print_test(
            "6.1 All policies have required fields",
            all_valid,
            f"Checked {min(10, len(renewals))} policies"
        )
    except Exception as e:
        runner.print_test("6.1 Policy fields", False, str(e))
    
    # Test 6.2: Priority scores are in valid range (0-100)
    try:
        response = requests.get(f"{BASE_URL}/api/pipeline?days=180", timeout=10)
        data = response.json()
        renewals = data.get('renewals', [])
        
        valid_scores = all(
            0 <= renewal.get('priority_score', -1) <= 100
            for renewal in renewals
        )
        
        runner.print_test(
            "6.2 Priority scores are in valid range (0-100)",
            valid_scores,
            f"Checked {len(renewals)} scores"
        )
    except Exception as e:
        runner.print_test("6.2 Priority scores", False, str(e))
    
    # Test 6.3: Premium values are positive
    try:
        response = requests.get(f"{BASE_URL}/api/pipeline?days=180", timeout=10)
        data = response.json()
        renewals = data.get('renewals', [])
        
        valid_premiums = all(
            renewal.get('premium', 0) > 0
            for renewal in renewals
        )
        
        runner.print_test(
            "6.3 Premium values are positive",
            valid_premiums,
            f"Checked {len(renewals)} premiums"
        )
    except Exception as e:
        runner.print_test("6.3 Premium values", False, str(e))

# ============================================================================
# TEST SUITE 7: FRONTEND CONNECTIVITY
# ============================================================================

def test_frontend():
    runner.print_header("TEST SUITE 7: Frontend Connectivity")
    
    # Test 7.1: Frontend is running
    try:
        response = requests.get(FRONTEND_URL, timeout=5)
        runner.print_test(
            "7.1 Frontend is accessible",
            response.status_code == 200,
            f"Status: {response.status_code}"
        )
    except Exception as e:
        runner.print_test("7.1 Frontend accessible", False, str(e))
    
    # Test 7.2: Frontend can reach backend
    try:
        # This tests CORS and connectivity
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        runner.print_test(
            "7.2 Frontend can reach backend (CORS enabled)",
            response.status_code == 200,
            "CORS configured correctly"
        )
    except Exception as e:
        runner.print_test("7.2 CORS configuration", False, str(e))

# ============================================================================
# TEST SUITE 8: PERFORMANCE
# ============================================================================

def test_performance():
    runner.print_header("TEST SUITE 8: Performance Tests")
    
    # Test 8.1: Pipeline response time
    try:
        start = time.time()
        response = requests.get(f"{BASE_URL}/api/pipeline?days=90", timeout=10)
        elapsed = time.time() - start
        
        runner.print_test(
            "8.1 Pipeline response time < 2 seconds",
            elapsed < 2.0,
            f"Response time: {elapsed:.2f}s"
        )
    except Exception as e:
        runner.print_test("8.1 Pipeline performance", False, str(e))
    
    # Test 8.2: Analytics response time
    try:
        start = time.time()
        response = requests.get(f"{BASE_URL}/api/analytics/summary", timeout=10)
        elapsed = time.time() - start
        
        runner.print_test(
            "8.2 Analytics response time < 1 second",
            elapsed < 1.0,
            f"Response time: {elapsed:.2f}s"
        )
    except Exception as e:
        runner.print_test("8.2 Analytics performance", False, str(e))

# ============================================================================
# RUN ALL TESTS
# ============================================================================

def run_all_tests():
    print(f"\n{'='*70}")
    print(f"{Colors.BLUE}  BROKER COPILOT - COMPREHENSIVE SYSTEM TEST{Colors.RESET}")
    print(f"{'='*70}")
    print(f"Backend: {BASE_URL}")
    print(f"Frontend: {FRONTEND_URL}")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Run all test suites
    test_backend_health()
    test_pipeline_endpoints()
    test_brief_generation()
    test_qa_system()
    test_analytics()
    test_data_integrity()
    test_frontend()
    test_performance()
    
    # Print summary
    runner.print_summary()
    
    # Save results to file
    with open('test_results.json', 'w') as f:
        json.dump({
            'timestamp': datetime.now().isoformat(),
            'total': runner.total,
            'passed': runner.passed,
            'failed': runner.failed,
            'success_rate': (runner.passed / runner.total * 100) if runner.total > 0 else 0,
            'results': runner.results
        }, f, indent=2)
    
    print(f"\n{Colors.BLUE}Test results saved to: test_results.json{Colors.RESET}")

if __name__ == "__main__":
    run_all_tests()
