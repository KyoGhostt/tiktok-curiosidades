import sys,json,os
from playwright.sync_api import sync_playwright
OUT,k,NP,FPS,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]); D=os.path.dirname(os.path.abspath(__file__))
spec=open(OUT+"/spec.json").read()
with sync_playwright() as p:
    br=p.chromium.launch(); pg=br.new_page(viewport={"width":576,"height":1024}); pg.goto("file://"+D+"/motor.html"); pg.evaluate("window.SPEC="+spec)
    for n in range(k,N,NP):
        pg.evaluate(f"frame({n/FPS})"); pg.screenshot(path=f"{OUT}/fr/{n:05d}.jpg",type="jpeg",quality=92)
    br.close()
