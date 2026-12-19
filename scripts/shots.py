#!/usr/bin/env python3
"""Screenshots of the site (served from ./public) at a few places, for checking how it looks.
Usage: shots.py OUTDIR"""
import sys, os, subprocess, time
from playwright.sync_api import sync_playwright
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
srv = subprocess.Popen([sys.executable, "-m", "http.server", "8099", "-d", "public"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.5)
VIEWS = [  # name, lon, lat, zoom, pitch, bearing, light
  ("zschochersche", 12.3366, 51.3271, 16.4, 0, 0, "day"),
  ("innenstadt3d", 12.3770, 51.3400, 15.4, 50, -20, "day"),
  ("hbf_night", 12.3820, 51.3450, 15.2, 45, 0, "night"),
]
try:
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        for phone in (True, False):
            ctx = b.new_context(viewport={"width":390, "height":780} if phone else {"width":1280, "height":800},
                                device_scale_factor=2 if phone else 1, is_mobile=phone, has_touch=phone)
            pg = ctx.new_page(); pg.goto("http://localhost:8099/", timeout=90000)
            pg.wait_for_function("!document.getElementById('loading')", timeout=90000)
            for name, lon, lat, z, pitch, brg, light in VIEWS:
                for clean in (True, False):
                    pg.evaluate(f"""(() => {{ state.opts.clean = {str(clean).lower()}; applyClean();
                        state.light = '{light}'; atmDirty = true;
                        map.jumpTo({{center:[{lon},{lat}], zoom:{z}, pitch:{pitch}, bearing:{brg}}}); repaint(); }})()""")
                    pg.wait_for_timeout(500)
                    try: pg.wait_for_function("map.areTilesLoaded()", timeout=30000)
                    except Exception: pass
                    pg.wait_for_timeout(2500)
                    pg.screenshot(path=f"{out}/{'phone' if phone else 'desk'}_{name}_{'clean' if clean else 'classic'}.png")
            ctx.close()
        b.close()
finally:
    srv.terminate()

# Also print the pictures into the job log (small JPEGs, base64) - for reading them without artifacts
if os.environ.get("SHOTS_TO_LOG"):
    import base64, glob, io
    from PIL import Image
    for f in sorted(glob.glob(f"{out}/*.png")):
        im = Image.open(f).convert("RGB")
        if im.width > 820: im = im.resize((im.width//2, im.height//2))
        buf = io.BytesIO(); im.save(buf, "JPEG", quality=72)
        print(f"SHOT-BEGIN {os.path.basename(f)[:-4]}")
        b64 = base64.b64encode(buf.getvalue()).decode()
        for i in range(0, len(b64), 4000): print("SHOT-DATA " + b64[i:i+4000])
        print("SHOT-END")
