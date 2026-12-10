import email, json, os, time, urllib.request
from email import policy
from playwright.sync_api import sync_playwright
from common import env, BASE, artifacts

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
e = env(); TOKEN = e["DOCUSEAL_API_KEY"]
ART = "landing_copy_2026-12-10"
assert BASE == "https://agreements.diallux-ai.com", BASE

PHRASES = [
    "Private signing platform by Diallux AI",
    "Built for binding agreements",
    "Sign from anywhere",
    "Private by design",
    "A record you can rely on",
]
BANNED = ["open source", "github", "docuseal.com"]
FOOTER = "Secured by DocuSeal"


def api(method, path, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        BASE + path, data=data, method=method,
        headers={"X-Auth-Token": TOKEN, "Content-Type": "application/json", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        body = r.read().decode()
        return json.loads(body) if body.strip() else {}


def draw(page, canvas):
    box = canvas.bounding_box(); x, y, w, h = box["x"], box["y"], box["width"], box["height"]
    pts = [(0.08, 0.62), (0.15, 0.4), (0.22, 0.3), (0.27, 0.42), (0.3, 0.6), (0.35, 0.48),
           (0.42, 0.33), (0.5, 0.28), (0.55, 0.45), (0.6, 0.62), (0.66, 0.4), (0.73, 0.3),
           (0.8, 0.36), (0.86, 0.55), (0.93, 0.48)]
    page.mouse.move(x + w * pts[0][0], y + h * pts[0][1]); page.mouse.down()
    for px, py in pts[1:]:
        page.mouse.move(x + w * px, y + h * py, steps=10)
    page.mouse.up()


def assert_clean(text, label, allow_footer=False):
    low = text.lower()
    for b in BANNED:
        assert b not in low, f"{label}: banned string {b!r} found"
    if not allow_footer:
        assert FOOTER.lower() not in low or label in ("completed",), f"{label}: footer unexpected"


def sign(page, slug, name):
    page.goto(BASE + "/s/" + slug, wait_until="domcontentloaded", timeout=45000)
    page.wait_for_timeout(3000)
    signing_text = page.inner_text("body")
    print(f"signing page footer count: {signing_text.count(FOOTER)}")
    assert FOOTER in signing_text, "signing page: footer missing"
    if page.locator("input[type=text]:visible").count():
        page.locator("input[type=text]:visible").first.fill(name)
        page.click("button:has-text('NEXT')")
        page.wait_for_timeout(2000)
    if page.locator("button:has-text('SIGN NOW')").count():
        page.click("button:has-text('SIGN NOW')")
        page.wait_for_timeout(1500)
    cv = page.locator("canvas:visible").first
    draw(page, cv)
    page.wait_for_timeout(800)
    page.click("button:has-text('NEXT')")
    page.wait_for_timeout(2200)
    if page.locator("button:has-text('Set Today')").count():
        page.click("button:has-text('Set Today')")
        page.wait_for_timeout(800)
    else:
        di = page.locator("input[type=date]:visible")
        if di.count():
            di.first.fill(time.strftime("%Y-%m-%d"))
    page.click("button:has-text('COMPLETE')")
    page.wait_for_timeout(3000)
    return page.inner_text("body")


def mail_text(path):
    with open(path, "rb") as f:
        msg = email.message_from_binary_file(f, policy=policy.default)
    texts = []
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() in ("text/plain", "text/html"):
                try:
                    texts.append(part.get_content() or "")
                except Exception:
                    pass
    else:
        texts.append(msg.get_content() or "")
    return "\n".join(texts)


results = {}
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=["--no-sandbox"])
    page = b.new_page(viewport={"width": 1440, "height": 1000})
    page.goto(BASE + "/", wait_until="domcontentloaded", timeout=45000)
    page.wait_for_timeout(1500)
    text = page.inner_text("body")
    for ph in PHRASES:
        assert ph in text, f"landing: missing phrase {ph!r}"
    low = text.lower()
    for bad in BANNED:
        assert bad not in low, f"landing: banned {bad!r}"
    page.screenshot(path=artifacts(ART, "landing_desktop.png"), full_page=True)
    results["landing_desktop"] = "ok"

    link = page.locator("a:has-text('Sign In')")
    if link.count():
        link.first.click()
    else:
        page.goto(BASE + "/sign_in", wait_until="domcontentloaded", timeout=45000)
    page.wait_for_timeout(1500)
    assert "sign_in" in page.url or "sign in" in page.inner_text("body").lower(), "sign-in page did not load"
    signin_text = page.inner_text("body")
    assert "Secure access to Diallux AI's private signing platform." in signin_text
    assert "open source" not in signin_text.lower()
    page.screenshot(path=artifacts(ART, "sign_in.png"), full_page=True)
    results["sign_in"] = "ok"

    m = b.new_page(viewport={"width": 390, "height": 844})
    m.goto(BASE + "/", wait_until="domcontentloaded", timeout=45000)
    m.wait_for_timeout(1500)
    mtext = m.inner_text("body")
    for ph in PHRASES:
        assert ph in mtext, f"mobile landing: missing phrase {ph!r}"
    m.screenshot(path=artifacts(ART, "landing_mobile.png"), full_page=True)
    results["landing_mobile"] = "ok"

    resp = api("POST", "/api/submissions", {
        "template_id": 2,
        "send_email": False,
        "submitters": [{"role": "Client", "name": "Copy Check", "email": "admin@diallux-ai.com"}],
    })
    sub = (resp if isinstance(resp, list) else [resp])[0]
    sid, slug = sub["submission_id"], sub["slug"]
    print("signing throwaway submission", sid, slug)
    completed = sign(page, slug, "Copy Check")
    count = completed.count(FOOTER)
    print(f"completed page footer count: {count}")
    assert FOOTER in completed, "completed page: footer missing"
    lowc = completed.lower()
    for bad in BANNED + ["create a free account"]:
        assert bad not in lowc, f"completed page: banned {bad!r}"
    page.screenshot(path=artifacts(ART, "completed.png"), full_page=True)
    try:
        api("DELETE", f"/api/submissions/{sid}")
        print("archived submission", sid)
    except Exception as ex:
        print("archive failed:", ex)
    results["signing_completed_footer"] = f"ok (footer x{count})"

    mail_start = time.time() - 5
    resp = api("POST", "/api/submissions", {
        "template_id": 2,
        "send_email": True,
        "submitters": [{"role": "Client", "name": "Copy Check Email", "email": "admin@diallux-ai.com"}],
    })
    sub2 = (resp if isinstance(resp, list) else [resp])[0]
    sid2, slug2 = sub2["submission_id"], sub2["slug"]
    print("email throwaway submission", sid2)
    maildir = "/var/mail/virtual/admin/new"
    found = None
    deadline = time.time() + 90
    while time.time() < deadline and not found:
        for f in sorted(os.listdir(maildir), key=lambda x: os.path.getmtime(os.path.join(maildir, x)), reverse=True)[:8]:
            fp = os.path.join(maildir, f)
            if os.path.getmtime(fp) < mail_start:
                continue
            body = mail_text(fp)
            if "Sent securely via DocuSeal" in body and ("/s/" + slug2) in body:
                found = body
                print("email found:", f)
                break
        if not found:
            time.sleep(3)
    assert found, "invitation email with new footer not found"
    assert "Sent securely via DocuSeal — a Diallux AI platform." in found, "email footer text mismatch"
    assert "open source" not in found.lower(), "email: open source wording present"
    try:
        api("DELETE", f"/api/submissions/{sid2}")
        print("archived submission", sid2)
    except Exception as ex:
        print("archive failed:", ex)
    results["email_footer"] = "ok"

    b.close()

print("==== DATA INTACT ====")
tpl = api("GET", "/api/templates?limit=10")
print([(t["id"], t["name"]) for t in tpl["data"]])
subs = api("GET", "/api/submissions?limit=10")
print([(s["id"], s["status"]) for s in subs["data"]])
print("==== RESULTS ====")
for k, v in results.items():
    print(k, v)
print("T5_COPY_VERIFY_OK")
