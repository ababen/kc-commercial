# Daniel Real Estate site (brokerage MVP)

Static site built from `briefs/KC_Commercial_Brief.md` and `design-system/`. No framework, no dependencies.

- Edit content in `build.py` (listings in `LISTINGS`, one function per page). Styles in `assets/site.css`; component styles are copied from `design-system/components/bundle.css` at build time.
- Build: `python3 site/build.py` → `site/dist/`
- Preview: `cd site/dist && python3 -m http.server 8000`, then open http://localhost:8000
- Deploy: Vercel builds from `vercel.json` at the repo root (`python3 site/build.py` → `site/dist`). Every push to `main` deploys to production; other branches get preview URLs.

## Before launch

- [ ] Set `FORM_ENDPOINT` in `assets/site.js` to the GoHighLevel inbound webhook. Until then every form tells visitors to call instead of pretending to send.
- [ ] Set `NOINDEX = False` in `build.py` once KC approves the copy and the domain is live.
- [ ] KC confirms both listings are still active and supplies photos and flyers.
- [ ] KC approves the bio, credentials, footer license line and Chapman affiliation wording.
- [ ] Add closed transactions as clients give permission (page shows an honest empty state now).
- [ ] Domain, Google Business Profile and GA4.

Only verified public facts are used. Nothing here is fabricated: no testimonials, results or auction dates.
