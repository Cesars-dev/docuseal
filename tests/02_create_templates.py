import base64, json, os, re, urllib.request, uuid
from playwright.sync_api import sync_playwright
from common import env, BASE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIX = os.path.join(ROOT, "tests", "fixtures")
e = env()
TOKEN = e["DOCUSEAL_API_KEY"]

def api(method, path, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method,
        headers={"X-Auth-Token": TOKEN, "Content-Type": "application/json", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode())

fields_cfg = json.load(open(os.path.join(FIX, "fields.json")))
state = {"templates": {}, "base": BASE}

with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width": 1440, "height": 1000})
    pg = ctx.new_page()
    pg.goto(BASE + "/sign_in", wait_until="domcontentloaded", timeout=45000)
    pg.fill("#user_email", e["DOCUSEAL_ADMIN_EMAIL"])
    pg.fill("#user_password", e["DOCUSEAL_ADMIN_PASSWORD"])
    pg.click('button[type="submit"], input[type="submit"]')
    pg.wait_for_url(lambda u: "/sign_in" not in u, timeout=45000)
    print("logged in ->", pg.url)
    csrf = pg.get_attribute('meta[name="csrf-token"]', "content")
    pg.screenshot(path=os.path.join(ROOT, "tests", "artifacts", "02_dashboard.png"), full_page=True)

    for key, name in [("msa", "Master Services Agreement"), ("sow", "Statement of Work — UK Voice Campaign")]:
        b64 = base64.b64encode(open(os.path.join(FIX, key + ".pdf"), "rb").read()).decode()
        final_url = pg.evaluate("""async ({b64, filename, csrf}) => {
            const bin = atob(b64); const bytes = new Uint8Array(bin.length);
            for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
            const fd = new FormData();
            fd.append('files[]', new File([bytes], filename, {type: 'application/pdf'}));
            fd.append('authenticity_token', csrf);
            const r = await fetch('/templates_upload', {method: 'POST', body: fd, credentials: 'same-origin'});
            return r.url;
        }""", {"b64": b64, "filename": key + ".pdf", "csrf": csrf})
        m = re.search(r"/templates/(\d+)/edit", final_url)
        assert m, "upload failed: " + final_url
        tid = int(m.group(1))
        tpl = api("GET", "/api/templates/%d" % tid)
        att_uuid = tpl["schema"][0]["attachment_uuid"]
        submitters = [{"uuid": str(uuid.uuid4()), "name": "Client", "is_requester": False},
                      {"uuid": str(uuid.uuid4()), "name": "Provider", "is_requester": False}]
        role_uuid = {s["name"]: s["uuid"] for s in submitters}
        fields = []
        for f in fields_cfg[key]:
            areas = []
            for a in f["areas"]:
                areas.append({"uuid": str(uuid.uuid4()), "attachment_uuid": att_uuid,
                              "x": a["x"], "y": a["y"], "w": a["w"], "h": a["h"], "page": a["page"] - 1})
            fields.append({"uuid": str(uuid.uuid4()), "submitter_uuid": role_uuid[f["role"]],
                           "name": f["name"], "type": f["type"], "required": f.get("required", True),
                           "preferences": f.get("preferences", {}),
                           "areas": areas})
        if key == "sow":
            submitters = submitters[:1]
        result = pg.evaluate("""async ({tid, csrf, body}) => {
            const r = await fetch('/templates/' + tid, {method: 'PATCH', credentials: 'same-origin',
                headers: {'Content-Type': 'application/json', 'X-CSRF-Token': csrf, 'Accept': 'application/json'},
                body: JSON.stringify(body)});
            return r.status;
        }""", {"tid": tid, "csrf": csrf, "body": {"template": {
            "name": name, "schema": tpl["schema"], "submitters": submitters, "fields": fields}}})
        assert result == 200, "PATCH failed %s" % result
        check = api("GET", "/api/templates/%d" % tid)
        assert len(check["fields"]) == len(fields), "fields not saved"
        state["templates"][key] = {"id": tid, "name": name,
            "roles": [s["name"] for s in check["submitters"]],
            "fields": [f["name"] for f in check["fields"]]}
        print(key, "template", tid, "roles", state["templates"][key]["roles"], "fields", state["templates"][key]["fields"])
    b.close()

json.dump(state, open(os.path.join(ROOT, "tests", "state.json"), "w"), indent=2)
print("state.json written")
