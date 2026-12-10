import json, os, time
from playwright.sync_api import sync_playwright
from common import BASE, artifacts
st = json.load(open("tests/state.json"))
slug = st["sow_submission"]["submitters"][0]["slug"]
redirect = st["sow_submission"]["redirect"]
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=["--no-sandbox"])
    page = b.new_page(viewport={"width": 1280, "height": 900})
    page.goto(BASE + "/s/" + slug, wait_until="domcontentloaded", timeout=45000)
    page.wait_for_timeout(3500)
    print("state:", page.inner_text("body")[:300].replace("\n", " | "))
    if page.locator("button:has-text('SIGN NOW')").count():
        page.click("button:has-text('SIGN NOW')")
        page.wait_for_timeout(1500)
    # Wait for date controls (signature already saved); if signature canvas is open, draw again
    if page.locator("canvas:visible").count() and not page.locator("button:has-text('Set Today')").count():
        cv = page.locator("canvas:visible").first
        box = cv.bounding_box()
        x, y, w, h = box["x"], box["y"], box["width"], box["height"]
        pts = [(0.1,0.6),(0.18,0.35),(0.28,0.4),(0.35,0.6),(0.45,0.35),(0.55,0.5),(0.65,0.35),(0.75,0.55),(0.85,0.45)]
        page.mouse.move(x+w*pts[0][0], y+h*pts[0][1]); page.mouse.down()
        for px,py in pts[1:]: page.mouse.move(x+w*px, y+h*py, steps=10)
        page.mouse.up(); page.wait_for_timeout(800)
        page.click("button:has-text('NEXT')")
    page.wait_for_selector("button:has-text('Set Today')", timeout=45000)
    page.wait_for_timeout(800)
    page.click("button:has-text('Set Today')")
    page.wait_for_timeout(1200)
    val = page.locator("input[type=date]:visible").first.input_value()
    print("date value:", val)
    assert val, "date still empty"
    page.screenshot(path=artifacts("33_sow_date_filled.png"), full_page=True)
    page.click("button:has-text('COMPLETE')")
    try:
        page.wait_for_url(lambda u: u.rstrip("/") == redirect.rstrip("/"), timeout=20000)
    except Exception:
        pass
    page.wait_for_timeout(1000)
    print("final url:", page.url)
    print("final body:", page.inner_text("body")[:200].replace("\n", " | "))
    page.screenshot(path=artifacts("34_sow_final.png"), full_page=True)
    b.close()
