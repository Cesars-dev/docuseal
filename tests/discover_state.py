import json
from playwright.sync_api import sync_playwright
from common import BASE, artifacts
st = json.load(open("tests/state.json"))
slug = st["msa_submission"]["submitters"][0]["slug"]
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/s/" + slug, wait_until="domcontentloaded", timeout=45000)
    pg.wait_for_timeout(3000)
    print("URL:", pg.url)
    print("BODY:", pg.inner_text("body")[:700].replace("\n", " | "))
    print("LABELS:", pg.locator(".field-name-label").all_inner_texts())
    print("VISIBLE INPUTS:", [(i.get_attribute("name"), i.get_attribute("type"), i.get_attribute("placeholder")) for i in pg.locator("input:visible").all()])
    print("CANVAS:", pg.locator("canvas").count())
    print("BUTTONS:", [t for t in pg.locator("button:visible").all_inner_texts() if t.strip()])
    pg.screenshot(path=artifacts("14_resume_state.png"), full_page=True)
    b.close()
