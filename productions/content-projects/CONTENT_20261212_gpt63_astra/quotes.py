"""Capture the public Japanese announcement at its displayed positions."""

import json, sys
from playwright.sync_api import sync_playwright
from pathlib import Path

P = Path(sys.argv[1]) / "_private"
P.mkdir(exist_ok=True, parents=True)
with sync_playwright() as p:
    b = p.chromium.launch(
        executable_path="/usr/bin/chromium", headless=True, args=["--disable-dev-shm-usage"]
    )
    pg = b.new_page(
        viewport={"width": 1440, "height": 1470},
        device_scale_factor=2.5,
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
    pg.evaluate("document.fonts.ready")
    for key, find in [
        ("limit", "利用枠"),
        ("process", "音を直接"),
        ("long", "見落としがちな"),
        ("score", "KernelGen"),
        ("notice", "順次提供を開始"),
        ("persist", "持続モードを導入"),
    ]:
        node = pg.locator("p").filter(has_text=find).first
        node.evaluate("el=>el.scrollIntoView({block:'center',behavior:'instant'})")
        pg.wait_for_timeout(500)
        node.screenshot(path=P / (key + ".png"), timeout=10000)
    node = pg.locator("figure").filter(has_text="テニスのラリーの再構成").first
    node.evaluate("el=>el.scrollIntoView({block:'center',behavior:'instant'})")
    pg.wait_for_timeout(1500)
    markers = [v.get_attribute("aria-label") for v in node.get_by_role("button").all()]
    (P / "markers.json").write_text(json.dumps(markers, ensure_ascii=False, indent=2))
    print([x for x in markers if x and "バウンド" in x][:4], flush=True)
    node.screenshot(path=P / "demo-all.png")
    for i, mark in enumerate(
        [
            m
            for m in markers
            if m and ("ラケット" in m or "バウンド" in m) and float(m.split(" ")[0]) < 3.0
        ]
    ):
        btn = node.get_by_role("button", name=mark, exact=True).first
        btn.hover()
        pg.wait_for_timeout(650)
        node.screenshot(path=P / f"marker-{i}.png")
        print(mark, node.inner_text()[-170:], flush=True)
    node.get_by_role("button", name="再生", exact=True).first.click(timeout=3500)
    pg.mouse.move(42, 232)
    pg.wait_for_timeout(4830)
    node.get_by_role("button", name="一時停止", exact=True).first.click(timeout=3500)
    node.screenshot(path=P / "demo-shot.png")
    b.close()
