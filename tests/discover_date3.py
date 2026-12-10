import json
from playwright.sync_api import sync_playwright
from common import BASE, artifacts
st = json.load(open("tests/state.json"))
slug = st["msa_submission"]["submitters"][0]["slug"]

def draw(page, canvas):
    box = canvas.bounding_box()
    x, y, w, h = box["x"], box["y"], box["width"], box["height"]
    pts = [(0.1,0.6),(0.18,0.35),(0.25,0.28),(0.30,0.45),(0.33,0.62),(0.38,0.5),
           (0.45,0.35),(0.52,0.3),(0.56,0.5),(0.60,0.6),(0.65,0.42),(0.72,0.33),
           (0.78,0.38),(0.84,0.55),(0.9,0.5)]
    page.mouse.move(x + w*pts[0][0], y + h*pts[0][1])
    page.mouse.down()
    for px, py in pts[1:]:
        page.mouse.move(x + w*px, y + h*py, steps=10)
    page.mouse.up()

with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=["--no-sandbox"])
    page = b.new_page(viewport={"width": 1280, "height": 900})
    page.goto(BASE + "/s/" + slug, wait_until="domcontentloaded", timeout=45000)
    page.wait_for_timeout(3000)
    if page.locator("button:has-text('SIGN NOW')").count():
        page.click("button:has-text('SIGN NOW')")
        page.wait_for_timeout(1500)
    cv = page.locator("canvas:visible").first
    print("canvas visible:", cv.is_visible(), cv.bounding_box())
    draw(page, cv)
    page.wait_for_timeout(800)
    page.screenshot(path=artifacts("18_signature_drawn.png"), full_page=True)
    page.click("button:has-text('NEXT')")
    page.wait_for_timeout(2500)
    print("URL:", page.url)
    print("BODY:", page.inner_text("body")[:900].replace("\n", " | "))
    print("LABELS:", page.locator(".field-name-label").all_inner_texts())
    print("VISIBLE INPUTS:", [(i.get_attribute("name"), i.get_attribute("type"), i.get_attribute("placeholder")) for i in page.locator("input:visible").all()])
    print("BUTTONS:", [t for t in page.locator("button:visible").all_inner_texts() if t.strip()])
    page.screenshot(path=artifacts("19_after_signature.png"), full_page=True)
    b.close()
