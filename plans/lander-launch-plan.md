# DanielCommercial.com lander — launch plan

As of 2026-11-18. Covers the lander at `/lander/` (source: `concepts/lander.html`).

## Decisions made (Nov 18)

| Item | Decision |
| --- | --- |
| Bid Calling Champion | 2010 (FAA convention, Stuart) |
| Office | 100 SW Albany Ave, Suite PH, Stuart, FL 34994 |
| Coverage | Martin and St. Lucie first; Palm Beach, Broward, Miami-Dade |
| Phone | (772) 732-0206. Don't say who it rings. |
| Photo | Chapman team-page headshot for now; podium shot later |
| Bid-call recording | None yet; button removed |
| Team name | "Daniel Commercial" approved by Chapman |
| Brokerage license | Chapman Commercial Real Estate, Inc., CQ1067433 (DBPR, current to 2028-03-31) |
| KC licenses | Broker associate BK3435557; auctioneer AU3602 (DBPR, current to 2027-11-30) |
| Auction business (AB) | None current on DBPR (AB3046, AB3939 null and void). Asked KC. |
| Brokerage relationship | Not disclosed on the site |
| Buyer's premium | Not on the site |
| Price range | Broker price opinion disclaimer; no mention of cost |
| Domain | Not yet |

## Open

- KC: Commerce Ave acreage, price, parcel ID(s), flyer, listing link (email drafted Nov 18).
- KC: current AB license number. Until it's known, the lander mentions auctions only as a service, with no auction dates or terms.
- Chapman: written OK to use the team-page headshot.

## 1. Lead delivery to GoHighLevel (built; needs the URL)

Code is done: forms post to `/api/lead` (Vercel Function, `api/lead.js`), which validates, drops honeypot spam and forwards JSON to the URL in `GHL_WEBHOOK_URL`. Until that variable is set the endpoint answers 503 and the form tells visitors to call.

Payload: `name, phone, email, property_address, role, form, page, message, sms_consent, source, submitted_at, tags[], fields{}`.

Steps:
1. GoHighLevel, location 3ReKgV0SjvjeXuZ6EJq6: Automation > Workflows > Create workflow > trigger **Inbound Webhook**. Copy its URL.
2. Send one test submission so GHL captures the sample payload, then map fields: name, phone, email to the contact; `property_address`, `role`, `form`, `sms_consent` to custom fields.
3. Actions: create/update contact; add tags from `tags`; create opportunity in pipeline **Commercial Leads**, stage **New Lead**; internal notification to KC's team; instant email auto-reply. SMS auto-reply only when `sms_consent` is true.
4. Vercel project `kc-commercial` > Settings > Environment Variables: add `GHL_WEBHOOK_URL` for Production and Preview. Redeploy.
5. Test on the preview: submit the price range form, confirm the contact, tags, opportunity and auto-reply in GHL.

## 2. GA4 (plan)

- Create a GA4 property "DanielCommercial.com" and web stream; put the `gtag.js` snippet in the lander `<head>` with the measurement ID.
- Events:
  - `generate_lead` with `form_name: price_range` on a successful form submit (already called in the lander when `gtag` exists).
  - `click_to_call` on every `tel:` link, with `link_location` (header, hero, listing, contact).
  - `form_start` on first focus in the form.
- Mark `generate_lead` and `click_to_call` as key events.
- Cookie/consent: GA4 with IP truncation; mention analytics in the privacy page.
- Link GA4 to Google Search Console once the domain is live.

## 3. Footer pages (plan)

| Link | Plan |
| --- | --- |
| Privacy | One page: what the form collects, why (to respond to the request), where it goes (GoHighLevel CRM), analytics (GA4), how to ask for deletion, contact. Chapman to review. |
| SMS terms | Required for A2P 10DLC registration in GHL: program name, message types (replies to your request, property updates), frequency varies, "Msg & data rates may apply", "Reply STOP to opt out, HELP for help", consent not a condition of service, link to privacy. Must match the wording registered in GHL. |
| Benefit Auctions | Decide: link to KC's separate benefit-auction page/site, or remove the link until it exists. |

## 4. Before the domain goes live

- Set `NOINDEX = False` in `site/build.py` and drop the lander's `noindex` meta (production only).
- Decide whether the lander replaces the current homepage or stays at `/lander/`.
- The existing site (`site/build.py`) still uses the old "Daniel Real Estate" name and 295 Florida Street address; rebrand it or retire it before the domain points here.
