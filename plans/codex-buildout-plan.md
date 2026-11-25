# Daniel Commercial website — buildout plan for Codex

As of 2026-11-25. Repo: `ababen/kc-commercial`. Live: https://kc-commercial.vercel.app (Vercel project `kc-commercial`, deploys from `main`). Production domain, not connected yet: DanielCommercial.com.

Work through the phases in order. One pull request per phase, opened as a draft against `main`. Do not merge; Alex merges.

## 1. What exists

| Path | What it is |
| --- | --- |
| `concepts/lander.html` | Source of the homepage. `site/build.py` copies it to `site/dist/index.html` and fills `{{SITE_URL}}`. |
| `palm-city-auction/` | Source of `/palm-city-auction/` (page, images, brochure PDF). Carries a "Draft · Do not advertise" banner. |
| `branding/` | Internal brand-review page at `/branding/`. Always noindex. |
| `site/build.py` | Static build, no dependencies. Run `python3 site/build.py`; output is `site/dist/`, which is committed. Holds `PHONE`, `SITE_URL`, `NOINDEX`. |
| `site/build.py` page functions (`sell`, `about`, `listings`, …) | **Legacy inner pages.** Old brand ("Daniel Real Estate", 295 Florida St). Phase 1 removes them. |
| `api/lead.js` | Vercel Function. Forms POST JSON to `/api/lead/`; it forwards to GoHighLevel via the `GHL_WEBHOOK_URL` env var. Payload spec: `plans/ghl-webhook-handoff.md`. |
| `vercel.json` | Build command, output dir, `trailingSlash: true`, `/lander` redirect. |
| `concepts/COPY.md`, `plans/lander-launch-plan.md` | Copy deck and decisions log. |

Design brief for the full site: Notion, "DanielCommercial.com — Website Rewrite Brief v2" (also summarised in section 4 below).

## 2. Rules that apply to every change

**Facts. Use these exactly; invent nothing.**
- Brand line: "Daniel Commercial" with "Chapman Commercial Real Estate" beside or under it, **never smaller** (Florida Rule 61J2-10.026). The team name is approved by Chapman.
- Never use "Daniel Real Estate", "Daniel Real Estate and Marketing LLC", or 295 Florida Street.
- KC Daniel, Broker Associate, BK3435557. Auctioneer AU3602. Chapman Commercial Real Estate, Inc., CQ1067433.
- Office: 100 SW Albany Ave, Suite 300, Stuart, FL 34994. Phone: (772) 732-0206, kept in one constant.
- 17+ years. 2010 Florida State Bid Calling Champion. Second-generation auctioneer. Board member, Florida Auctioneers Association. J.D., Nova Southeastern. Former Special Magistrate. Taught law at Indian River State College.
- Coverage: Martin and St. Lucie counties first; Palm Beach, Broward, Miami-Dade.

**Do not publish.**
- No listings. 2201 SE Commerce Ave was removed on purpose (ownership disclosure pending); do not add it or any other listing back. 1001 S Kanner Hwy is not KC's listing.
- No buyer's premium figure. No auction business (AB) license line. No statement of single agent vs. transaction broker.
- No invented stats, testimonials, reviews, closed deals, client names or auction dates. Where content is missing, hide the block; do not show placeholder text on the live site.
- No claim of legal advice. Credentials only: no "expert", "specialist", "your attorney", "read the contract".
- Price ranges: always with "A written price range is a broker price opinion of value. It is not an appraisal and was not prepared by a licensed appraiser." Never say whether it is free.
- The seller of the Palm City auction is never named, in copy, alt text, file names or metadata.

**Forms.** Every form posts JSON to `/api/lead/` with `form` (which form) and `role`. SMS consent is a separate, unchecked checkbox and never a condition of submitting. Include the hidden honeypot field `company_website`. Do not send test submissions to production; it creates real CRM contacts.

**Copy.** Plain and specific; short sentences; the visitor's situation first. Banned: elevate, unlock, seamless, empower, cutting-edge, tailored, navigate, journey, game-changer, robust, holistic, leverage. No "It's not X, it's Y", no rhetorical-question openers. Buttons say what happens ("Call KC", "Send it to KC").

**Design.** Until Alex confirms the brand decision (Phase 3), new pages use the homepage's system as-is: Gloock (display), Literata (body), Work Sans (UI); navy `#1f3a5f`, deep navy `#142a45`, brass `#b58a2c`, sheet `#fbfaf7`. No gradients, glass effects, emoji or icon rows. No stock or AI photos of people.

**Search visibility.** Leave `NOINDEX = True`. Do not change `SITE_URL`. Phase 5 is the only place these change.

**Quality bar for every PR.** `python3 site/build.py` runs clean and `site/dist/` is committed. No horizontal scroll at 390 px. No console errors. Lighthouse accessibility 100 on every new page. Every page has a unique `<title>`, meta description, canonical, and the Chapman name in the header.

## 3. Phases

### Phase 1 — Remove the legacy pages (small)
1. Delete the legacy page functions, `PAGES`, `LISTINGS`, the listing-detail loop and their helpers from `site/build.py`. Delete `site/assets/site.css`, `site/assets/site.js` and the `design-system/` copy step if nothing else uses them.
2. In `vercel.json`, add temporary (307) redirects to `/` for: `/sell/`, `/lease/`, `/investors/`, `/distressed/`, `/closed-transactions/`, `/partners/`, `/about/`, `/contact/`, `/auctions/`, `/benefit-auctions/`, `/listings/`, `/listings/:slug/`, `/privacy/`.
3. Keep `/`, `/palm-city-auction/`, `/branding/`, `/api/lead/`, the favicon files and `og-image.jpg` working.

Done when: the build outputs only those paths, each legacy URL redirects to `/`, and `grep -ri "Daniel Real Estate\|295 Florida" site/dist` returns nothing.

### Phase 2 — Launch basics on the homepage
1. **Privacy page** at `/privacy/`: what the forms collect, why, that it goes to a CRM (GoHighLevel), analytics, how to request deletion, contact. Mark it in the PR as needing Chapman's review.
2. **SMS terms page** at `/sms-terms/`: program name "Daniel Commercial updates", message types, "message frequency varies", "Msg & data rates may apply", "Reply STOP to opt out, HELP for help", consent is not a condition of any service, link to privacy.
3. Point the homepage footer links at those two pages. Remove the "Benefit Auctions" footer link (no destination yet).
4. **Analytics:** add Vercel Web Analytics (`/_vercel/insights/script.js`, deferred) to the homepage and the auction page. Fire a custom event on each `tel:` click and on a successful form submit.
5. Put the shared header, footer and form script in one place in `site/build.py` (a small template function) so new pages don't copy-paste them. Keep the homepage's rendered output visually identical.

### Phase 3 — Brand decision (blocked; ask Alex first)
The homepage uses the original navy/brass serif look. The auction page uses "Version B, Coastal modern" from `/branding/` (Montserrat; navy `#1B2540`, sky `#8FB8EA`, blue `#2F66B3`, pale `#EEF2F7`; angled edges; no gold). Ask Alex which one the whole site uses. If Version B: restyle the homepage and the Phase 2 template to it, reuse the logo SVG from the auction page, and regenerate `og-image.jpg` and the favicon. Do not start Phase 4 pages in a style that may be thrown away.

### Phase 4 — Inner pages from the rewrite brief
Menu, in this order: **Sell · Buy & Invest · Lease · Auctions · About KC · For Attorneys & Lenders · Contact**, plus a header button "Get a price range". (No Listings page until listings are approved.) Build in this order, one PR each:

1. **`/auctions/`** — H1 "Commercial property auction in Stuart, FL". "Sold on a date you pick", terms published before the first bid, how it works in 4 steps. An "Upcoming auctions" block that links to `/palm-city-auction/` only after Alex confirms that page is approved; until then show the empty state "No auction is scheduled right now" and a "Notify me" form (`form: "Auction alerts"`). No results, no premium.
2. **`/attorneys-lenders/`** — for attorneys, CPAs, lenders and fiduciaries. What to send (the property and the deadline), what the client receives (a written price range and a recommendation), the 4-step referral process, a referral form (`form: "Referral partner"`, fields: name, firm, role, phone, email, property address, deadline), and "Book a lunch-and-learn" as a `tel:` link until a calendar link exists. Do not publish the gated estate guide; its content is not written.
3. **`/sell/`** — H1 "Selling commercial property in an estate or trust". The four exits (list, auction, work it out, lease), the one-recommendation promise, the four "How KC works for you" lines from the homepage, the price-range form with its disclaimer, and an owner FAQ that includes "Whose side are you on?" (answer in `concepts/COPY.md`).
4. **`/buy/`** — buyer representation and 1031 replacement property. Buyer-criteria form (`form: "Buyer criteria"`: name, email, phone, property type, county, price range, timeline, 1031 yes/no). A 1031 note limited to the IRS 45-day and 180-day deadlines, with "This isn't tax advice; a qualified intermediary and your CPA run the exchange."
5. **`/lease/`**, **`/about/`**, **`/contact/`** — short pages. About uses only the facts in section 2 and the existing headshot (`concepts/kc-daniel*.webp`).

Add each finished page to the header menu and to nothing else. Specialties to mention where natural: marinas and waterfront, off-market and private sales ("handled discreetly, under NDA where appropriate"), land, industrial and flex, retail, office.

### Phase 5 — Launch (do not start without Alex's go-ahead)
1. Alex connects DanielCommercial.com to the Vercel project (the domain is currently a parked Cloudflare page).
2. Set `SITE_URL = "https://danielcommercial.com"` and `NOINDEX = False`; the build then opens `robots.txt`, removes the homepage noindex and writes the sitemap. Extend the sitemap to list every approved page.
3. Add `RealEstateAgent` structured data on the new pages, naming Chapman Commercial Real Estate as the parent organization.
4. Keep `/branding/` and any page with the "Do not advertise" banner noindex and out of the sitemap.

## 4. Out of scope
Listings and closed-deal case studies (waiting on approvals), the newsletter and drip campaign, the benefit-auction site, GoHighLevel workflow changes, any outreach, and any change to the auction brochure PDF.

## 5. Questions to raise with Alex, not to guess
- Which brand version the site uses (Phase 3).
- Whether `/palm-city-auction/` is approved to be linked from the site.
- The calendar link for lunch-and-learns.
- Wording Chapman wants on the privacy and SMS pages.
