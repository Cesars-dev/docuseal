import json
from playwright.sync_api import sync_playwright
from common import BASE, artifacts
st = json.load(open("tests/state.json"))
slug = st["msa_submission"]["submitters"][1]["slug"]
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=["--no-sandbox"])
    page = b.new_page(viewport={"width": 1280, "height": 900})
    page.goto(BASE + "/s/" + slug, wait_until="domcontentloaded", timeout=45000)
    page.wait_for_timeout(3000)
    print("initial:", page.inner_text("body")[:400].replace("\n"," | "))
    inp = page.locator("input[type=text]:visible")
    if inp.count():
        inp.first.fill("Julio Cesar")
        page.click("button:has-text('NEXT')")
        page.wait_for_timeout(2000)
    if page.locator("button:has-text('SIGN NOW')").count():
        page.click("button:has-text('SIGN NOW')")
        page.wait_for_timeout(1500)
    print("BODY:", page.inner_text("body")[:700].replace("\n"," | "))
    print("BUTTONS:", [t for t in page.locator("button:visible").all_inner_texts() if t.strip()])
    print("TABS:", [t for t in page.locator("[role=tab]:visible, .tab:visible").all_inner_texts() if t.strip()])
    print("FILES:", [ (i.get_attribute("accept"), i.get_attribute("name")) for i in page.locator("input[type=file]").all()])
    print("CANVAS:", page.locator("canvas:visible").count())
    page.screenshot(path=artifacts("22_provider_signature_step.png"), full_page=True)
    b.close()
