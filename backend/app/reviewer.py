"""Fictional, deterministic renewal review. No connectors or customer inputs."""
from datetime import date, timedelta

AS_OF = date(2026, 1, 1)
NOTICE = "Fictional historical scenario only; no live policy, coverage, quote, binding, or contact authorization is verified."
UNKNOWN = ["Policy wording and exclusions", "Current carrier terms and quote", "Client instructions and contact permission", "Binding authority and coverage status"]
FIXTURES = (
    ("DEMO-01", "Fictional business A", 14, 1200, "Active", "Fictional carrier A", "Commercial", "CRM-DEMO-01", "DOC-DEMO-01"),
    ("DEMO-02", "Fictional business B", 45, 2400, "Pending", "Fictional carrier B", "Commercial", "CRM-DEMO-02", None),
    ("DEMO-03", "Fictional business C", 75, 1800, "Active", "Fictional carrier C", "Commercial", "CRM-DEMO-03", "DOC-DEMO-03"),
)
def metadata():
    return {"mode": "synthetic_reviewer", "scenario_date": AS_OF.isoformat(), "observed_at": None,
            "live_verified": False, "external_actions_enabled": False, "notice": NOTICE}

def cite(record_id, kind):
    return {"record_id": record_id, "system": "Fictional fixture", "type": kind}

def pipeline(days=90, status=None):
    rows = []
    for pid, client, remaining, premium, state, carrier, kind, source, doc in FIXTURES:
        if 0 <= remaining <= days and (not status or state == status):
            rows.append({"policy_id": pid, "client_name": client, "days_to_expiry": remaining,
                        "expiry_date": (AS_OF+timedelta(days=remaining)).isoformat(),
                        "premium": premium, "status": state, "carrier": carrier,
                        "policy_type": kind, "source": source, "review_band": "within_30" if remaining <= 30 else "later",
                        "document_received": doc is not None})
    return sorted(rows, key=lambda r: r["days_to_expiry"])

def policy(pid):
    return next((r for r in pipeline(180) if r["policy_id"] == pid), None)

def brief(pid):
    row = policy(pid)
    if row is None:
        return None
    fixture = next(x for x in FIXTURES if x[0] == pid)
    sources = [cite(row["source"], "Recorded policy facts")]
    actions = [{"text": "Verify the recorded expiry against the policy wording before acting.", "source_ids": [row["source"]]}]
    if fixture[-1]:
        sources.append(cite(fixture[-1], "Document receipt marker; no wording available"))
        actions.append({"text": "Inspect the received-document marker and obtain the actual policy wording through an authorized workflow.", "source_ids": [fixture[-1]]})
    else:
        actions.append({"text": "Document receipt is not recorded in this fixture; ask an authorized reviewer to check for missing evidence.", "source_ids": [row["source"]]})
    actions.append({"text": "Obtain human verification of current terms, coverage and permissions before any external action.", "source_ids": []})
    return {**metadata(), "policy_id": pid, "client_name": row["client_name"], "policy_details": row,
            "recent_communications": [], "upcoming_meetings": [], "unknowns": UNKNOWN,
            "recommended_actions": actions, "sources": sources, "draft_only": True}

QUESTIONS = {"renewals_30", "policy_demo_01", "missing_demo_02", "coverage_demo_03"}
def qa(question):
    if question == "renewals_30":
        rows = pipeline(30)
        answer = f"{len(rows)} fictional renewal is within 30 days of the scenario date."
        sources = [cite(r["source"], "Recorded expiry") for r in rows]
    elif question == "policy_demo_01":
        row = policy("DEMO-01")
        answer = f"DEMO-01 records a fictional expiry of {row['expiry_date']} and status {row['status']}; current coverage is unverified."
        sources = [cite(row["source"], "Recorded policy facts")]
    elif question == "missing_demo_02":
        answer = "DEMO-02 has no recorded document receipt marker. Policy wording, current terms and permissions are unknown."
        sources = [cite("CRM-DEMO-02", "Recorded policy facts")]
    else:
        return {**metadata(), "answer": "Abstained: coverage, quote, binding and permission cannot be established from these fictional records.", "sources": [], "abstained": True}
    return {**metadata(), "answer": answer, "sources": sources, "abstained": False}

def analytics():
    rows = pipeline(180)
    return {"total_renewals": len(rows), "review_within_30": len(pipeline(30)),
            "recorded_fixture_premium": sum(r["premium"] for r in rows),
            "next_30_days": len(pipeline(30)), "next_60_days": len(pipeline(60))-len(pipeline(30)),
            "next_90_days": len(pipeline(90))-len(pipeline(60))}
