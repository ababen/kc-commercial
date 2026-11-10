# Daniel Real Estate site (brokerage MVP)

Static site built from `briefs/KC_Commercial_Brief.md` and `design-system/`. No framework, no dependencies.

- Edit content in `build.py` (listings in `LISTINGS`, one function per page). Styles in `assets/site.css`; component styles are copied from `design-system/components/bundle.css` at build time.
- Build: `python3 site/build.py` → `site/dist/`
- Preview: `cd site/dist && python3 -m http.server 8000`, then open http://localhost:8000
- Deploy: Vercel builds from `vercel.json` at the repo root (`python3 site/build.py` → `site/dist`). Every push to `main` deploys to production; other branches get preview URLs.

## Three pillars

The site is organized around local expertise, marketing knowledge, and professionalism and integrity. The words are never printed as a slogan; each pillar is carried by a page and a proof:

- **Local:** county pages (`/martin-county/`, `/st-lucie-county/`, `/palm-beach-county/`), Stuart office, pricing from the corridor. Data in `COUNTIES`.
- **Marketing:** `/marketing/`, the written plan and weekly report. Data in `MARKETING_STEPS`.
- **Integrity:** `/how-we-work/`, written commitments, license verification link. Data in `COMMITMENTS`.

Preview builds on Vercel (any branch but `main`) show a "Draft for review" banner. Locally: `DRE_DRAFT=1 python3 site/build.py`.

### Assumptions KC must confirm

These were written without KC's input and are reasonable but unverified. Confirm or correct each before launch:

- [ ] **Marketing plan steps** (`MARKETING_STEPS`): professional photos, floor plan, flyer, aerials, listing platforms, buyer and broker email list, direct outreach, signage, cooperating broker fees, KC showing every property himself, confidentiality agreements.
- [ ] **Weekly written updates** to every seller (promised on home, `/marketing/`, `/how-we-work/`, `/sell/`).
- [ ] **Fees and marketing costs in writing before signing**, no charges added at closing (`COMMITMENTS`, FAQ).
- [ ] **"We tell you when we are the wrong fit"** and **one point of contact through closing.**
- [ ] **Service area:** northern Palm Beach County (Jupiter, Tequesta, Palm Beach Gardens) rather than the whole county; corridors listed per county are geography, not KC's stated specialties.
- [ ] **Auctioneer license** is verifiable through the DBPR lookup (license number not yet on the site).
- [ ] **"Monthly market notes coming soon"** on county pages: remove if KC will not write them.
- [ ] KC is comfortable with "marketing to a deadline is the family trade" (second-generation auctioneer).

No sales figures, market statistics, testimonials or closed deals were invented.

## Before launch

- [ ] Set `FORM_ENDPOINT` in `assets/site.js` to the GoHighLevel inbound webhook. Until then every form tells visitors to call instead of pretending to send.
- [ ] Set `NOINDEX = False` in `build.py` once KC approves the copy and the domain is live.
- [ ] KC confirms both listings are still active and supplies photos and flyers.
- [ ] KC approves the bio, credentials, footer license line and Chapman affiliation wording.
- [ ] Add closed transactions as clients give permission (page shows an honest empty state now).
- [ ] Domain, Google Business Profile and GA4.

Only verified public facts are used. Nothing here is fabricated: no testimonials, results or auction dates.
