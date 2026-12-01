#!/usr/bin/env python3
"""Build the Arts UnCouncil holding site into ./public.

    pip install markdown        # once
    python3 build.py            # writes public/
    python3 build.py --pdf      # also regenerates the report PDF (needs Playwright + Chromium)

Content lives in content/*.md. Static files (CSS, fonts, downloads) live in static/.
The output in public/ is plain HTML; Vercel serves it with no build step (see vercel.json).
"""
import re
import shutil
import sys
from pathlib import Path

import markdown

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"
STATIC = ROOT / "static"
OUT = ROOT / "public"

# ---- Site settings: change these in one place -------------------------------
SITE_NAME = "The Arts UnCouncil"
SITE_URL = ""  # e.g. "https://theartsuncouncil.org" once the domain is set; makes share images absolute
CONTACT_HTML = (
    'Get in touch through <a href="https://geekyoto.com">geekyoto.com</a>, '
    'or post with <b>#theartsuncouncil</b>.'
)
VERSION_NOTE = "Site version 0.2, 29 November 2026. Report published 24 October 2026; research checked 23–24 October 2026."
REPORT_PDF = "/downloads/arts-uncouncil-report-2026.pdf"
BOOKLET_PDF = "/downloads/arts-uncouncil-introduction-2013.pdf"

# Data explorers hosted elsewhere. Set each address once the explorer is live.
# While an address is empty, the home page shows the card without a link and says the link is to follow.
ACE_EXPLORER_URL = "https://ace-funding-explorer.vercel.app/"   # Arts Council England funding explorer
GRADUATE_EXPLORER_URL = "https://graduate-shows-calendar.vercel.app/"   # Graduate Shows Calendar: where art and design are taught
GALLERIES_EXPLORER_URL = "https://galleries-directory.vercel.app/"   # Galleries Directory: galleries, with a second view of theatres and music venues

# Report pages in reading order: (slug, source file, short nav label)
REPORT = [
    ("", "report-summary.md", "Summary"),
    ("origins", "report-origins.md", "Origins: 2013"),
    ("landscape", "report-landscape.md", "Current UK funding"),
    ("models", "report-models.md", "Alternative models"),
    ("inclusion", "report-inclusion.md", "Designing for inclusion"),
    ("avenues", "report-avenues.md", "Five proposed avenues"),
    ("relaunch", "report-relaunch.md", "Relaunch plan"),
    ("sources", "report-sources.md", "Sources"),
]

# ---- Diagrams (inline SVG, coloured by CSS) ---------------------------------
def box(x, y, w, h, title, sub, cls="node"):
    return (f'<g class="{cls}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6"/>'
            f'<text class="t" x="{x+12}" y="{y+h/2-3}">{title}</text>'
            f'<text class="s" x="{x+12}" y="{y+h/2+15}">{sub}</text></g>')

def kit_svg():
    sx, sw, px, pw, rx, rw, bh = 24, 184, 262, 196, 512, 224, 56
    srcs = [(98, "Members", "Monthly subscriptions"),
            (186, "Door money + match", "Pitch nights, council"),
            (274, "Grants and levies", "Foundations, councils")]
    routes = [(98, "The Draw", "Random draw among eligible"),
              (170, "Uncouncil Night", "Room vote, mixed shortlist"),
              (242, "Pass It On", "Funded artists fund the next"),
              (314, "Commissioners' Table", "Citizens + mediator commission")]
    pc = 206
    lines = []
    for cy, *_ in srcs:
        lines.append(f'<line x1="{sx+sw}" y1="{cy}" x2="{px}" y2="{pc + (cy-pc)/6}" marker-end="url(#arr)"/>')
    for i, (cy, *_r) in enumerate(routes):
        lines.append(f'<line x1="{px+pw}" y1="{pc-30+20*i}" x2="{rx}" y2="{cy}" marker-end="url(#arr)"/>')
    parts = [box(sx, cy-bh/2, sw, bh, t, s) for cy, t, s in srcs]
    parts += [box(rx, cy-bh/2, rw, bh, t, s) for cy, t, s in routes]
    pot = (f'<g class="node hot"><rect x="{px}" y="{pc-44}" width="{pw}" height="88" rx="6"/>'
           f'<text class="t big" x="{px+pw/2}" y="{pc-12}" text-anchor="middle">The Pot</text>'
           f'<text class="s ink" x="{px+pw/2}" y="{pc+10}" text-anchor="middle">Fiscal host, public accounts</text>'
           f'<text class="s ink" x="{px+pw/2}" y="{pc+28}" text-anchor="middle">Rotating board sets briefs</text></g>')
    return f'''<figure class="diagram">
<div class="scroll"><svg viewBox="0 0 760 352" role="img" aria-labelledby="kit-t kit-d" xmlns="http://www.w3.org/2000/svg">
<title id="kit-t">One fund, four ways to decide who gets it</title>
<desc id="kit-d">Three sources of money (members' subscriptions, door money with match funding, grants and levies) go into one fund, the Pot. The Pot pays out through four routes: the Draw, Uncouncil Night, Pass It On and the Commissioners' Table.</desc>
<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z"/></marker></defs>
<text class="lbl" x="24" y="40">Money in</text><text class="lbl" x="{px+pw/2}" y="40" text-anchor="middle">Held</text><text class="lbl" x="{rx}" y="40">Decided by</text>
<g class="edges">{"".join(lines)}</g>{"".join(parts)}{pot}
</svg></div>
<p class="hint">Scroll sideways to see the whole diagram.</p>
<figcaption>One fund, four ways to decide who gets it.</figcaption>
</figure>'''

def roadmap_svg():
    bw, gap, y0, bh, ax = 172, 8, 40, 136, 204
    phases = [("Set up", "Months 1–2", ["Write kit version 0.1", "Open fiscal host", "Recruit 50 members", "Elect and draw the board"]),
              ("First awards", "Months 3–5", ["Run the first Draw", "First Uncouncil Night", "Board sets the brief"]),
              ("Commission", "Months 6–9", ["Pot commissions start", "Start Pass It On", "Find a Table group", "Apply to foundations"]),
              ("Show and learn", "Months 10–12", ["Public showings", "Publish the evaluation", "Release kit version 1.0", "Start a second chapter"])]
    gates = ["50 members", "First money paid", "Commissions under way"]
    out = []
    for i, (name, months, items) in enumerate(phases):
        x = 24 + i*(bw+gap)
        out.append(f'<g class="phase"><rect x="{x}" y="{y0}" width="{bw}" height="{bh}" rx="6"/>'
                   f'<text class="t" x="{x+12}" y="{y0+24}">{name}</text><text class="s" x="{x+12}" y="{y0+42}">{months}</text>'
                   + "".join(f'<text class="i" x="{x+12}" y="{y0+66+18*j}">{it}</text>' for j, it in enumerate(items)) + "</g>")
    out.append(f'<line class="axis" x1="24" x2="736" y1="{ax}" y2="{ax}"/>')
    for i, g in enumerate(gates):
        gx = 24 + (i+1)*(bw+gap) - gap/2
        out.append(f'<path class="gate" d="M{gx} {ax-7}l7 7l-7 7l-7 -7z"/><text class="s" x="{gx}" y="{ax+28}" text-anchor="middle">{g}</text>')
    out.append(f'<path class="gate hot" d="M729 {ax-7}l7 7l-7 7l-7 -7z"/><text class="t" x="736" y="{ax+48}" text-anchor="end">Evaluation published</text>')
    return f'''<figure class="diagram">
<div class="scroll"><svg viewBox="0 0 760 270" role="img" aria-labelledby="rm-t rm-d" xmlns="http://www.w3.org/2000/svg">
<title id="rm-t">Twelve-month pilot for a first chapter</title>
<desc id="rm-d">Four phases: set up (months 1–2), first awards (months 3–5), commission (months 6–9), show and learn (months 10–12). Checkpoints: 50 members, first money paid, commissions under way, evaluation published.</desc>
{"".join(out)}
</svg></div>
<p class="hint">Scroll sideways to see the whole diagram.</p>
<figcaption>Twelve-month pilot for a first chapter. Phases are shown at equal width, not to scale.</figcaption>
</figure>'''

DIAGRAMS = {"kit": kit_svg, "roadmap": roadmap_svg}

# ---- Markdown ---------------------------------------------------------------
def md_to_html(text):
    text = re.sub(r"\{\{diagram:(\w+)\}\}", lambda m: f"\n\n<!--DIAGRAM:{m.group(1)}-->\n\n", text)
    html = markdown.markdown(text, extensions=["tables", "sane_lists", "smarty"],
                             extension_configs={"smarty": {"smart_angled_quotes": False}})
    html = re.sub(r"<p><!--DIAGRAM:(\w+)--></p>|<!--DIAGRAM:(\w+)-->",
                  lambda m: DIAGRAMS[m.group(1) or m.group(2)](), html)
    # Wrap tables so wide ones scroll on small screens.
    html = html.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
    # External links open normally but are marked for styling.
    html = re.sub(r'<a href="(https?://[^"]+)"', r'<a class="ext" href="\1"', html)
    return html

def split_title(text):
    first, rest = text.split("\n", 1)
    return first.lstrip("# ").strip(), rest

def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

def add_heading_ids(html):
    def rep(m):
        lvl, inner = m.group(1), m.group(2)
        plain = re.sub(r"<[^>]+>", "", inner)
        return f'<h{lvl} id="{slugify(plain)}">{inner}</h{lvl}>'
    return re.sub(r"<h([23])>(.*?)</h\1>", rep, html)

# ---- Page shell -------------------------------------------------------------
NAV = [("/report", "Report"), ("/#explorers", "Explorers"), ("/catalogue", "Catalogue"), ("/downloads", "Downloads"), ("/discuss", "Discuss")]

def page(title, body, current="", description="", wide=False):
    desc = description or ("Research and proposals for funding arts and cultural work outside the "
                           "established grant system, with a focus on reaching people who rarely get funded.")
    full_title = f"{title} · {SITE_NAME}" if title != SITE_NAME else f"{SITE_NAME}: other ways to fund the arts"
    cur_attr = ' aria-current="page"'
    nav = "".join(
        f'<a class="item" href="{href}"{cur_attr if href == current else ""}>{label}</a>'
        for href, label in NAV)
    return f'''<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full_title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{full_title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:image" content="{SITE_URL}/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/fonts/jost-latin-600-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/source-serif-4-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><nav aria-label="Site">
  <a class="mark" href="/">The Arts <span>Un</span>Council</a>
  <div class="items">{nav}</div>
</nav></header>
<main id="main"{' class="wide"' if wide else ''}>
{body}
</main>
<footer><div class="inner">
  <p>{VERSION_NOTE}</p>
  <p>Written by Mark Simpkins. Text is available under <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>. The original 2013 booklet was made with <a href="https://bookleteer.com">Bookleteer</a> from Proboscis; logo by Nathan Barry.</p>
  <p>A <a href="https://geekyoto.com">geekyoto</a> project.</p>
</div></footer>
</body>
</html>
'''

# ---- Pages ------------------------------------------------------------------
def report_toc(active):
    items = []
    for slug, _src, label in REPORT:
        href = "/report" + (f"/{slug}" if slug else "")
        cur = ' aria-current="page"' if slug == active else ""
        items.append(f'<li><a href="{href}"{cur}>{label}</a></li>')
    links = (f'<p class="dl"><a href="{REPORT_PDF}">Download the report (PDF)</a></p>'
             '<p class="dl"><a href="/report/all">Read on one page</a></p>')
    lst = "<ol>" + "".join(items) + "</ol>"
    current_label = next(l for s, _f, l in REPORT if s == active)
    return (f'<nav class="toc toc-side" aria-label="Report sections"><p class="label">The report</p>{lst}{links}</nav>'
            f'<details class="toc toc-mobile"><summary><span class="label">Report sections</span> {current_label}</summary>'
            f'<nav aria-label="Report sections">{lst}{links}</nav></details>')

def build_report():
    sections = []
    for i, (slug, src, label) in enumerate(REPORT):
        title, rest = split_title((CONTENT / src).read_text())
        html = add_heading_ids(md_to_html(rest))
        sections.append((slug, title, html))
        prev_ = REPORT[i-1] if i > 0 else None
        next_ = REPORT[i+1] if i + 1 < len(REPORT) else None
        pn = '<nav class="pager" aria-label="Previous and next">'
        if prev_:
            pn += f'<a class="prev" href="/report{"/" + prev_[0] if prev_[0] else ""}"><span>Previous</span>{prev_[2]}</a>'
        if next_:
            pn += f'<a class="next" href="/report/{next_[0]}"><span>Next</span>{next_[2]}</a>'
        pn += "</nav>"
        intro = ""
        if slug == "":
            intro = ('<p class="kicker">Report · October 2026</p>')
        body = (f'<div class="report">{report_toc(slug)}<article class="prose">{intro}<h1>{title}</h1>'
                f'{html}{pn}</article></div>')
        path = OUT / "report" / (f"{slug}.html" if slug else "index.html")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(page(title if slug else "Report", body, current="/report", wide=True))
    return sections

def build_all_in_one(sections, catalogue_html):
    """One long page: used for reading in one go and as the PDF source."""
    parts = []
    for slug, title, html in sections:
        parts.append(f'<section class="chapter" id="{slug or "summary"}"><h1>{title}</h1>{html}</section>')
    parts.append(f'<section class="chapter catalogue" id="catalogue"><h1>Appendix: grants, residencies and foundations</h1>{catalogue_html}</section>')
    cover = f'''<section class="cover">
<p class="mark big">The Arts <span>Un</span>Council</p>
<h1>Alternative arts funding</h1>
<p class="sub">Research and five proposals for funding arts and cultural work outside the established grant system, with a focus on reaching people who rarely get funded.</p>
<p class="meta">Mark Simpkins · October 2026<br>Research checked 23–24 October 2026</p>
</section>'''
    toc = "<nav class=\"print-toc\"><h2>Contents</h2><ol>" + "".join(
        f'<li><a href="#{slug or "summary"}">{title}</a></li>' for slug, title, _ in sections
    ) + '<li><a href="#catalogue">Appendix: grants, residencies and foundations</a></li></ol></nav>'
    body = f'<div class="all prose">{cover}{toc}{"".join(parts)}</div>'
    (OUT / "report" / "all.html").write_text(
        page("Full report", body, current="/report", wide=True).replace("<body>", '<body class="onepage">'))

def build_catalogue():
    title, rest = split_title((CONTENT / "catalogue.md").read_text())
    html = add_heading_ids(md_to_html(rest))
    body = f'<article class="prose catalogue"><p class="kicker">Appendix to the report</p><h1>{title}</h1>{html}</article>'
    (OUT / "catalogue.html").write_text(page("Grants catalogue", body, current="/catalogue", wide=True))
    return html

def build_home():
    avenues = [
        ("The Pot", "Members pay a small monthly amount into a shared fund. A board that changes every year, half elected and half drawn at random from members, commissions new work. Members do not choose individual works."),
        ("The Draw", "A one-page application, a check that the applicant is eligible, then a public random draw. Some places are reserved for groups who rarely get funded."),
        ("Uncouncil Night", "A public pitch night. Half the shortlist is chosen by a curator, half drawn at random. The audience votes and every person who pitches is paid."),
        ("The Commissioners' Table", "Residents, a school or a community group say why a new work should exist. A trained mediator proposes artists and the group chooses. Based on New Patrons, which has no UK equivalent."),
        ("Pass It On", "Each funded artist receives a second grant to give to another artist outside their own art form or area, for several rounds."),
    ]
    cards = "".join(f'<div class="card"><h3><span class="n">{i+1}</span>{t}</h3><p>{d}</p></div>'
                    for i, (t, d) in enumerate(avenues))
    # The four things this site leads to: (label, title, description, address, link text)
    tools = [
        ("Report", "Alternative arts funding",
         "What funding exists in the UK in October 2026, who it leaves out, and five methods a local group could use to fund new work. Read it online or download the PDF.",
         "/report", "Read the report"),
        ("Data explorer", "Arts Council England funding",
         "A map and table of the 989 organisations in the Investment Programme for 2023–26, its 2026–27 extension and the Transform programme. It shows which organisations continue to be funded, which are newly funded and which are no longer funded.",
         ACE_EXPLORER_URL, "Open the explorer"),
        ("Data explorer · early data", "Where art and design are taught",
         "198 UK institutions and 1,775 undergraduate courses in art, design, animation and games, fashion, architecture and photography. This is the first step towards an open calendar of graduate shows.",
         GRADUATE_EXPLORER_URL, "Open the explorer"),
        ("Data explorer · early data", "Galleries, theatres and music venues",
         "A map and table of public and commercial galleries across the UK, showing those with evidence behind them, London in most detail. A second view lists theatres and music venues gathered from public sources and not yet verified.",
         GALLERIES_EXPLORER_URL, "Open the explorer"),
    ]
    def tool_card(label, title, desc, href, go):
        inner = f'<p class="label">{label}</p><h3>{title}</h3><p>{desc}</p>'
        if href:
            ext = ' class="tool ext"' if href.startswith("http") else ' class="tool"'
            return f'<li><a{ext} href="{href}">{inner}<p class="go">{go} →</p></a></li>'
        return f'<li><div class="tool pending">{inner}<p class="go">Link to follow</p></div></li>'
    tool_cards = "".join(tool_card(*t) for t in tools)
    body = f'''
<div class="hero">
  <p class="kicker">Research and open data on arts funding</p>
  <h1>Other ways to fund the arts.</h1>
  <p class="lede">The Arts UnCouncil began in 2013 as a short booklet asking how people could fund arts and cultural work themselves, as well as through public funding. This site restarts that discussion. It holds new research on the question, and open data explorers that show where public arts money goes and where new artists and designers are trained.</p>
  <div class="ctas">
    <a class="cta" href="/report">Read the report</a>
    <a class="cta ghost" href="#explorers">See the data explorers</a>
  </div>
</div>

<section aria-labelledby="explorers">
  <h2 class="sec" id="explorers">What is here</h2>
  <ul class="tools">{tool_cards}</ul>
  <p class="note narrow">The explorers use published open data and are separate sites. Each one states its sources and limits.</p>
</section>

<section aria-labelledby="why">
  <h2 class="sec" id="why">Why now</h2>
  <div class="facts">
    <div><p class="label">Arts Council England review</p><p>The Hodge review (December 2025) recommended about £30,000 a year for artists from under-represented backgrounds. The government has accepted the idea but has not set a budget or a date.</p></div>
    <div><p class="label">Funds closing</p><p>Creative Scotland and the Paul Hamlyn Foundation have closed funds at short notice since 2024. Success rates for individual artists run from about 30% down to 3%.</p></div>
    <div><p class="label">New evidence</p><p>Ireland made its basic income for artists permanent after a randomised trial. Research funders that select by random draw report more varied recipients with no loss of quality.</p></div>
  </div>
</section>

<section aria-labelledby="five">
  <h2 class="sec" id="five">Five methods to test</h2>
  <p class="narrow">Each method uses evidence that it either reaches people the grant system misses or pays for work its funders would not have chosen themselves. They are designed to be combined and copied by any local group.</p>
  <div class="cards">{cards}</div>
  <p class="more"><a href="/report/avenues">How each method works, what it costs and its risks →</a></p>
</section>

<section aria-labelledby="read">
  <h2 class="sec" id="read">Read and download</h2>
  <ul class="start">
    <li><a href="/report"><span>The report, section by section</span><span class="go">Read online →</span></a></li>
    <li><a href="{REPORT_PDF}"><span>The full report as a PDF, including the grants catalogue</span><span class="go">Download →</span></a></li>
    <li><a href="/catalogue"><span>71 grants, residencies and foundations, checked October 2026</span><span class="go">Grants catalogue →</span></a></li>
    <li><a href="{BOOKLET_PDF}"><span>The Arts UnCouncil: An Introduction (2013), the original print-and-fold booklet</span><span class="go">Download →</span></a></li>
  </ul>
</section>

<section class="discuss-box" aria-labelledby="talk">
  <h2 class="sec" id="talk">This is a starting point</h2>
  <p>The report is a first draft for discussion, not a finished plan. Disagreements, corrections, missing funders and offers to run a pilot are all welcome.</p>
  <p><a href="/discuss">Questions for discussion →</a></p>
</section>
'''
    (OUT / "index.html").write_text(page(SITE_NAME, body, current=""))

def build_discuss():
    qs = [
        ("Would you pay into a fund if you could not choose what it pays for?", "The 2013 booklet argued that pooling money and handing the choice to someone else is the way to fund work outside people's existing tastes. Is that something people will sign up to?"),
        ("Who should decide?", "An elected board, a board drawn at random, a random draw among applicants, other artists, or local residents. Each produces different work and reaches different people."),
        ("Is a lottery fair?", "Random selection removes bias about taste and background, but ignores need. Reserved places help. Is that enough?"),
        ("Does self-organised funding help or harm the case for public funding?", "It could show public demand for culture, or it could be used to justify further cuts. How should a chapter present what it does?"),
        ("What counts as art or cultural work for a fund like this, and who decides?", "This was the fourth provocation in 2013 and is still open."),
        ("Would you start or join a chapter?", "A first pilot needs a small group of organisers, about 50 members, a venue partner and one or two funders."),
    ]
    items = "".join(f'<li><h3>{q}</h3><p>{d}</p></li>' for q, d in qs)
    body = f'''<article class="prose">
<p class="kicker">Discussion</p>
<h1>Questions for discussion</h1>
<p class="lede">The report is a first draft. These are the questions it leaves open. Comments, disagreement and corrections are welcome, including funders or schemes the research missed.</p>
<ol class="questions">{items}</ol>
<h2 id="take-part">How to take part</h2>
<p>{CONTACT_HTML}</p>
<p>The 2013 provocations are in the <a href="{BOOKLET_PDF}">original booklet</a> and summarised in <a href="/report/origins">Origins</a>.</p>
</article>'''
    (OUT / "discuss.html").write_text(page("Discuss", body, current="/discuss"))

def build_downloads():
    body = f'''<article class="prose">
<p class="kicker">Downloads</p>
<h1>Downloads</h1>
<ul class="start">
  <li><a href="{REPORT_PDF}"><span><b>Alternative arts funding: report (October 2026)</b><br>The full report with the grants catalogue as an appendix. PDF, A4.</span><span class="go">Download →</span></a></li>
  <li><a href="{BOOKLET_PDF}"><span><b>The Arts UnCouncil: An Introduction (2013)</b><br>The original print-and-fold booklet by Mark Simpkins, made with Bookleteer. PDF, 3 pages.</span><span class="go">Download →</span></a></li>
</ul>
<p class="note">Printing the 2013 booklet: print the pages single-sided at 100% scale, then fold along the guides as described on <a href="https://bookleteer.com">bookleteer.com</a>.</p>
</article>'''
    (OUT / "downloads.html").write_text(page("Downloads", body, current="/downloads"))

def build_404():
    body = '<article class="prose"><h1>Page not found</h1><p>The page you asked for does not exist. Go to the <a href="/">home page</a> or the <a href="/report">report</a>.</p></article>'
    (OUT / "404.html").write_text(page("Page not found", body))

def main():
    if OUT.exists():
        keep = OUT / "downloads" / "arts-uncouncil-report-2026.pdf"
        saved = keep.read_bytes() if keep.exists() else None
        shutil.rmtree(OUT)
    else:
        saved = None
    shutil.copytree(STATIC, OUT)
    if saved and not (OUT / "downloads" / "arts-uncouncil-report-2026.pdf").exists():
        (OUT / "downloads" / "arts-uncouncil-report-2026.pdf").write_bytes(saved)
    sections = build_report()
    cat_html = build_catalogue()
    build_all_in_one(sections, cat_html)
    build_home()
    build_discuss()
    build_downloads()
    build_404()
    print("Built", sum(1 for _ in OUT.rglob("*.html")), "pages into", OUT)
    if "--pdf" in sys.argv:
        from tools.make_pdf import make_pdf
        make_pdf(OUT, STATIC / "downloads" / "arts-uncouncil-report-2026.pdf")
        shutil.copy(STATIC / "downloads" / "arts-uncouncil-report-2026.pdf", OUT / "downloads")

if __name__ == "__main__":
    main()
