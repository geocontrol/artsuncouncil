"""Render static/og.png (1200x630 share image) with Playwright."""
from pathlib import Path

HTML = """<!doctype html><html><head><style>
@font-face{font-family:Jost;font-weight:600;src:url(file://%(f)s/jost-latin-600-normal.woff2)}
@font-face{font-family:SS;font-weight:400;src:url(file://%(f)s/source-serif-4-latin-400-normal.woff2)}
body{margin:0;width:1200px;height:630px;background:#FAF9F6;color:#1D1B19;font-family:SS;
display:flex;flex-direction:column;justify-content:center;padding:0 90px;box-sizing:border-box;border-top:14px solid #B83F1A}
.m{font:600 30px Jost;letter-spacing:.06em;text-transform:uppercase}.m span{color:#B83F1A}
h1{font:600 86px/1.05 Jost;margin:40px 0 28px}p{font-size:32px;line-height:1.4;margin:0;max-width:960px;color:#3a3631}
</style></head><body><div class="m">The Arts <span>Un</span>Council</div>
<h1>Other ways to fund the arts.</h1>
<p>Research and five proposals for funding arts and cultural work outside the established grant system.</p></body></html>"""

def main():
    from playwright.sync_api import sync_playwright
    root = Path(__file__).resolve().parent.parent
    html = HTML % {"f": root / "static" / "fonts"}
    tmp = root / "tools" / "_og.html"
    tmp.write_text(html)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1200, "height": 630})
        pg.goto(tmp.as_uri())
        pg.evaluate("document.fonts.ready")
        pg.screenshot(path=str(root / "static" / "og.png"))
        b.close()
    tmp.unlink()

if __name__ == "__main__":
    main()
