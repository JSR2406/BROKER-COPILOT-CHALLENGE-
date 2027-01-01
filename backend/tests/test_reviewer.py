import os, sys
from fastapi.testclient import TestClient
from app.main import app
from app import reviewer as r
import pytest
client=TestClient(app)

def test_no_connectors():
    assert not any(n.startswith(("app.connectors","app.agents","app.database","google.generativeai")) for n in sys.modules)
    h=client.get("/health").json()
    assert h["connectors"]=="disabled" and h["observed_at"] is None and not h["external_actions_enabled"]
@pytest.mark.parametrize("days,n",[(1,0),(14,1),(30,1),(45,2),(60,2),(90,3),(180,3)])
def test_pipeline(days,n):
    a=client.get(f"/api/pipeline?days={days}").json()
    assert a["count"]==n and not a["live_verified"]
    assert all("priority_score" not in x and x["days_to_expiry"]<=days for x in a["renewals"])
@pytest.mark.parametrize("query",["days=0","days=181","days=bad","status=secret"])
def test_invalid(query):
    response=client.get("/api/pipeline?"+query)
    assert response.status_code==422 and "secret" not in response.text
def test_filter():
    assert client.get("/api/pipeline?status=Pending").json()["count"]==1
def test_analytics():
    m=client.get("/api/analytics/summary").json()["metrics"]
    assert m["next_30_days"]==m["next_60_days"]==m["next_90_days"]==1
    assert m["recorded_fixture_premium"]==5400 and "total_premium_at_risk" not in m
@pytest.mark.parametrize("pid",["DEMO-01","DEMO-02","DEMO-03"])
def test_brief(pid):
    b=client.post("/api/brief/"+pid).json()["brief"]
    ids={s["record_id"] for s in b["sources"]}
    assert b["draft_only"] and b["observed_at"] is None and b["unknowns"]==r.UNKNOWN
    assert all(set(a["source_ids"])<=ids for a in b["recommended_actions"])
    assert ("DOC-DEMO-02" not in ids)
    assert b["recent_communications"]==b["upcoming_meetings"]==[]
def test_missing_document():
    b=r.brief("DEMO-02")
    assert any("not recorded" in a["text"] for a in b["recommended_actions"])
def test_unknown():
    assert client.post("/api/brief/private-id").status_code==404
    assert client.get("/api/pipeline/priority/private-id").status_code==404
@pytest.mark.parametrize("question",sorted(r.QUESTIONS))
def test_qa(question):
    d=client.post("/api/qa",json={"question":question}).json()["data"]
    assert "confidence" not in d and not d["external_actions_enabled"]
    assert d["abstained"]==(question=="coverage_demo_03")
    assert all(s["record_id"].startswith("CRM-DEMO-") for s in d["sources"])
@pytest.mark.parametrize("payload",[{"question":"client secret"}, {"question":"renewals_30","client":"secret"}, {"question":3}, [], {"question":["renewals_30"]}])
def test_no_private_input(payload):
    a=client.post("/api/qa",json=payload)
    assert a.status_code==422 and "secret" not in a.text
def test_oversize():
    assert client.post("/api/qa",content="x"*513).status_code==413
@pytest.mark.parametrize("path",["/api/send","/api/bind","/api/quote","/api/upload"])
def test_no_side_effects(path):
    assert client.post(path,json={"permission":True}).status_code==404
def test_frontend_snapshot_matches_python_source():
    from app.generate_reviewer_fixtures import snapshot
    from pathlib import Path
    import json
    path=Path(__file__).resolve().parents[2]/"frontend/src/reviewer-fixtures.json"
    assert json.loads(path.read_text())==snapshot()
