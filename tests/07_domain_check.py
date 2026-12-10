import json, os, re, time, urllib.request
from playwright.sync_api import sync_playwright
from common import env, BASE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
e = env(); TOKEN = e["DOCUSEAL_API_KEY"]
assert BASE == "https://agreements.diallux-ai.com", BASE

def api(method, path, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method,
        headers={"X-Auth-Token": TOKEN, "Content-Type": "application/json", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode())

st = json.load(open(os.path.join(ROOT, "tests", "state.json")))
start = time.time() - 300
pending = api("GET", f"/api/submissions?template_id={st['templates']['sow']['id']}&status=sent&limit=10")["data"]
if pending:
    newest = max(pending, key=lambda x: x["id"])
    sub = {"submission_id": newest["id"], "slug": newest["submitters"][0]["slug"]}
    print("reusing pending submission", sub["submission_id"])
else:
    resp = api("POST", "/api/submissions", {
        "template_id": st["templates"]["sow"]["id"],
        "order": "random",
        "send_email": True,
        "completed_redirect_url": st["sow_submission"]["redirect"],
        "submitters": [{"role": "Client", "name": "Danny Brooks", "email": "admin@diallux-ai.com"}],
    })
    sub = (resp if isinstance(resp, list) else [resp])[0]
    print("new submission", sub["submission_id"])
slug = sub["slug"]
print("slug", slug, "host", BASE)

link = None
for _ in range(30):
    maildir = "/var/mail/virtual/admin/new"
    files = sorted(os.listdir(maildir), key=lambda f: os.path.getmtime(os.path.join(maildir, f)))
    for f in reversed(files[-6:]):
        if os.path.getmtime(os.path.join("/var/mail/virtual/admin/new", f)) < start:
            continue
        body = open(os.path.join("/var/mail/virtual/admin/new", f), errors="ignore").read()
        m = re.search(r"https://[^\s\"'<>]+/s/" + slug, body)
        if m:
            link = m.group(0)
            break
    if link:
        break
    time.sleep(2)
assert link, "signing email not found in mailbox"
print("email signing link:", link)
assert link.startswith("https://agreements.diallux-ai.com/s/"), link

def draw(page, canvas):
    box = canvas.bounding_box(); x, y, w, h = box["x"], box["y"], box["width"], box["height"]
    pts = [(0.1,0.6),(0.18,0.35),(0.28,0.4),(0.35,0.6),(0.45,0.35),(0.55,0.5),(0.65,0.35),(0.75,0.55),(0.85,0.45)]
    page.mouse.move(x+w*pts[0][0], y+h*pts[0][1]); page.mouse.down()
    for px, py in pts[1:]:
        page.mouse.move(x+w*px, y+h*py, steps=10)
    page.mouse.up()

with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=["--no-sandbox"])
    page = b.new_page(viewport={"width": 1280, "height": 900})
    page.goto(BASE + "/sign_in", wait_until="domcontentloaded", timeout=45000)
    page.fill("#user_email", e["DOCUSEAL_ADMIN_EMAIL"]); page.fill("#user_password", e["DOCUSEAL_ADMIN_PASSWORD"])
    page.click("button[type=submit], input[type=submit]")
    page.wait_for_url(lambda u: "/sign_in" not in u, timeout=45000)
    print("login ok on new host ->", page.url)
    page.screenshot(path=os.path.join(ROOT, "tests", "artifacts", "40_new_host_dashboard.png"), full_page=True)

    page.goto(link, wait_until="domcontentloaded", timeout=45000)
    page.wait_for_timeout(3000)
    if page.locator("input[type=text]:visible").count():
        page.locator("input[type=text]:visible").first.fill("Danny Brooks")
        page.click("button:has-text('NEXT')")
        page.wait_for_timeout(1800)
    if page.locator("button:has-text('SIGN NOW')").count():
        page.click("button:has-text('SIGN NOW')")
        page.wait_for_timeout(1200)
    draw(page, page.locator("canvas:visible").first)
    page.wait_for_timeout(700)
    page.click("button:has-text('NEXT')")
    page.wait_for_selector("button:has-text('Set Today')", timeout=45000)
    page.wait_for_timeout(600)
    page.click("button:has-text('Set Today')")
    page.wait_for_timeout(900)
    page.click("button:has-text('COMPLETE')")
    try:
        page.wait_for_url(lambda u: u.rstrip("/") == st["sow_submission"]["redirect"].rstrip("/"), timeout=20000)
    except Exception:
        pass
    print("after completion url:", page.url)
    page.screenshot(path=os.path.join(ROOT, "tests", "artifacts", "41_new_host_completed.png"), full_page=True)
    b.close()

s = api("GET", f"/api/submissions/{sub['submission_id']}")
print("submission status:", s["status"], [(x["role"], x["status"]) for x in s["submitters"]])
assert s["status"] == "completed"
print("DOMAIN CHECK PASSED")
