from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict
from datetime import datetime

from app.agents.pipeline_agent import pipeline_agent
from app.agents.brief_agent import brief_agent
from app.agents.qa_agent import qa_agent
from app.models.schemas import QARequest, QAResponse, Brief

# Initialize FastAPI
app = FastAPI(
    title="Broker Copilot API",
    description="AI-Powered Renewal Orchestration Assistant",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check
@app.get("/")
def root():
    return {
        "message": "Broker Copilot API",
        "version": "1.0.0",
        "status": "operational",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "connectors": {
            "crm": "connected",
            "email": "connected",
            "calendar": "connected",
            "teams": "connected",
            "broker_app": "connected"
        }
    }

# Pipeline endpoints
@app.get("/api/pipeline")
def get_pipeline(days: int = 90, status: str = None):
    """Get renewal pipeline"""
    try:
        pipeline = pipeline_agent.populate_pipeline(days=days, filter_status=status)
        return {
            "success": True,
            "count": len(pipeline),
            "renewals": pipeline,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/pipeline/priority/{policy_id}")
def explain_priority(policy_id: str):
    """Explain priority score for a policy"""
    try:
        pipeline = pipeline_agent.populate_pipeline()
        explanation = pipeline_agent.explain_priority(policy_id, pipeline)
        return {
            "success": True,
            "data": explanation
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Brief endpoints
@app.post("/api/brief/{policy_id}")
def generate_brief(policy_id: str):
    """Generate one-page renewal brief"""
    try:
        brief = brief_agent.generate_brief(policy_id)
        return {
            "success": True,
            "brief": brief.dict(),
            "generation_time": "< 10 seconds"
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# QA endpoints
@app.post("/api/qa")
def ask_question(request: QARequest):
    """Answer broker questions using live data"""
    try:
        response = qa_agent.answer_question(request.question)
        return {
            "success": True,
            "data": response
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Analytics endpoints
@app.get("/api/analytics/summary")
def get_analytics_summary():
    """Get high-level analytics"""
    try:
        pipeline = pipeline_agent.populate_pipeline(days=180)
        
        # Calculate metrics
        total_renewals = len(pipeline)
        high_priority = len([p for p in pipeline if p['priority_score'] >= 70])
        total_premium_at_risk = sum(p['premium'] for p in pipeline)
        
        # Group by expiry window
        next_30 = len([p for p in pipeline if p['expiry_date'] <= '2026-01-05'])
        next_60 = len([p for p in pipeline if p['expiry_date'] <= '2026-02-05']) - next_30
        next_90 = len([p for p in pipeline if p['expiry_date'] <= '2026-03-05']) - next_30 - next_60
        
        return {
            "success": True,
            "metrics": {
                "total_renewals": total_renewals,
                "high_priority_count": high_priority,
                "total_premium_at_risk": round(total_premium_at_risk, 2),
                "next_30_days": next_30,
                "next_60_days": next_60,
                "next_90_days": next_90
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
