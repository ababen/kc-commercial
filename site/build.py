#!/usr/bin/env python3
"""Build the Daniel Real Estate brokerage site into site/dist/.

Plain Python, no dependencies. Run:  python3 site/build.py
Content lives in this file (LISTINGS, PAGES); layout in assets/site.css.
Only verified facts go in here. Anything KC has not supplied shows an honest empty state.
"""
import html
import pathlib
import shutil

ROOT = pathlib.Path(__file__).resolve().parent
DIST = ROOT / "dist"
DS = ROOT.parent / "design-system" / "components" / "bundle.css"

PHONE = "(772) 732-0206"
PHONE_TEL = "+17727320206"
ADDRESS = "295 Florida Street, Penthouse, Stuart, FL 34994"
LICENSE = "Florida real estate broker license BK3435557"
# Leave True until KC approves the copy and the domain is live.
# Launch switch. True: robots.txt blocks all, every page is noindex. False: the homepage
# becomes indexable and is the only URL in the sitemap. Old inner pages stay noindex either way.
NOINDEX = True
# Absolute base URL for canonical, Open Graph and the sitemap. Change when DanielCommercial.com is live.
SITE_URL = "https://kc-commercial.vercel.app"

e = html.escape
CUR = ' aria-current="page"'

# ---------------------------------------------------------------- listings
# Source: public Showcase/LoopNet profile, Nov 2026. Confirm status with KC before launch.
LISTINGS = [
    {
        "slug": "3240-se-kanner-hwy-stuart",
        "title": "3240 SE Kanner Hwy, Stuart",
        "address": "3240 SE Kanner Hwy, Stuart, FL 34994",
        "county": "Martin",
        "type": "Office",
        "deal": "For sale",
        "price": "$675,000",
        "sf": "1,100 SF",
        "summary": "1,100 SF office on SE Kanner Highway in Stuart.",
    },
    {
        "slug": "1001-s-kanner-hwy-stuart",
        "title": "1001 S Kanner Hwy, Stuart",
        "address": "1001 S Kanner Hwy, Stuart, FL 34994",
        "county": "Martin",
        "type": "Specialty",
        "deal": "For sale",
        "price": "Price on request",
        "sf": "16,000 SF",
        "summary": "16,000 SF specialty building on Kanner Highway in Stuart.",
    },
]

BROKERAGE_NAV = [
    ("/listings/", "Listings"), ("/sell/", "Sell"), ("/lease/", "Lease"), ("/investors/", "Investors"),
    ("/distressed/", "Distressed and transition"), ("/closed-transactions/", "Closed transactions"),
    ("/partners/", "For attorneys, CPAs and banks"), ("/about/", "About"), ("/contact/", "Contact"),
]
SHORT_NAV = [("/listings/", "Listings"), ("/sell/", "Sell"), ("/lease/", "Lease"), ("/investors/", "Investors"), ("/about/", "About KC"), ("/contact/", "Contact")]
DOORS = [("brokerage", "Brokerage", "/"), ("auctions", "Auctions", "/auctions/"), ("benefit", "Benefit auctions", "/benefit-auctions/")]
ROLES = ["Property owner", "Buyer / investor", "Tenant", "Attorney", "CPA / fiduciary", "Bank / lender", "Broker", "Nonprofit"]


import json
JSONLD = json.dumps({
    "@context": "https://schema.org", "@type": "RealEstateAgent", "name": "Daniel Real Estate",
    "telephone": PHONE, "address": {"@type": "PostalAddress", "streetAddress": "295 Florida Street, Penthouse",
    "addressLocality": "Stuart", "addressRegion": "FL", "postalCode": "34994", "addressCountry": "US"},
    "areaServed": ["Martin County, FL", "St. Lucie County, FL", "Palm Beach County, FL", "Indian River County, FL"],
    "founder": {"@type": "Person", "name": "Karlin \"KC\" Daniel", "jobTitle": "Broker and auctioneer"},
})

# ---------------------------------------------------------------- building blocks
def btn(label, href, variant="primary", size=""):
    sz = " dre-btn--sm" if size == "sm" else ""
    return f'<a class="dre-btn dre-btn--{variant}{sz}" href="{href}">{e(label)}</a>'


def section_header(title, eyebrow=None, lead=None, size="lg", tag=None, brass=False):
    tag = tag or ("h1" if size in ("xl", "lg") else "h2")
    out = '<header class="dre-sh">'
    if eyebrow:
        out += f'<p class="dre-sh__eyebrow{" dre-sh__eyebrow--brass" if brass else ""}">{e(eyebrow)}</p>'
    out += f'<{tag} class="dre-sh__title dre-sh__title--{size}">{e(title)}</{tag}>'
    if lead:
        out += f'<p class="dre-sh__lead">{e(lead)}</p>'
    return out + "</header>"


def form(title, interest, message_label, placeholder, button, default_role="", variant="primary", roles=ROLES, role=True):
    fid = interest.replace(":", "-")
    opts = "".join(f'<option{" selected" if r == default_role else ""}>{e(r)}</option>' for r in roles)

    def field(name, label, kind="text", extra=""):
        i = f"{fid}-{name}"
        if kind == "select":
            ctrl = f'<select id="{i}" name="{name}"><option value="">Select one</option>{opts}</select>'
        elif kind == "textarea":
            ctrl = f'<textarea id="{i}" name="{name}" rows="4" placeholder="{e(extra)}"></textarea>'
        else:
            ac = {"phone": "tel", "email": "email", "name": "name"}.get(name, "off")
            ctrl = f'<input id="{i}" name="{name}" type="{kind}" autocomplete="{ac}">'
        return f'<div class="dre-field"><label for="{i}">{e(label)}</label>{ctrl}</div>'

    return f"""<form class="dre-form" data-inquiry novalidate>
  <h2 class="dre-form__title">{e(title)}</h2>
  <input type="hidden" name="interest" value="{e(interest)}">
  <div class="dre-form__row dre-form__row--2">{field("name", "Name")}{field("email", "Email", "email")}</div>
  {('<div class="dre-form__row dre-form__row--2">' + field("phone", "Phone", "tel") + field("role", "I am a", "select") + '</div>') if role else (field("phone", "Phone", "tel") + f'<input type="hidden" name="role" value="{e(default_role)}">')}
  {field("message", message_label, "textarea", placeholder)}
  <div><button class="dre-btn dre-btn--{variant}" type="submit">{e(button)}</button></div>
  <p data-form-status role="status"></p>
  <p class="trust">Goes to KC directly. We never sell or share your details.</p>
  <p class="dre-form__consent">By submitting you agree to receive property updates by email and SMS. Unsubscribe any time.</p>
</form>"""


def hero_form():
    return f"""<form class="dre-form hero-form" data-inquiry novalidate>
  <h2 class="dre-form__title">What is your property worth?</h2>
  <p class="hero-form__sub">Get a price range and the best way to sell, in writing.</p>
  <input type="hidden" name="interest" value="seller-hero"><input type="hidden" name="role" value="Property owner">
  <div class="dre-field"><label for="hf-property">Property address</label><input id="hf-property" name="property" type="text" autocomplete="street-address"></div>
  <div class="dre-form__row dre-form__row--2">
    <div class="dre-field"><label for="hf-name">Name</label><input id="hf-name" name="name" type="text" autocomplete="name"></div>
    <div class="dre-field"><label for="hf-phone">Phone</label><input id="hf-phone" name="phone" type="tel" autocomplete="tel"></div>
  </div>
  <div class="dre-field"><label for="hf-email">Email</label><input id="hf-email" name="email" type="email" autocomplete="email"></div>
  <div><button class="dre-btn dre-btn--primary hero-form__btn" type="submit">Get my valuation</button></div>
  <p data-form-status role="status"></p>
  <p class="trust">KC calls within one business day. No obligation, no listing agreement.</p>
  <p class="dre-form__consent">By submitting you agree to receive property updates by email and SMS. Unsubscribe any time.</p>
</form>"""


PROOF = [
    ("17+ years", "in commercial and residential transactions"),
    ("2nd generation", "auctioneer; 2010 Florida State Bid Calling Champion"),
    ("Board member", "Florida Auctioneers Association"),
    ("J.D.", "Nova Southeastern; former Special Magistrate"),
]


def proof_strip():
    items = "".join(f'<li><strong>{e(a)}</strong><span>{e(b)}</span></li>' for a, b in PROOF)
    return f'<section class="proof" aria-label="KC Daniel credentials"><div class="wrap"><ul>{items}</ul></div></section>'


def faq(items):
    qs = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in items)
    return f'<div class="faq">{qs}</div>'


SELLER_FAQ = [
    ("Does the valuation cost anything?", "No. You get a price range and a recommended way to sell, in writing, with no obligation."),
    ("Do I have to sign anything to get it?", "No. Nothing is signed until you choose to list or auction, and only after you have seen the terms."),
    ("How do I know whether to list or auction?", "List when you have time and the property will draw buyers on its own. Auction when it must sell by a date: an estate, a partnership split or a lender deadline. KC will recommend one and explain why."),
    ("Who will I deal with?", "KC Daniel, from the first call through closing."),
]


def listing_card(l):
    return f"""<article class="dre-card" data-listing data-type="{e(l['type'])}" data-deal="{e(l['deal'])}" data-county="{e(l['county'])}">
  <div class="dre-card__media"><div class="photo-pending">Photos coming</div></div>
  <div class="dre-card__body">
    <div class="dre-card__eyebrow">{e(l['deal'].upper())} · {e(l['county'].upper())} COUNTY · {e(l['type'].upper())}</div>
    <h3 class="dre-card__title"><a href="/listings/{l['slug']}/" style="color:inherit;text-decoration:none">{e(l['title'])}</a></h3>
    <p class="dre-card__meta">{e(l['sf'])} {e(l['type'].lower())} · {e(l['price'])}</p>
    <div class="dre-card__actions">{btn("View listing", f"/listings/{l['slug']}/", "primary", "sm")}</div>
  </div>
</article>"""


def partner_band():
    return f"""<section class="partner" aria-labelledby="partner-h">
  <div class="wrap">
    <div>
      <p class="eyebrow">For attorneys, CPAs and banks</p>
      <h2 id="partner-h">When a client needs a property sold, leased or worked out, send them to one broker.</h2>
      <p>Estates, partnerships, receiverships and lender-owned property. We list it, auction it or work it out, and we report back to you.</p>
    </div>
    <div>{btn("Refer a client", "/partners/#refer", "secondary")}</div>
  </div>
</section>"""


def page(path, title, description, body, door="brokerage", show_partner=True):
    doors = "".join(
        f'<a class="dre-header__door{" dre-header__door--active" if k == door else ""}" href="{h}"'
        f'{CUR if k == door else ""}>{e(lbl)}</a>' for k, lbl, h in DOORS)
    subnav = ""
    if door == "brokerage":
        items = "".join(
            f'<li><a href="{h}"{CUR if h == path else ""}>{e(lbl)}</a></li>' for h, lbl in SHORT_NAV)
        subnav = f'<nav class="subnav" aria-label="Brokerage"><ul>{items}</ul></nav>'
    sheet_links = "".join(f'<li><a href="{h}">{e(l)}</a></li>' for _, l, h in DOORS)
    sheet_links += "".join(f'<li><a href="{h}">{e(l)}</a></li>' for h, l in BROKERAGE_NAV)
    sheet_links += f'<li><a href="tel:{PHONE_TEL}">Call {PHONE}</a></li>'
    robots = '<meta name="robots" content="noindex, nofollow">'  # legacy pages: never indexed
    full_title = f"{title} | Daniel Real Estate" if path != "/" else title
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(description)}">
{robots}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="/assets/components.css">
<link rel="stylesheet" href="/assets/site.css">
<script defer src="/_vercel/insights/script.js"></script></head>
<body class="dre">
<a class="skip" href="#main">Skip to content</a>
<header class="dre-header">
  <div class="dre-header__inner">
    <a class="dre-header__mark" href="/"><b>Daniel Real Estate</b><span>Real Estate · Auctions</span></a>
    <nav class="dre-header__doors" aria-label="Primary">{doors}</nav>
    <div class="dre-header__spacer"></div>
    <a class="dre-header__phone" href="tel:{PHONE_TEL}">{PHONE}</a>
    {btn("Get a valuation", "/sell/#valuation", "primary", "sm")}
    <button class="nav-toggle" type="button" data-nav-toggle aria-expanded="false" aria-controls="nav-sheet">Menu</button>
  </div>
</header>
<div class="nav-sheet" id="nav-sheet" hidden><ul>{sheet_links}</ul></div>
{subnav}
<main id="main">
{body}
</main>
{partner_band() if show_partner else ""}
<footer class="footer">
  <div class="wrap">
    <div>
      <h2>Daniel Real Estate</h2>
      <p>Commercial real estate on the Treasure Coast. List it, auction it or work it out.</p>
      <p>{e(ADDRESS)}<br><a href="tel:{PHONE_TEL}">{PHONE}</a></p>
    </div>
    <div><h3>Brokerage</h3><ul>
      <li><a href="/listings/">Listings</a></li><li><a href="/sell/">Sell</a></li><li><a href="/lease/">Lease</a></li>
      <li><a href="/investors/">Investors</a></li><li><a href="/distressed/">Distressed and transition</a></li></ul></div>
    <div><h3>Auctions</h3><ul>
      <li><a href="/auctions/">Real estate auctions</a></li><li><a href="/benefit-auctions/">Benefit auctions</a></li>
      <li><a href="/partners/">For attorneys, CPAs and banks</a></li></ul></div>
    <div><h3>Firm</h3><ul>
      <li><a href="/about/">About KC Daniel</a></li><li><a href="/closed-transactions/">Closed transactions</a></li>
      <li><a href="/contact/">Contact</a></li><li><a href="/privacy/">Privacy and consent</a></li></ul></div>
    <div class="legal">Daniel Real Estate and Marketing LLC. {e(LICENSE)}. KC Daniel is a broker affiliated with Chapman Commercial Real Estate, Stuart, Florida. KC holds a law degree; nothing on this site is legal advice or creates an attorney-client relationship.</div>
  </div>
</footer>
<div class="mobilebar"><a class="dre-btn dre-btn--secondary" href="tel:{PHONE_TEL}">Call KC</a><a class="dre-btn dre-btn--primary" href="/sell/#valuation">Get a valuation</a></div>
<script type="application/ld+json">{JSONLD}</script>
<script src="/assets/site.js"></script>
</body>
</html>
"""


# ---------------------------------------------------------------- pages
def home():
    cards = "".join(listing_card(l) for l in LISTINGS)
    return page("/", "Commercial real estate on the Treasure Coast | Daniel Real Estate",
        "Daniel Real Estate lists, auctions and works out commercial property in Martin, St. Lucie and Palm Beach counties. Broker, auctioneer, J.D.",
        f"""<section class="hero"><div class="wrap hero__grid">
  <div>
    {section_header("Sell your commercial property the right way, on your timeline.", "Stuart, Florida · Treasure Coast", "List it, auction it or work it out. One broker who can run the sale and read the contract.", "xl", brass=True)}
    <ul class="checks">
      <li>Written price range and recommended exit</li>
      <li>Office, industrial, flex, retail, specialty and land</li>
      <li>Martin, St. Lucie and Palm Beach counties</li>
    </ul>
    <p class="hero__alt">Buying or leasing? <a href="/listings/">See listings</a> or <a href="/investors/">get deal sheets</a>.</p>
  </div>
  {hero_form()}
</div></section>
{proof_strip()}

<section class="section"><div class="wrap stack">
  {section_header("Three ways to sell. One recommendation.", "How we sell", "We recommend the exit that fits your deadline, not the one that pays us best.", "md")}
  <div class="grid grid--3">
    <div class="panel"><span class="panel__num">01</span><h3>List it</h3><p>Marketed to buyers and cooperating brokers on the open market. Right when time is on your side.</p></div>
    <div class="panel"><span class="panel__num">02</span><h3>Auction it</h3><p>Sold on a date you pick, with terms published before the first bid. Right for estates, partnerships and deadlines.</p></div>
    <div class="panel"><span class="panel__num">03</span><h3>Work it out</h3><p>REO, receivership, non-performing loans and distressed property, handled for lenders and fiduciaries.</p></div>
  </div>
  <p>{btn("Get my valuation", "/sell/#valuation")}</p>
</div></section>

<section class="section"><div class="wrap split split--about">
  <div class="headshot"><div class="photo-pending">Photo of KC Daniel</div></div>
  <div class="stack">
    {section_header("Broker, auctioneer, J.D.", "Meet KC Daniel", None, "md")}
    <div class="prose"><p>KC Daniel has spent more than 17 years in commercial and residential transactions. He is a second-generation auctioneer, a 2010 Florida State Bid Calling Champion and a board member of the Florida Auctioneers Association.</p>
    <p>He has served as a Special Magistrate and taught law at Indian River State College. That background shows up in the contract, not in a sales pitch.</p></div>
    <p>{btn("Read KC's background", "/about/", "secondary")}</p>
  </div>
</div></section>

<section class="section"><div class="wrap stack">
  {section_header("Current listings", "For buyers and tenants", None, "md")}
  <div class="grid grid--3">{cards}</div>
  <p>{btn("All listings", "/listings/", "secondary")}</p>
</div></section>

<section class="section"><div class="wrap split">
  <div class="stack">{section_header("Questions owners ask first", "Before you call", None, "md")}{faq(SELLER_FAQ)}</div>
  <div class="cta-box"><h2>Ready when you are.</h2><p>Call <a href="tel:{PHONE_TEL}">{PHONE}</a> or send the address.</p>{btn("Get my valuation", "/sell/#valuation")}</div>
</div></section>""")


def listings_index():
    cards = "".join(listing_card(l) for l in LISTINGS)
    def sel(name, label, vals):
        o = "".join(f"<option>{e(v)}</option>" for v in vals)
        return f'<div class="dre-field"><label for="f-{name}">{label}</label><select id="f-{name}" data-filter="{name}"><option value="">All</option>{o}</select></div>'
    types = sorted({l["type"] for l in LISTINGS} | {"Industrial", "Flex", "Retail", "Multifamily", "Land"})
    return page("/listings/", "Commercial property for sale and lease in Stuart and the Treasure Coast",
        "Commercial listings from Daniel Real Estate: office, industrial, flex, retail and specialty property in Martin, St. Lucie and Palm Beach counties.",
        f"""<section class="hero"><div class="wrap">
  {section_header("Listings", "Brokerage", "Commercial property for sale and lease on the Treasure Coast.")}
</div></section>
<section class="section"><div class="wrap">
  <div class="filters">
    {sel("deal", "For sale or lease", ["For sale", "For lease"])}
    {sel("type", "Property type", types)}
    {sel("county", "County", ["Martin", "St. Lucie", "Palm Beach", "Indian River"])}
  </div>
  <div class="grid grid--3">{cards}</div>
  <div class="empty" id="listings-empty" hidden>
    <h3>Nothing matches right now.</h3>
    <p>Get an email when a property like this comes on the market.</p>
    <p>{btn("Get deal alerts", "/investors/")}</p>
  </div>
</div></section>""")


def listing_detail(l):
    rows = [("Address", l["address"]), ("County", l["county"] + " County"), ("Property type", l["type"]),
            ("Status", l["deal"]), ("Price", l["price"]), ("Building size", l["sf"])]
    facts = "".join(f'<tr><th scope="row">{e(k)}</th><td>{e(v)}</td></tr>' for k, v in rows)
    return page(f"/listings/{l['slug']}/", f"{l['title']}, {l['sf']} {l['type'].lower()} {l['deal'].lower()}",
        f"{l['address']}: {l['sf']} {l['type'].lower()}, {l['deal'].lower()}, {l['price']}. Listed by KC Daniel, Daniel Real Estate.",
        f"""<section class="hero"><div class="wrap">
  {section_header(l["title"], f"{l['deal']} · {l['county']} County · {l['type']}", l["summary"])}
</div></section>
<section class="section"><div class="wrap split">
  <div class="stack">
    <div class="detail-media"><div class="photo-pending">Photos and flyer coming. Request the flyer for current details.</div></div>
    <table class="facts"><tbody>{facts}</tbody></table>
    <p class="caption">Information from sources believed reliable but not guaranteed. Buyers should verify all details.</p>
    <p>{btn("Back to listings", "/listings/", "quiet")}</p>
  </div>
  {form("Request the flyer or a tour", "listing:" + l["slug"], "Questions or tour times", "Best days and times to see it", "Request the flyer", "Buyer / investor")}
</div></section>""")


def sell():
    return page("/sell/", "Sell commercial property in Stuart and the Treasure Coast",
        "Sell commercial property with a listing, an auction or a workout. Request a valuation from KC Daniel, Daniel Real Estate.",
        f"""<section class="hero"><div class="wrap">
  {section_header("Sell your commercial property on your timeline.", "Brokerage · Sell", "We price it, pick the exit that fits your deadline and run the sale through closing.")}
</div></section>
<section class="section"><div class="wrap split">
  <div class="prose">
    <h2>List or auction?</h2>
    <p><strong>List it</strong> when you have time and the property will draw buyers on its own. You set a price and negotiate offers.</p>
    <p><strong>Auction it</strong> when you need it sold by a date: an estate, a partnership split, a lender deadline. Terms are published before the first bid and the property sells on the day.</p>
    <p><strong>Work it out</strong> when the property or the loan is in trouble. See <a href="/distressed/">distressed and transition</a>.</p>
    <h2>What happens next</h2>
    <ol class="steps">
      <li><span><strong>You tell us about the property.</strong> Address, type, size and your timeline.</span></li>
      <li><span><strong>KC reviews it.</strong> He calls you within one business day.</span></li>
      <li><span><strong>We recommend an exit and a price range.</strong> In writing, with the reasoning.</span></li>
      <li><span><strong>You decide.</strong> No obligation until you sign a listing or auction agreement.</span></li>
    </ol>
    <h2>Common questions</h2>
    {faq(SELLER_FAQ)}
  </div>
  <div id="valuation">{form("Get a written valuation", "seller", "Property address and timing", "Address, property type, size, and when you want to sell", "Get my valuation", "Property owner", role=False)}</div>
</div></section>""")


def lease():
    return page("/lease/", "Commercial space for lease and landlord representation, Treasure Coast",
        "Office, flex and industrial space for lease in Stuart and the Treasure Coast. Landlord representation and tenant searches by Daniel Real Estate.",
        f"""<section class="hero"><div class="wrap">
  {section_header("Lease space, or lease out yours.", "Brokerage · Lease", "Landlord representation and tenant searches for office, flex, industrial and retail space.")}
</div></section>
<section class="section"><div class="wrap split">
  <div class="prose">
    <h2>For landlords</h2>
    <p>We market the space, qualify tenants and negotiate the lease. You get a written proposal with the asking rate, the marketing plan and the timeline before you commit.</p>
    <h2>For tenants</h2>
    <p>Tell us the size, the area and the move-in date. We search listed and unlisted space and review the lease terms with you before you sign.</p>
    <p class="muted">No spaces are listed for lease right now. Send your requirements and we will tell you what fits.</p>
  </div>
  {form("Request a proposal or a space search", "lease", "Space and timing", "Landlord: address and size. Tenant: size, area and move-in date.", "Send request", "Property owner")}
</div></section>""")


def investors():
    return page("/investors/", "Commercial real estate investment opportunities, Treasure Coast",
        "On-market, off-market and distressed commercial property on the Treasure Coast. Get Daniel Real Estate deal sheets and the auction calendar.",
        f"""<section class="hero"><div class="wrap">
  {section_header("Deal flow on the Treasure Coast.", "Brokerage · Investors", "New listings, off-market property and the auction calendar, sent when there is something to send.")}
</div></section>
<section class="section"><div class="wrap split">
  <div class="prose">
    <h2>What you get</h2>
    <ul>
      <li>New listings before they are widely marketed.</li>
      <li>Off-market and distressed property: REO, receivership and estate sales.</li>
      <li>Auction dates, terms and preview times as soon as they are approved.</li>
    </ul>
    <h2>Tell us your criteria</h2>
    <p>Property type, county, size and price range. We only send what matches.</p>
  </div>
  {form("Get deal sheets", "investor", "Your buy criteria", "Property type, county, size, price range, cash or financed", "Get deal sheets", "Buyer / investor")}
</div></section>""")


def distressed():
    return page("/distressed/", "REO, receivership and distressed commercial property, Florida",
        "Daniel Real Estate handles REO, receivership, non-performing loans, workouts and estate property for lenders, attorneys and fiduciaries on the Treasure Coast.",
        f"""<section class="hero"><div class="wrap">
  {section_header("Distressed and transition property.", "Brokerage · For lenders and fiduciaries", "REO, receivership, non-performing loans, workouts and estates. Handled by a broker who can also run the auction and read the order.")}
</div></section>
<section class="section"><div class="wrap split">
  <div class="prose">
    <h2>What we handle</h2>
    <ul>
      <li><strong>REO.</strong> Lender-owned property, valued, marketed and sold, with reporting at each step.</li>
      <li><strong>Receivership.</strong> Property under a court-appointed receiver, sold within the order's terms.</li>
      <li><strong>Non-performing loans and workouts.</strong> Valuation and disposition options for the lender.</li>
      <li><strong>Estates and trusts.</strong> Property sold for personal representatives and trustees, often on a date by auction.</li>
    </ul>
    <h2>Why one broker</h2>
    <p>The right exit for a distressed asset is often not a listing. We can list it, auction it or support a negotiated workout, so the recommendation follows the asset, not our fee.</p>
    <p class="caption">KC Daniel holds a law degree. We work alongside your counsel; we do not replace it.</p>
  </div>
  {form("Discuss an asset", "distressed", "The asset and the deadline", "Property, status (REO, receivership, estate, loan), and any court or lender deadline", "Discuss the asset", "Bank / lender")}
</div></section>""")


def closed():
    return page("/closed-transactions/", "Closed transactions",
        "Commercial real estate transactions closed by KC Daniel and Daniel Real Estate on the Treasure Coast.",
        f"""<section class="hero"><div class="wrap">
  {section_header("Closed transactions", "Brokerage · Results", "Deals we have closed, published with our clients' permission.")}
</div></section>
<section class="section"><div class="wrap">
  <div class="empty">
    <h3>We are adding closed deals as clients approve them.</h3>
    <p>Each entry will show the property type, county, size, the exit used and the days to close. Ask for references in the meantime.</p>
    <p>{btn("Ask for references", "/contact/")}</p>
  </div>
</div></section>""")


def partners():
    return page("/partners/", "For attorneys, CPAs and banks",
        "Refer a client's commercial property to Daniel Real Estate. Listings, auctions and workouts for estates, partnerships, receiverships and lenders.",
        f"""<section class="hero"><div class="wrap">
  {section_header("For attorneys, CPAs and banks.", "Brokerage and auctions · Partners", "When an estate, a partnership or a lender needs a property sold by a date, here is what we need from you and what you can tell the client.")}
</div></section>
<section class="section"><div class="wrap split">
  <div class="prose">
    <h2>How a referral works</h2>
    <ol class="steps">
      <li><span><strong>You send the basics.</strong> Property, client role and any deadline.</span></li>
      <li><span><strong>KC calls you first.</strong> Within one business day, before contacting the client.</span></li>
      <li><span><strong>We recommend an exit in writing.</strong> List, auction or workout, with a timeline.</span></li>
      <li><span><strong>You get updates at each step.</strong> Through closing.</span></li>
    </ol>
    <h2>What to tell the client</h2>
    <p>Daniel Real Estate sells commercial property three ways: a listing, an auction on a set date, or a workout. KC Daniel is a broker and auctioneer with a law degree. He will explain the options and the costs before anything is signed.</p>
    <h2>Lunch-and-learn</h2>
    <p>KC presents a 30-minute session on auctions and distressed property for law firms, CPA firms and bank teams. Ask in the form.</p>
  </div>
  <div id="refer">{form("Refer a client or book a session", "partner", "The property and the deadline", "Property, client role (estate, trust, partnership, lender), and any deadline", "Refer a client", "Attorney", roles=["Attorney", "CPA / fiduciary", "Bank / lender", "Broker", "Other"])}</div>
</div></section>""", show_partner=False)


def about():
    return page("/about/", "About KC Daniel",
        "KC Daniel: commercial real estate broker, second-generation auctioneer and J.D., founder of Daniel Real Estate in Stuart, Florida.",
        f"""<section class="hero"><div class="wrap">
  {section_header("KC Daniel", "About", "Broker, auctioneer, J.D. Founder of Daniel Real Estate in Stuart, Florida.")}
</div></section>
<section class="section"><div class="wrap split">
  <div class="prose">
    <p>Karlin "KC" Daniel has more than 17 years of experience in commercial and residential transactions. He founded Daniel Real Estate and Marketing LLC and Associate Auctions, and is a broker affiliated with Chapman Commercial Real Estate in Stuart.</p>
    <p>He is a second-generation auctioneer and a 2010 Florida State Bid Calling Champion. He serves on the board of the Florida Auctioneers Association.</p>
    <p>KC has served as a Special Magistrate, taught law at Indian River State College, and advised estate planning councils and nonprofit boards. His work centers on asset recovery, distressed property workouts and government relations.</p>
    <h2>Credentials</h2>
    <ul>
      <li>Florida real estate broker, license BK3435557</li>
      <li>Licensed auctioneer</li>
      <li>J.D., Nova Southeastern University</li>
      <li>B.S. in Finance and Real Estate, Florida Atlantic University</li>
    </ul>
    <h2>Service area</h2>
    <p>Martin, St. Lucie and Palm Beach counties first, Indian River second.</p>
  </div>
  {form("Contact KC", "about", "How can KC help?", "", "Send message")}
</div></section>""")


def contact():
    return page("/contact/", "Contact Daniel Real Estate",
        f"Call Daniel Real Estate at {PHONE} or send a message. {ADDRESS}.",
        f"""<section class="hero"><div class="wrap">
  {section_header("Contact", "Daniel Real Estate", "We reply within one business day.")}
</div></section>
<section class="section"><div class="wrap split">
  <div class="prose">
    <h2>Call</h2><p><a href="tel:{PHONE_TEL}">{PHONE}</a></p>
    <h2>Visit</h2><p>{e(ADDRESS)}<br><span class="muted">By appointment.</span></p>
  </div>
  {form("Send a message", "contact", "Message", "", "Send message")}
</div></section>""")


def privacy():
    return page("/privacy/", "Privacy and consent", "How Daniel Real Estate uses the information you send through this site.",
        f"""<section class="hero"><div class="wrap">{section_header("Privacy and consent", "Legal")}</div></section>
<section class="section"><div class="wrap prose">
  <p>When you submit a form, we collect your name, email, phone, role and message. We use them to reply to you and, if you agree, to send property and auction updates by email and SMS.</p>
  <p>We do not sell your information. We never ask for ID numbers, bank statements, proof of funds or wire details through this site.</p>
  <p>You can unsubscribe from any email, reply STOP to any text, or call {PHONE} to have your information removed.</p>
  <p class="caption">Draft pending review by KC Daniel before launch.</p>
</div></section>""", show_partner=False)


def auctions():
    return page("/auctions/", "Real estate auctions, Treasure Coast",
        "Commercial and residential real estate auctions on the Treasure Coast by KC Daniel. Sold on a date, with terms published before the first bid.",
        f"""<section class="hero"><div class="wrap">
  {section_header("Treasure Coast real estate, sold on a date.", "Auctions", "You pick the date. We publish the terms, show the property, run the room and close it.", "lg", brass=True)}
</div></section>
<section class="section"><div class="wrap split">
  <div class="empty">
    <h3>No auctions scheduled.</h3>
    <p>Get an email when the next one is announced, with the date, the preview times and the terms.</p>
  </div>
  {form("Get auction alerts", "auction-alerts", "What kind of property?", "Property type, county, price range", "Get alerts", "Buyer / investor")}
</div></section>""", door="auctions")


def benefit():
    return page("/benefit-auctions/", "Benefit auctioneer for galas and fundraisers",
        "Book KC Daniel, a 2010 Florida State Bid Calling Champion, to run the live auction at your gala or fundraiser.",
        f"""<section class="hero"><div class="wrap">
  {section_header("Book KC for your gala.", "Benefit auctions", "A 2010 Florida State Bid Calling Champion to run your live auction and paddle raise.", "lg", brass=True)}
</div></section>
<section class="section"><div class="wrap split">
  <div class="prose">
    <h2>What KC does</h2>
    <ul>
      <li>Helps you order the lots and set opening bids.</li>
      <li>Calls the live auction and the paddle raise.</li>
      <li>Works with your emcee and event team on timing.</li>
    </ul>
    <p class="muted">Past events and results will be listed here as organizations approve them.</p>
  </div>
  {form("Check KC's availability", "benefit", "Event date and venue", "Organization, event date, venue, expected guests", "Book KC", "Nonprofit", "brass", roles=["Nonprofit", "Event planner", "Other"])}
</div></section>""", door="benefit")


PAGES = {
    "listings/index.html": listings_index, "sell/index.html": sell, "lease/index.html": lease,
    "investors/index.html": investors, "distressed/index.html": distressed,
    "closed-transactions/index.html": closed, "partners/index.html": partners, "about/index.html": about,
    "contact/index.html": contact, "privacy/index.html": privacy, "auctions/index.html": auctions,
    "benefit-auctions/index.html": benefit,
}


def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    (DIST / "assets").mkdir(parents=True)
    shutil.copy(DS, DIST / "assets" / "components.css")
    for f in ("site.css", "site.js"):
        shutil.copy(ROOT / "assets" / f, DIST / "assets" / f)
    # Homepage: the one-page lander (source: concepts/lander.html). /lander/ redirects here (vercel.json).
    src = ROOT.parent / "concepts"
    page = (src / "lander.html").read_text(encoding="utf-8").replace("{{SITE_URL}}", SITE_URL)
    if not NOINDEX:
        page = page.replace('<meta name="robots" content="noindex, nofollow">\n', "")
    (DIST / "index.html").write_text(page, encoding="utf-8")
    for asset in ("kc-daniel.jpg", "kc-daniel-480.webp", "kc-daniel-720.webp", "kc-daniel-960.webp", "og-image.jpg",
                  "favicon.ico", "favicon-32.png", "apple-touch-icon.png"):
        shutil.copy(src / asset, DIST / asset)
    out = dict(PAGES)
    for l in LISTINGS:
        out[f"listings/{l['slug']}/index.html"] = lambda l=l: listing_detail(l)
    for rel, fn in out.items():
        p = DIST / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(fn(), encoding="utf-8")
    # /palm-city-auction/: auction page (source: palm-city-auction/). Noindex until the AB license is confirmed.
    auction = (ROOT.parent / "palm-city-auction" / "index.html").read_text(encoding="utf-8").replace("{{SITE_URL}}", SITE_URL)
    shutil.copytree(ROOT.parent / "palm-city-auction", DIST / "palm-city-auction")
    (DIST / "palm-city-auction" / "index.html").write_text(auction, encoding="utf-8")
    # /branding/: internal review page comparing the brand directions (source: branding/). Always noindex.
    shutil.copytree(ROOT.parent / "branding", DIST / "branding")
    # /brand/: brand style guide for the chosen direction (Version D). Always noindex.
    shutil.copytree(ROOT.parent / "brand", DIST / "brand")
    # Only the homepage is listed; the legacy inner pages are noindex.
    (DIST / "sitemap.txt").write_text(SITE_URL + "/\n")
    (DIST / "robots.txt").write_text("User-agent: *\nDisallow: /\n" if NOINDEX
                                     else "User-agent: *\nAllow: /\n\nSitemap: " + SITE_URL + "/sitemap.txt\n")
    print(f"Built {len(out)} pages into {DIST}")


if __name__ == "__main__":
    main()
