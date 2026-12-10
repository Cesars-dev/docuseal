import json
from playwright.sync_api import sync_playwright
from common import BASE, artifacts
st = json.load(open("tests/state.json"))
slug = st["msa_submission"]["submitters"][0]["slug"]
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/s/" + slug, wait_until="domcontentloaded", timeout=45000)
    pg.wait_for_timeout(3500)
    for i, c in enumerate(pg.locator("canvas").all()):
        print(i, "visible:", c.is_visible(), "box:", c.bounding_box(), "style:", c.get_attribute("style"))
    print("BODY:", pg.inner_text("body")[:400].replace("\n"," | "))
    print("MODAL:", pg.locator(".modal, [role=dialog]").count())
    pg.screenshot(path=artifacts("17_canvas_state.png"), full_page=True)
    b.close()
