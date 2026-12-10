from playwright.sync_api import sync_playwright
from common import env, artifacts, BASE

e = env()
email, password = e["DOCUSEAL_ADMIN_EMAIL"], e["DOCUSEAL_ADMIN_PASSWORD"]

with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1440, "height": 1000})
    pg.goto(BASE + "/setup", wait_until="domcontentloaded", timeout=45000)
    pg.wait_for_timeout(1500)
    if "/setup" not in pg.url:
        print("setup already done or redirected:", pg.url)
    else:
        pg.fill('[name="user[first_name]"]', "Julio")
        pg.fill('[name="user[last_name]"]', "Admin")
        pg.fill('[name="user[email]"]', email)
        pg.fill('[name="account[name]"]', "Diallux AI")
        pg.fill('[name="user[password]"]', password)
        pg.fill('[name="encrypted_config[value]"]', BASE)
        pg.evaluate('document.querySelector("[name=\\"account[timezone]\\"]").value = "America/Mexico_City"')
        pg.screenshot(path=artifacts("00_setup_form.png"), full_page=True)
        pg.click('button[type="submit"], input[type="submit"]')
        pg.wait_for_load_state("domcontentloaded", timeout=45000)
        pg.wait_for_timeout(2500)
        print("after submit url:", pg.url)
    pg.screenshot(path=artifacts("00_after_setup.png"), full_page=True)
    body = pg.inner_text("body")[:500].replace("\n", " | ")
    print("body:", body)
    b.close()
