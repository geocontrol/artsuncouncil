"""Render public/report/all.html to an A4 PDF with Playwright (Chromium)."""
from pathlib import Path

from tools.serve import start

FOOTER = """<div style="width:100%;font-family:Jost,sans-serif;font-size:7.5pt;color:#68625A;
padding:0 14mm;display:flex;justify-content:space-between">
<span>The Arts UnCouncil · Alternative arts funding · October 2026</span>
<span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>"""


def make_pdf(public_dir: Path, out_pdf: Path):
    from playwright.sync_api import sync_playwright

    httpd = start(public_dir)
    url = f"http://127.0.0.1:{httpd.server_address[1]}/report/all"
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(url, wait_until="networkidle")
        page.evaluate("document.fonts.ready")
        page.emulate_media(media="print")
        out_pdf.parent.mkdir(parents=True, exist_ok=True)
        page.pdf(path=str(out_pdf), format="A4", print_background=True,
                 display_header_footer=True, header_template="<span></span>",
                 footer_template=FOOTER,
                 margin={"top": "16mm", "bottom": "18mm", "left": "14mm", "right": "14mm"})
        browser.close()
    httpd.shutdown()
    print("PDF written:", out_pdf, out_pdf.stat().st_size // 1024, "KB")
