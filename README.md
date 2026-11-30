# The Arts UnCouncil: site

A static site. Its home page leads to the October 2026 report on alternative arts funding and to three data explorers hosted elsewhere. It also hosts the grants catalogue, a PDF of the report, and the original 2013 Bookleteer booklet.

## Deploy to Vercel

The built site is already in `public/`. No build step runs on Vercel.

1. Push this folder to a GitHub repository (or run `vercel` from this folder with the Vercel CLI).
2. Import the repository in Vercel. Framework preset: **Other**. `vercel.json` sets the output directory to `public` and turns on clean URLs (`/report/origins` serves `report/origins.html`).
3. Add your domain in Vercel, then set `SITE_URL` in `build.py` and rebuild so share images use the full address.

## Edit and rebuild

```
pip install markdown          # once
python3 build.py              # rebuilds public/ from content/ and static/
python3 build.py --pdf        # also regenerates the report PDF (needs: pip install playwright; playwright install chromium)
python3 tools/serve.py 8000   # preview at http://127.0.0.1:8000
```

- `content/report-*.md`: report sections, one page each. `{{diagram:kit}}` and `{{diagram:roadmap}}` insert the two diagrams (defined in `build.py`).
- `content/catalogue.md`: the grants catalogue.
- Home, Discuss and Downloads pages are written in `build.py` (`build_home`, `build_discuss`, `build_downloads`).
- Site settings (contact line, version note, site URL) are at the top of `build.py`.
- The home page links to three data explorers hosted elsewhere. Set `ACE_EXPLORER_URL`, `GRADUATE_EXPLORER_URL` and `GALLERIES_EXPLORER_URL` at the top of `build.py`, then rebuild. While an address is empty, its card shows "Link to follow" and has no link.
- `static/`: stylesheet, fonts (Jost and Source Serif 4, SIL Open Font Licence), favicon, share image, downloads.
- Commit `public/` after rebuilding: Vercel serves it as it is.

## Notes

- No JavaScript, no tracking, no cookies. `vercel.json` sets a strict Content Security Policy.
- `tools/split_report.py` was a one-off used to split the original report into pages and apply copy edits. Edit `content/` directly from now on.
- `tools/make_og.py` regenerates `static/og.png`.
