import json
from playwright.sync_api import sync_playwright
from common import BASE, artifacts
st = json.load(open("tests/state.json"))
slug = st["msa_submission"]["submitters"][0]["slug"]
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=["--no-sandbox"])
    page = b.new_page(viewport={"width": 1280, "height": 900})
    page.goto(BASE + "/s/" + slug, wait_until="domcontentloaded", timeout=45000)
    page.wait_for_timeout(3000)
    print("initial BODY:", page.inner_text("body")[:500].replace("\n"," | "))
    if page.locator("button:has-text('Set Today')").count():
        page.click("button:has-text('Set Today')")
        page.wait_for_timeout(600)
    page.screenshot(path=artifacts("20_date_filled.png"), full_page=True)
    page.click("button:has-text('COMPLETE')")
    page.wait_for_timeout(2500)
    print("after complete URL:", page.url)
    print("BODY:", page.inner_text("body")[:900].replace("\n", " | "))
    print("CHECKBOXES:", [(c.get_attribute("name"), c.is_checked()) for c in page.locator("input[type=checkbox]:visible").all()])
    print("BUTTONS:", [t for t in page.locator("button:visible").all_inner_texts() if t.strip()])
    page.screenshot(path=artifacts("21_complete_step.png"), full_page=True)
    b.close()
