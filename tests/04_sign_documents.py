import json, os, time, urllib.request
from playwright.sync_api import sync_playwright
from common import env, BASE, artifacts

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIX = os.path.join(ROOT, "tests", "fixtures")
e = env(); TOKEN = e["DOCUSEAL_API_KEY"]
st = json.load(open(os.path.join(ROOT, "tests", "state.json")))

def api(path):
    req = urllib.request.Request(BASE + path, headers={"X-Auth-Token": TOKEN, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode())

def draw(page, canvas):
    box = canvas.bounding_box()
    x, y, w, h = box["x"], box["y"], box["width"], box["height"]
    pts = [(0.08,0.62),(0.15,0.4),(0.22,0.3),(0.27,0.42),(0.3,0.6),(0.35,0.48),
           (0.42,0.33),(0.5,0.28),(0.55,0.45),(0.6,0.62),(0.66,0.4),(0.73,0.3),
           (0.8,0.36),(0.86,0.55),(0.93,0.48)]
    page.mouse.move(x + w*pts[0][0], y + h*pts[0][1])
    page.mouse.down()
    for px, py in pts[1:]:
        page.mouse.move(x + w*px, y + h*py, steps=10)
    page.mouse.up()

def sign(page, slug, kind, name, tag, redirect=None):
    page.goto(BASE + "/s/" + slug, wait_until="domcontentloaded", timeout=45000)
    page.wait_for_timeout(3000)
    if page.locator("input[type=text]:visible").count():
        page.locator("input[type=text]:visible").first.fill(name)
        page.click("button:has-text('NEXT')")
        page.wait_for_timeout(2000)
    if page.locator("button:has-text('SIGN NOW')").count():
        page.click("button:has-text('SIGN NOW')")
        page.wait_for_timeout(1500)
    if kind == "upload":
        fi = page.locator("input[type=file]")
        assert fi.count() >= 1, "no file input on upload step"
        fi.first.set_input_files(os.path.join(FIX, "sig_provider.png"))
        page.wait_for_timeout(2500)
        page.screenshot(path=artifacts(f"30{tag}_signature_uploaded.png"), full_page=True)
    else:
        cv = page.locator("canvas:visible").first
        draw(page, cv)
        page.wait_for_timeout(800)
        page.screenshot(path=artifacts(f"30{tag}_signature_drawn.png"), full_page=True)
    page.click("button:has-text('NEXT')")
    page.wait_for_timeout(2200)
    if page.locator("button:has-text('Set Today')").count():
        page.click("button:has-text('Set Today')")
        page.wait_for_timeout(800)
    else:
        di = page.locator("input[type=date]:visible")
        if di.count():
            di.first.fill(time.strftime("%Y-%m-%d"))
    page.screenshot(path=artifacts(f"31{tag}_date.png"), full_page=True)
    page.click("button:has-text('COMPLETE')")
    page.wait_for_timeout(3000)
    if redirect:
        try:
            page.wait_for_url(lambda u: u.rstrip("/") == redirect.rstrip("/"), timeout=15000)
        except Exception:
            pass
    print(f"{tag} completed -> url={page.url} body={page.inner_text('body')[:200]!r}")
    page.screenshot(path=artifacts(f"32{tag}_completed.png"), full_page=True)
    return page.url

with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=["--no-sandbox"])
    page = b.new_page(viewport={"width": 1280, "height": 900})

    prov = st["msa_submission"]["submitters"][1]
    url1 = sign(page, prov["slug"], "upload", "Julio Cesar", "provider")

    sow = st["sow_submission"]["submitters"][0]
    url2 = sign(page, sow["slug"], "draw", "Danny Brooks", "sow", redirect=st["sow_submission"]["redirect"])
    b.close()

print("==== API STATUS ====")
for key, sid in [("msa", st["msa_submission"]["id"]), ("sow", st["sow_submission"]["id"])]:
    s = api(f"/api/submissions/{sid}")
    print(key, sid, "status:", s["status"], "submitters:", [(x["role"], x["status"]) for x in s["submitters"]])
    docs = api(f"/api/submissions/{sid}/documents?merge=true")
    sdir = os.path.join(ROOT, "tests", "artifacts", "signed")
    os.makedirs(sdir, exist_ok=True)
    for d in docs["documents"]:
        fn = os.path.join(sdir, f"{key}_signed.pdf")
        req = urllib.request.Request(d["url"])
        with urllib.request.urlopen(req, timeout=120) as r, open(fn, "wb") as f:
            f.write(r.read())
        print(key, "signed pdf:", fn, os.path.getsize(fn), "bytes")
        os.system(f"pdftoppm -png -r 110 -f 1 -l 1 '{fn}' '{sdir}/{key}_page'")
    st.setdefault("signed", {})[key] = {"status": s["status"], "documents": [d["url"] for d in docs["documents"]]}

st["redirect_result"] = {"provider_url": url1, "sow_url": url2}
json.dump(st, open(os.path.join(ROOT, "tests", "state.json"), "w"), indent=2)
print("state.json updated")
