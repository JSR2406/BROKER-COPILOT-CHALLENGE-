"""Generate the checked-in frontend snapshot from the bounded fictional source."""
from app import reviewer as r
from pathlib import Path
import json
def snapshot():
    return {**r.metadata(),"pipeline":r.pipeline(180),"briefs":{x["policy_id"]:r.brief(x["policy_id"]) for x in r.pipeline(180)},"questions":{q:r.qa(q) for q in sorted(r.QUESTIONS)},"metrics":r.analytics()}
if __name__=="__main__":
    path=Path(__file__).resolve().parents[2]/"frontend/src/reviewer-fixtures.json"
    path.write_text(json.dumps(snapshot(),indent=2)+"\n")
