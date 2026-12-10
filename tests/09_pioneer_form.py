import base64, json, os, re, urllib.request, uuid
from playwright.sync_api import sync_playwright
from common import env, BASE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIX = os.path.join(ROOT, "tests", "fixtures")
e = env(); TOKEN = e["DOCUSEAL_API_KEY"]
NAME = "Scope of Work — Database Reactivation Campaign (Canada)"
REDIRECT = "https://diallux-ai.com/"

def api(method, path, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method,
        headers={"X-Auth-Token": TOKEN, "Content-Type": "application/json", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode())

fields_cfg = json.load(open(os.path.join(FIX, "pioneer_fields.json")))

with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width": 1440, "height": 1000})
    pg = ctx.new_page()
    pg.goto(BASE + "/sign_in", wait_until="domcontentloaded", timeout=45000)
    pg.fill("#user_email", e["DOCUSEAL_ADMIN_EMAIL"]); pg.fill("#user_password", e["DOCUSEAL_ADMIN_PASSWORD"])
    pg.click('button[type="submit"], input[type="submit"]')
    pg.wait_for_url(lambda u: "/sign_in" not in u, timeout=45000)
    csrf = pg.get_attribute('meta[name="csrf-token"]', "content")

    b64 = base64.b64encode(open(os.path.join(FIX, "pioneer_sow.pdf"), "rb").read()).decode()
    final_url = pg.evaluate("""async ({b64, csrf}) => {
        const bin = atob(b64); const bytes = new Uint8Array(bin.length);
        for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
        const fd = new FormData();
        fd.append('files[]', new File([bytes], 'pioneer_sow.pdf', {type: 'application/pdf'}));
        fd.append('authenticity_token', csrf);
        const r = await fetch('/templates_upload', {method: 'POST', body: fd, credentials: 'same-origin'});
        return r.url;
    }""", {"b64": b64, "csrf": csrf})
    m = re.search(r"/templates/(\d+)/edit", final_url)
    assert m, final_url
    tid = int(m.group(1))
    tpl = api("GET", f"/api/templates/{tid}")
    att_uuid = tpl["schema"][0]["attachment_uuid"]
    submitter = {"uuid": str(uuid.uuid4()), "name": "Client", "is_requester": False}
    fields = []
    for f in fields_cfg:
        areas = [{"uuid": str(uuid.uuid4()), "attachment_uuid": att_uuid,
                  "x": a["x"], "y": a["y"], "w": a["w"], "h": a["h"], "page": a["page"] - 1} for a in f["areas"]]
        fields.append({"uuid": str(uuid.uuid4()), "submitter_uuid": submitter["uuid"],
                       "name": f["name"], "type": f["type"], "required": f.get("required", True),
                       "preferences": f.get("preferences", {}), "areas": areas})
    status = pg.evaluate("""async ({tid, csrf, body}) => {
        const r = await fetch('/templates/' + tid, {method: 'PATCH', credentials: 'same-origin',
            headers: {'Content-Type': 'application/json', 'X-CSRF-Token': csrf, 'Accept': 'application/json'},
            body: JSON.stringify(body)});
        return r.status;
    }""", {"tid": tid, "csrf": csrf, "body": {"template": {
        "name": NAME, "schema": tpl["schema"], "submitters": [submitter], "fields": fields}}})
    assert status == 200, status
    check = api("GET", f"/api/templates/{tid}")
    assert len(check["fields"]) == len(fields_cfg)
    print("template", tid, "fields", [f["name"] for f in check["fields"]])
    b.close()

resp = api("POST", "/api/submissions", {
    "template_id": tid,
    "order": "random",
    "send_email": False,
    "completed_redirect_url": REDIRECT,
    "submitters": [{"role": "Client", "name": "Client", "email": e["DOCUSEAL_ADMIN_EMAIL"]}],
})
sub = (resp if isinstance(resp, list) else [resp])[0]
link = BASE + "/s/" + sub["slug"]
print("SUBMISSION", sub["submission_id"], "LINK", link)

st = json.load(open(os.path.join(ROOT, "tests", "state.json")))
st["pioneer"] = {"template_id": tid, "submission_id": sub["submission_id"], "slug": sub["slug"], "link": link, "redirect": REDIRECT}
json.dump(st, open(os.path.join(ROOT, "tests", "state.json"), "w"), indent=2)

with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1280, "height": 1000})
    pg.goto(link, wait_until="domcontentloaded", timeout=45000)
    pg.wait_for_timeout(3500)
    pg.screenshot(path=os.path.join(ROOT, "tests", "artifacts", "50_pioneer_form.png"), full_page=True)
    print("form title:", pg.title())
    b.close()
