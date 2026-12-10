import json
from playwright.sync_api import sync_playwright
from common import BASE, artifacts

st = json.load(open("tests/state.json"))
slug = st["msa_submission"]["submitters"][0]["slug"]
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/s/" + slug, wait_until="domcontentloaded", timeout=45000)
    pg.wait_for_timeout(2500)
    pg.fill("input[name^=values]", "Danny Brooks")
    pg.click("button:has-text('NEXT')")
    pg.wait_for_timeout(2000)
    print("BODY:", pg.inner_text("body")[:800].replace("\n", " | "))
    print("BUTTONS:", [t for t in pg.locator("button:visible").all_inner_texts() if t.strip()])
    print("TABS:", [t for t in pg.locator("[role=tab]:visible, .tab:visible").all_inner_texts() if t.strip()])
    print("CANVAS:", pg.locator("canvas").count(), "FILE:", pg.locator("input[type=file]").count())
    print("INPUTS:", [(i.get_attribute("name"), i.get_attribute("type")) for i in pg.locator("input:visible").all()])
    print("LINKS:", [t for t in pg.locator("a:visible").all_inner_texts() if t.strip()][:10])
    pg.screenshot(path=artifacts("11_signature_modal.png"), full_page=True)
    b.close()
