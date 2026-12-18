import sys,json
from playwright.sync_api import sync_playwright
spec=open(sys.argv[2]).read(); ts=[float(x) for x in sys.argv[3].split(",")]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":576,"height":1024}); pg.goto("file://"+sys.argv[1]); pg.evaluate("window.SPEC="+spec)
    for t in ts:
        pg.evaluate(f"frame({t})"); pg.screenshot(path=f"/tmp/t/q_{t:06.2f}.png")
    b.close()
