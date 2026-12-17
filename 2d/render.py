import sys,asyncio
from playwright.sync_api import sync_playwright
ts=[float(x) for x in sys.argv[2].split(",")]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":576,"height":1024}); pg.goto("file://"+sys.argv[1])
    for t in ts:
        pg.evaluate(f"frame({t})"); pg.screenshot(path=f"/tmp/t/p2d_{t}.png")
    b.close()
