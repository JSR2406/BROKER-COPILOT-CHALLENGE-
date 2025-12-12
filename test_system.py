"""
Broker Copilot - Complete System Test
Tests all components and provides detailed diagnostics
"""

import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

def print_header(title):
    """Print formatted header"""
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

def print_status(message, status="INFO"):
    """Print status message"""
    symbols = {"OK": "✓", "ERROR": "✗", "WARNING": "⚠", "INFO": "ℹ"}
    symbol = symbols.get(status, "•")
    print(f"{symbol} {message}")

def test_imports():
    """Test all required imports"""
    print_header("Testing Imports")
    
    tests = [
        ("FastAPI", "import fastapi"),
        ("Uvicorn", "import uvicorn"),
        ("Pandas", "import pandas"),
        ("Python-dotenv", "import dotenv"),
        ("Pydantic", "import pydantic"),
        ("LangChain", "import langchain"),
        ("LangChain Google GenAI", "import langchain_google_genai"),
    ]
    
    failed = []
    for name, import_stmt in tests:
        try:
            exec(import_stmt)
            print_status(f"{name:30s} OK", "OK")
        except ImportError as e:
            print_status(f"{name:30s} FAILED: {e}", "ERROR")
            failed.append(name)
    
    # Test PostgreSQL (optional)
    try:
        import psycopg2
        print_status(f"{'PostgreSQL (psycopg2)':30s} OK (Optional)", "OK")
    except ImportError:
        print_status(f"{'PostgreSQL (psycopg2)':30s} Not installed (Optional)", "WARNING")
    
    return len(failed) == 0

def test_environment():
    """Test environment configuration"""
    print_header("Testing Environment")
    
    env_file = Path("backend/.env")
    if not env_file.exists():
        print_status(".env file not found", "WARNING")
        print_status("  → Copy backend/.env.example to backend/.env", "INFO")
        return False
    
    print_status(".env file found", "OK")
    
    # Load environment
    from dotenv import load_dotenv
    load_dotenv(env_file)
    
    # Check required variables
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key or api_key == "your_gemini_api_key_here":
        print_status("GOOGLE_API_KEY not configured", "WARNING")
        print_status("  → Add your Gemini API key to backend/.env", "INFO")
        return False
    
    print_status("GOOGLE_API_KEY configured", "OK")
    
    # Check optional PostgreSQL config
    db_host = os.getenv("DB_HOST")
    if db_host:
        print_status(f"PostgreSQL configured: {db_host}", "INFO")
    else:
        print_status("PostgreSQL not configured (using CSV)", "INFO")
    
    return True

def test_data_files():
    """Test data files"""
    print_header("Testing Data Files")
    
    data_dir = Path("backend/data")
    required_files = ["policies.csv", "emails.csv", "calendar.csv"]
    
    if not data_dir.exists():
        print_status(f"Data directory not found: {data_dir}", "ERROR")
        return False
    
    print_status(f"Data directory found: {data_dir}", "OK")
    
    all_found = True
    for filename in required_files:
        filepath = data_dir / filename
        if filepath.exists():
            size = filepath.stat().st_size
            print_status(f"{filename:20s} {size:,} bytes", "OK")
        else:
            print_status(f"{filename:20s} NOT FOUND", "ERROR")
            all_found = False
    
    return all_found

def test_database_connection():
    """Test database connection"""
    print_header("Testing Database Connection")
    
    try:
        from app.database import DatabaseConnector
        
        if DatabaseConnector.is_postgres_enabled():
            print_status("PostgreSQL connection: ENABLED", "OK")
            
            # Try a simple query
            try:
                from app.database import get_analytics_summary
                summary = get_analytics_summary()
                if summary:
                    print_status(f"Database query successful", "OK")
                    print_status(f"  → Total placements: {summary.get('total_placements', 'N/A')}", "INFO")
                else:
                    print_status("Database connected but no data", "WARNING")
            except Exception as e:
                print_status(f"Database query failed: {e}", "ERROR")
                return False
        else:
            print_status("PostgreSQL: DISABLED (using CSV data)", "INFO")
            print_status("  → This is normal if PostgreSQL is not installed", "INFO")
        
        return True
    except Exception as e:
        print_status(f"Database test failed: {e}", "ERROR")
        return False

def test_agents():
    """Test AI agents"""
    print_header("Testing AI Agents")
    
    try:
        from app.agents.pipeline_agent import pipeline_agent
        print_status("Pipeline Agent loaded", "OK")
        
        from app.agents.brief_agent import brief_agent
        print_status("Brief Agent loaded", "OK")
        
        from app.agents.qa_agent import qa_agent
        print_status("QA Agent loaded", "OK")
        
        return True
    except Exception as e:
        print_status(f"Agent loading failed: {e}", "ERROR")
        return False

def test_api_endpoints():
    """Test API can be imported"""
    print_header("Testing API")
    
    try:
        from app.main import app
        print_status("FastAPI app loaded successfully", "OK")
        
        # Count routes
        route_count = len(app.routes)
        print_status(f"API routes registered: {route_count}", "INFO")
        
        return True
    except Exception as e:
        print_status(f"API loading failed: {e}", "ERROR")
        print_status(f"  Error details: {str(e)}", "ERROR")
        return False

def run_all_tests():
    """Run all tests"""
    print("\n" + "="*60)
    print("  BROKER COPILOT - SYSTEM TEST")
    print("="*60)
    
    results = {
        "Imports": test_imports(),
        "Environment": test_environment(),
        "Data Files": test_data_files(),
        "Database": test_database_connection(),
        "AI Agents": test_agents(),
        "API": test_api_endpoints(),
    }
    
    # Summary
    print_header("Test Summary")
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "OK" if result else "FAILED"
        print_status(f"{test_name:20s} {status}", "OK" if result else "ERROR")
    
    print("\n" + "-"*60)
    print(f"  Tests Passed: {passed}/{total}")
    print("-"*60)
    
    if passed == total:
        print_status("All tests passed! ✓", "OK")
        print_status("You can now run: python -m uvicorn app.main:app --reload", "INFO")
        return True
    else:
        print_status(f"{total - passed} test(s) failed", "ERROR")
        print_status("Please fix the issues above before running the server", "WARNING")
        return False

if __name__ == "__main__":
    # Change to backend directory
    backend_dir = Path(__file__).parent / "backend"
    if backend_dir.exists():
        os.chdir(backend_dir)
        print(f"Working directory: {os.getcwd()}\n")
    
    success = run_all_tests()
    
    print("\n" + "="*60)
    if success:
        print("  READY TO RUN!")
        print("="*60)
        print("\nNext steps:")
        print("  1. cd backend")
        print("  2. python -m uvicorn app.main:app --reload")
        print("  3. Open http://localhost:8000/docs")
    else:
        print("  TESTS FAILED - PLEASE FIX ISSUES")
        print("="*60)
    
    sys.exit(0 if success else 1)
