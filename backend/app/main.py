"""Offline reviewer API. Legacy connectors/agents are not imported or mounted."""
from typing import Literal
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from app import reviewer as r
import json

app = FastAPI(title="Broker Copilot fictional reviewer", version="2.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"], allow_methods=["GET","POST"], allow_headers=["Content-Type"])
@app.exception_handler(RequestValidationError)
async def bad_input(request, exc):
    return JSONResponse({"detail":"Invalid reviewer input"}, status_code=422)
@app.middleware("http")
async def safe_headers(request, call_next):
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response
@app.get("/")
@app.get("/health")
def health():
    return {**r.metadata(), "status": "process_running", "connectors": "disabled"}
@app.get("/api/pipeline")
def pipeline(days: int=Query(90, ge=1, le=180), status: Literal["Active","Pending","Expired","Cancelled"]|None=None):
    rows = r.pipeline(days, status)
    return {**r.metadata(), "success": True, "count": len(rows), "renewals": rows}
@app.get("/api/pipeline/priority/{policy_id}")
def priority(policy_id: str):
    row = r.policy(policy_id)
    if row is None: raise HTTPException(404, "Unknown fictional policy")
    return {**r.metadata(), "success": True, "data":{"review_band":row["review_band"],"days_to_expiry":row["days_to_expiry"],"sources":[r.cite(row["source"],"Recorded expiry")],"explanation":"Ordered only by recorded fictional expiry; not a risk score."}}
@app.post("/api/brief/{policy_id}")
def brief(policy_id: str):
    result = r.brief(policy_id)
    if result is None: raise HTTPException(404, "Unknown fictional policy")
    return {**r.metadata(), "success": True, "brief": result}
@app.post("/api/qa")
async def qa(request: Request):
    # Never accept or echo arbitrary customer messages; only a preset identifier.
    body = bytearray()
    async for chunk in request.stream():
        if len(body)+len(chunk)>512: raise HTTPException(413,"Reviewer input too large")
        body.extend(chunk)
    try:
        payload=json.loads(body)
    except (ValueError, UnicodeError):
        raise HTTPException(422,"Invalid reviewer input")
    if not isinstance(payload,dict) or set(payload)!={"question"} or not isinstance(payload["question"],str) or payload["question"] not in r.QUESTIONS:
        raise HTTPException(422,"Select a fictional reviewer question")
    return {**r.metadata(),"success":True,"data":r.qa(payload["question"])}
@app.get("/api/analytics/summary")
def analytics():
    return {**r.metadata(),"success":True,"metrics":r.analytics()}
