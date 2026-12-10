import json, os, urllib.request
from common import env, BASE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
e = env()
TOKEN = e["DOCUSEAL_API_KEY"]
state = json.load(open(os.path.join(ROOT, "tests", "state.json")))

def api(method, path, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method,
        headers={"X-Auth-Token": TOKEN, "Content-Type": "application/json", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode())

def norm_subs(resp):
    items = resp if isinstance(resp, list) else [resp]
    submission_id = items[0].get("submission_id") if items else None
    return submission_id, items

subs_list = api("GET", "/api/submissions?template_id=%d&limit=10" % state["templates"]["msa"]["id"])["data"]
msa = next(s for s in subs_list if s["submitters"] and any(x["email"] == "admin@diallux-ai.com" for x in s["submitters"]))
state["msa_submission"] = {"id": msa["id"], "submitters": [
    {"role": s["role"], "slug": s["slug"], "email": s["email"], "status": s["status"]} for s in msa["submitters"]]}
print("MSA submission", msa["id"], [(s["role"], s["status"]) for s in msa["submitters"]])

sow_link = e.get("PAYMENT_LINK") or "https://diallux-ai.com/"
resp = api("POST", "/api/submissions", {
    "template_id": state["templates"]["sow"]["id"],
    "order": "random",
    "send_email": False,
    "completed_redirect_url": sow_link,
    "submitters": [{"role": "Client", "name": "Danny Brooks", "email": "admin@diallux-ai.com"}],
})
sid, items = norm_subs(resp)
state["sow_submission"] = {"id": sid, "redirect": sow_link, "submitters": [
    {"role": s["role"], "slug": s["slug"], "email": s["email"], "status": s["status"]} for s in items]}
print("SOW submission", sid, [(s["role"], s["status"]) for s in items], "redirect", sow_link)

json.dump(state, open(os.path.join(ROOT, "tests", "state.json"), "w"), indent=2)
print("state.json updated")
