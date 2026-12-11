"""Fresh ephemeral context, no credentials or personal screen capture."""

from playwright.sync_api import sync_playwright
from register import O

with sync_playwright() as p:
    b = p.chromium.launch(
        executable_path="/usr/bin/chromium", headless=True, args=["--disable-dev-shm-usage"]
    )
    pg = b.new_page(
        viewport={"width": 1440, "height": 1120},
        device_scale_factor=2,
        locale="ja-JP",
        color_scheme="light",
        reduced_motion="reduce",
    )
    pg.goto(
        "https://openai.com/ja-JP/index/introducing-gpt-6-3-astra/",
        wait_until="domcontentloaded",
        timeout=35000,
    )
    pg.wait_for_timeout(2300)
    btn = pg.get_by_role("button", name="必須でないCookieを拒否")
    if btn.count():
        btn.first.click(timeout=2000)
    pg.wait_for_timeout(800)
    pg.screenshot(path=O / "_private/title.png")
    b.close()
