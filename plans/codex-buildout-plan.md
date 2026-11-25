# Daniel Commercial website — buildout plan for Codex

As of 2026-11-25. Repo: `ababen/kc-commercial`. Live: https://kc-commercial.vercel.app (Vercel project `kc-commercial`, deploys from `main`). Production domain, not connected yet: DanielCommercial.com.

Work through the phases in order. One pull request per phase, opened as a draft against `main`. Do not merge; Alex merges.

## 1. What exists

| Path | What it is |
| --- | --- |
| `concepts/lander.html` | Source of the homepage. `site/build.py` copies it to `site/dist/index.html` and fills `{{SITE_URL}}`. |
| `palm-city-auction/` | Source of `/palm-city-auction/` (page, images, brochure PDF). It and the homepage carry a "Draft · Do not advertise" banner; keep it on every page until Alex says to remove it. |
| `branding/` | Internal brand-review page at `/branding/`. Always noindex. |
| `site/build.py` | Static build, no dependencies. Run `python3 site/build.py`; output is `site/dist/`, which is committed. Holds `PHONE`, `SITE_URL`, `NOINDEX`. |
| `site/build.py` page functions (`sell`, `about`, `listings`, …) | **Legacy inner pages (14).** Old brand. Kept; made safe in Phase 1, redesigned in Phase 4. |
| `api/lead.js` | Vercel Function. Forms POST JSON to `/api/lead/`; it forwards to GoHighLevel via the `GHL_WEBHOOK_URL` env var. Payload spec: `plans/ghl-webhook-handoff.md`. |
| `vercel.json` | Build command, output dir, `trailingSlash: true`, `/lander` redirect. |
| `concepts/COPY.md`, `plans/lander-launch-plan.md` | Copy deck and decisions log. |

Design brief for the full site: Notion, "DanielCommercial.com — Website Rewrite Brief v2" (also summarised in section 4 below).

## 2. Rules that apply to every change

**Facts. Use these exactly; invent nothing.**
- Brand line: "Daniel Commercial" with "Chapman Commercial Real Estate" beside or under it, **never smaller** (Florida Rule 61J2-10.026). The team name is approved by Chapman.
- Never use "Daniel Real Estate", "Daniel Real Estate and Marketing LLC", or 295 Florida Street.
- KC Daniel, Broker Associate, BK3435557. Chapman Commercial Real Estate, Inc., CQ1067433.
- Office: 100 SW Albany Ave, Suite 300, Stuart, FL 34994. Phone: (772) 732-0206, kept in one constant.
- 17+ years. 2010 Florida State Bid Calling Champion. Second-generation auctioneer. Board member, Florida Auctioneers Association. J.D., Nova Southeastern. Former Special Magistrate. Taught law at Indian River State College.
- Coverage: Martin and St. Lucie counties first; Palm Beach, Broward, Miami-Dade.

**Do not publish.**
- No listings. 2201 SE Commerce Ave was removed on purpose (ownership disclosure pending); do not add it or any other listing back. 1001 S Kanner Hwy is not KC's listing.
- No buyer's premium figure. No auctioneer (AU) or auction business (AB) license numbers, removed at Alex's request on Nov 25. No statement of single agent vs. transaction broker.
- No invented stats, testimonials, reviews, closed deals, client names or auction dates. Where content is missing, hide the block; do not show placeholder text on the live site.
- No claim of legal advice. Credentials only: no "expert", "specialist", "your attorney", "read the contract".
- Price ranges: always with "A written price range is a broker price opinion of value. It is not an appraisal and was not prepared by a licensed appraiser." Never say whether it is free.
- The seller of the Palm City auction is never named, in copy, alt text, file names or metadata.

**Forms.** Every form posts JSON to `/api/lead/` with `form` (which form) and `role`. SMS consent is a separate, unchecked checkbox and never a condition of submitting. Include the hidden honeypot field `company_website`. Do not send test submissions to production; it creates real CRM contacts.

**Copy.** Plain and specific; short sentences; the visitor's situation first. Banned: elevate, unlock, seamless, empower, cutting-edge, tailored, navigate, journey, game-changer, robust, holistic, leverage. No "It's not X, it's Y", no rhetorical-question openers. Buttons say what happens ("Call KC", "Send it to KC").

**Design.** The site moves to one system in Phase 3 (Version B plus yellow, with Version C elements). Until Phase 3 lands, leave existing styling alone. No gradients, glass effects, emoji or icon rows. No stock or AI photos of people.

**Search visibility.** Leave `NOINDEX = True`. Do not change `SITE_URL`. Phase 5 is the only place these change.

**Quality bar for every PR.** `python3 site/build.py` runs clean and `site/dist/` is committed. No horizontal scroll at 390 px. No console errors. Lighthouse accessibility 100 on every new page. Every page has a unique `<title>`, meta description, canonical, and the Chapman name in the header.

## 3. Phases

### Phase 1 — Keep the 14 legacy pages; strip what breaks the rules (small)
The legacy pages stay at their current addresses and are redesigned in Phase 4. Do not delete or redirect them. In this phase only make them safe:
1. In `site/build.py`, replace "Daniel Real Estate" and "Daniel Real Estate and Marketing LLC" with the brand line from section 2, and 295 Florida Street with the Albany Ave address, in headers, footers, titles, meta and structured data.
2. Remove both listings (`LISTINGS`, the two listing-detail pages and the cards). `/listings/` shows "No listings are published right now" and the phone number.
3. Replace the bundled "By submitting you agree to receive ... email and SMS" line with the separate, unchecked SMS checkbox.
4. Add the "Draft · Do not advertise" banner to every legacy page until its redesign is approved.

Done when: `grep -ri "Daniel Real Estate\|295 Florida\|1001 S Kanner\|3240 SE Kanner" site/dist` returns nothing and all 14 addresses still load.

### Phase 2 — Launch basics on the homepage
1. **Privacy page** at `/privacy/`: what the forms collect, why, that it goes to a CRM (GoHighLevel), analytics, how to request deletion, contact. Mark it in the PR as needing Chapman's review.
2. **SMS terms page** at `/sms-terms/`: program name "Daniel Commercial updates", message types, "message frequency varies", "Msg & data rates may apply", "Reply STOP to opt out, HELP for help", consent is not a condition of any service, link to privacy.
3. Point the homepage footer links at those two pages. Remove the "Benefit Auctions" footer link (no destination yet).
4. **Analytics:** add Vercel Web Analytics (`/_vercel/insights/script.js`, deferred) to the homepage and the auction page. Fire a custom event on each `tel:` click and on a successful form submit.
5. Put the shared header, footer and form script in one place in `site/build.py` (a small template function) so new pages don't copy-paste them. Keep the homepage's rendered output visually identical.

### Phase 3 — One brand system: Version B plus yellow, with elements of Version C
Decided by Alex on Nov 25. Reference: `/branding/` (source `branding/index.html`) and the auction page.
- **Base (Version B):** navy `#1B2540`, deep navy `#121A30`, sky `#8FB8EA`, blue `#2F66B3`, pale `#EEF2F7`; Montserrat for body and UI; photos edge to edge; one angled edge where a photo or panel meets navy; the type-only logo with the Chapman name at equal size.
- **Added from Version C:** yellow `#F2B705` as the single accent (replaces sky blue on the main button and on the one figure per screen that matters); a yellow label band above hero headlines; heavy condensed capitals (Barlow Condensed 800) for H1 and section titles; the phone number set large.
- Yellow on navy or dark text on yellow only; never yellow text on white. Check every pair at 4.5:1.
- Write the tokens once (CSS custom properties in the shared template), then restyle the homepage, the auction page and `/branding/`'s "chosen" note to match. Regenerate `og-image.jpg` and the favicon. Before building pages, post one screenshot of the restyled homepage hero for Alex's sign-off.

### Phase 4 — Redesign the inner pages (rewrite brief + existing addresses)
Redesign the existing pages in place, in the Phase 3 system; keep each URL. Map: `/sell/`, `/lease/`, `/auctions/`, `/about/`, `/contact/`, `/privacy/` keep their names; `/investors/` becomes Buy & Invest; `/partners/` becomes For Attorneys & Lenders; `/distressed/` stays as the lender and receiver page; `/closed-transactions/` and `/listings/` show an empty state until content is approved; `/benefit-auctions/` stays a short page. Positioning (approved by Alex, Nov 25): the broker the Treasure Coast calls when a commercial property comes with a problem. Build copy around four kinds of work: land and development sites; waterfront and marine; property with a deadline (estates, lender-owned, partner disputes); closing a business (real estate, lease and equipment together, with an auction for the contents). Supporting threads: the price opinion as the first step; 1031 and Opportunity Zone buyers (deadlines only, not tax advice); territory named by town (Stuart, Palm City, Port Salerno, Jensen Beach, Hutchinson Island). No deal names, addresses, figures or client names. Do not use "distressed" as a public label; keep the `/distressed/` address but title the page for lenders and receivers.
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
- Whether `/palm-city-auction/` is approved to be linked from the site.
- The calendar link for lunch-and-learns.
- Wording Chapman wants on the privacy and SMS pages.
