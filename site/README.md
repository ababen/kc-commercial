# DanielCommercial.com (static site)

Version D "Coastal podium" brand (`/brand/`). Rules: `plans/codex-buildout-plan.md`. No framework, no dependencies.

- Content: one function per page in `build.py`; facts (phone, address, license line, disclaimer) are constants at the top.
- One template (`page()`) carries the header, menu, footer, license line, metadata, JSON-LD and the draft banner.
- Styles: `assets/site.css` (tokens at the top). Behaviour: `assets/site.js` (menu, forms, analytics events).
- Static files: `static/` is copied to the site root (headshot, favicons from the monogram, section photos in `static/img/`).
- Forms post JSON to `/api/lead/` (`api/lead.js`) with `form`, `role`, a separate unchecked `sms_consent`, and the `company_website` honeypot. Do not send test submissions to production.
- Build: `python3 site/build.py` → `site/dist/` (committed). Preview: `cd site/dist && python3 -m http.server 8000`.
- Launch switches in `build.py`: `NOINDEX` (off since Dec 21, 2026, on Alex's go-ahead), `DRAFT`, `SITE_URL`. Don't change them without Alex.
- IndexNow key: `static/7c6e57aa370fa7b20476c570adee9348.txt`. It must stay at the site root.
