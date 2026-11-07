Daniel Real Estate is a Treasure Coast commercial real estate firm with three doors: brokerage, real estate auctions, and benefit auctions. The brand is a firm, not a listing portal. Everything here is built for one audience: owners in transition and the attorneys, CPAs, bankers and fiduciaries who advise them. Design for people who read contracts for a living.

## Brand

- **Name:** Daniel Real Estate. The firm is the brand; KC Daniel is the face. Write the firm's name as "Daniel Real Estate" in running copy, never "DRE" and never "Daniel's".
- **The person:** Karlin "KC" Daniel. Write "KC Daniel" on first mention, "KC" after. Spelling is Daniel, singular. Credentials in this order when listed: broker, auctioneer, J.D. The J.D. never implies legal representation; use "legal strategist" or "reads the contract," never "your attorney."
- **Wordmark:** There is no logo file. Set the name in `display-lg` weight 500, `brand` ink, with "Real Estate · Auctions" beneath it in `eyebrow`, `ink-muted`. When KC supplies a mark, it replaces this rule and goes under `assets/Logos/`.
- **Three doors:** Brokerage (list, buy, lease), Auctions (sell on a date), Benefit Auctions (book KC). Every header shows all three. A page belongs to one door and says which in its eyebrow.
- **Positioning line:** *Treasure Coast real estate, sold on a date.* Use it as the hero headline on the auction door and the tagline everywhere else.
- **Service area:** Martin, St. Lucie and Palm Beach counties first; Indian River second. Name the county on every listing.

## Voice

Plain, declarative, specific. The reader is busy and skeptical.

- Short sentences. One idea each. Under 20 words where possible.
- Numbers and dates over adjectives. "Closed in 41 days" beats "fast." "10% buyer's premium, $25,000 deposit" beats "competitive terms."
- "We" is the firm. "You" is the reader. Never "our clients" when you mean "you."
- No exclamation marks. No "amazing," "luxury," "stunning," "exclusive," "don't miss."
- Never guarantee an outcome. Say "sold on a date," never "sold for top dollar." Say "terms published before the first bid," never "the best terms."
- Every listing page says what the buyer must do to bid, in order. An inquiry never implies approved bidder status.
- Headlines in sentence case. Eyebrows in uppercase. Buttons in sentence case, verb first: "Register to bid," "Request the packet," "Discuss selling," "Book KC."

Real copy, in voice:

> **Sold on a date.** You pick the date. We publish the terms, show the property, run the room and close it. No months on market, no renegotiation after inspection.

> **For attorneys and CPAs.** When an estate, a partnership or a lender needs a property gone by a date, auction is the process that fits. Here is what we need from you, and what you can tell the client.

> **1001 S Kanner Hwy, Stuart.** 16,000 SF specialty · Martin County · Auction Thursday, Nov 20, 2026, 11:00 a.m. ET · 10% buyer's premium · Preview Nov 13, 10 a.m. to noon.

Copy that is off-brand: "Don't miss this incredible opportunity!" · "Luxury commercial space in the heart of Stuart" · "Contact us today for the best deal."

## Color

Warm paper and navy, with brass for the one moment on each page that matters.

- Ground every page in `surface`. Cards, forms and the header sit on `surface-raised`, separated by a 1px `hairline`, never a shadow.
- All text in `ink`. Metadata, captions and eyebrows in `ink-muted`.
- `brand` (navy) is the firm: primary buttons, links, active nav, the wordmark. `brand-strong` for hover.
- `brass` is the gavel. One brass fill per screen: Register to bid, Book KC, the Live chip. Brass as text uses `brass-text`, never `brass`, in light theme. Text on a brass fill is `on-brass` (dark ink), never white.
- `surface-tint` is the only coastal note: table header rows, the partner callout band, selected rows. Do not add blues, teals or sand beyond it.
- `signal` for deadlines, errors and Withdrawn; `success` for Sold and Closed. Both always carry a word. They differ in lightness, not only hue.
- Dark theme exists for the sticky bid bar, the footer and email dark mode. Every pair above holds 4.5:1 in both themes; brass fills take `on-brass` in both.
- Photography does the visual work. No gradients, no illustrations, no stock people. Property photos in `radius-lg` containers; everything else nearly square.

## Typography

Two families, both from Google Fonts: **Source Serif 4** for everything a person reads, **Public Sans** for everything a person operates.

- Headlines: `display-xl` (hero, one per site), `display-lg` (page and auction titles), `heading`, `subheading`. All weight 500. Serif at 500 reads as a firm; 700 reads as a magazine.
- Running copy: `lead` once under a headline, then `body`. Cards and tables use `body-sm`.
- Interface: `label` on buttons, nav, form labels and table headers. `eyebrow` above headlines and card titles. `caption` for parcel numbers, disclosures, footnotes. `data` for every number in a table or term list, with tabular figures (`font-variant-numeric: tabular-nums`).
- Measure: body text 60 to 72 characters. Never justify.
- Dates: "Thursday, Nov 20, 2026, 11:00 a.m. ET". Always the time zone. Money: "$25,000", no decimals under $1M. Area: "16,000 SF", acreage "56.9 acres".

## Spacing, radius, borders

- 4px base. Cards pad `space-4` on mobile and `space-5` on desktop. Sections pad `space-7` mobile and `space-8` desktop. The hero pads `space-9`.
- Corners stay near square: `radius-sm` for inputs and chips, `radius-md` for buttons and cards, `radius-lg` only around photos and maps, `radius-pill` only for status chips.
- Borders, not shadows. `shadow-float` exists for the sticky bid bar, dropdowns and the mobile nav sheet. Nothing else floats.
- Focus: 2px solid `focus`, 2px offset, on every interactive element.

## Iconography

No icon set yet. Use text labels and the status chip. When icons are needed, use Lucide (SVG, 1.5px stroke, 20px, `currentColor` via inline SVG, not `<img>`) and keep them to interface actions: external link, download, calendar, map pin, phone, mail. No decorative icons, no icons in headlines.

## Layout

- Content column 1120px max, 16px side gutter on mobile. Listing grids: 1 column under 640px, 2 to 1024px, 3 above.
- Every auction page has a sticky bar on mobile with the date and the one brass CTA.
- Every page ends with the partner callout (for attorneys, CPAs and banks) above the footer, except the partner page itself.
- Empty states are honest: "No auctions scheduled. Get alerts for the next one," with the alert form inline, never a blank grid.

## Components

Built from scratch for the three doors; no source codebase. The bundle exposes `window.DanielRE` with: `Button`, `StatusChip`, `SectionHeader`, `AuctionCard`, `TermsTable`, `InquiryForm`, `SiteHeader`. Each has a README with what the consumer provides. Add a component only when a page needs it twice.

## States and compliance

- Status vocabulary for auctions, in this order: Upcoming, Live, Under contract, Sold, Withdrawn. Use these words exactly.
- Per-auction terms (reserve or absolute, deposit, buyer's premium, qualification deadline, closing period, broker participation) appear only when approved for that auction; otherwise the row is omitted, never shown as "TBD".
- Forms collect name, email, phone, role and message. Never IDs, bank statements, proof of funds or wire details.
- Consent copy under every form: "By submitting you agree to receive auction and property updates by email and SMS. Unsubscribe any time."
- The Chapman affiliation and license disclosures appear in the footer and on About, as KC approves them.
