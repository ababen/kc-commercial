#!/usr/bin/env python3
"""Build DanielCommercial.com into site/dist/.

Plain Python, no dependencies. Run:  python3 site/build.py
Brand: Version D "Coastal podium" (/brand/). Rules: plans/codex-buildout-plan.md.

- One template (`page`) carries the header, footer, forms script and metadata for every page.
- Content lives in the page functions below. Only verified facts go in; where content is missing,
  the block is left out or shows an honest empty state. No listings, testimonials, results or dates.
- Styles: assets/site.css. Behaviour: assets/site.js. Static files: static/ (copied to the site root).
"""
import datetime
import html
import json
import pathlib
import re
import shutil

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT.parent
DIST = ROOT / "dist"

# ---------------------------------------------------------------- facts (keep every fact in one place)
# Commercial line. Auction pages use the auction line instead; never both on one page (brand guide, section 10).
COMMERCIAL_PHONE = ("(772) 732-0206", "+17727320206")
AUCTION_PHONE = ("(772) 732-0289", "+17727320289")
PHONE, PHONE_TEL = COMMERCIAL_PHONE  # set per page by main()
STREET = "100 SW Albany Ave, Suite 300"
CITY_LINE = "Stuart, FL 34994"
ADDRESS = f"{STREET}, {CITY_LINE}"
LICENSE_LINE = ("Chapman Commercial Real Estate, Inc., licensed Florida real estate brokerage, CQ1067433. "
                "Daniel Commercial is a team at Chapman Commercial Real Estate. KC Daniel, Broker Associate, BK3435557.")
# Same line with the broker linked to Chapman's site, for the footer, About and Listings.
LICENSE_HTML = ('Broker: <a href="https://chapmancresfl.com/" rel="noopener">Chapman Commercial Real Estate, Inc.</a>, '
                "licensed Florida real estate brokerage, CQ1067433. Daniel Commercial is a team at Chapman Commercial "
                "Real Estate. KC Daniel, Broker Associate, BK3435557.")
BPO = ("A written price range is a broker price opinion of value. It is not an appraisal and was not prepared "
       "by a licensed appraiser.")
UPDATED = "December 5, 2026"

# INDEXING SWITCH. True: every page is noindex, nofollow (meta tag here, X-Robots-Tag header in vercel.json),
# robots.txt blocks AI crawlers and lets search engines crawl only so they can see the noindex and drop pages.
# False: robots.txt allows crawling and points to sitemap.xml, and listed pages become indexable.
# Dec 5: Alex turned indexing off until KC sets tone, language and promises. Also remove the vercel.json header.
NOINDEX = True
# Keep the "Draft · Do not advertise" banner on every page until Alex says to remove it.
DRAFT = False
# Absolute base URL for canonical, Open Graph and the sitemap. Change when DanielCommercial.com is live.
SITE_URL = "https://danielcommercial.com"
# Ad measurement. Empty = off. Setting either turns on the cookie notice; the tag loads only after the
# visitor taps "Allow". Vercel Web Analytics is cookieless and needs no consent.
GA4_ID = "G-88QZDFS059"  # Google Analytics 4 (Alex, Dec 5); ad features off, loads only after "Allow"
META_PIXEL_ID = ""   # e.g. "123456789012345"
GTM_ID = ""          # Google Tag Manager container, e.g. "GTM-XXXXXXX" (Alex chose GA4 direct instead, Dec 5)
TRACKING = bool(GA4_ID or META_PIXEL_ID or GTM_ID)

e = html.escape

NAV = [
    ("/sell/", "Sell"), ("/buy/", "Buy & Invest"), ("/lease/", "Lease"), ("/listings/", "Listings"), ("/auctions/", "Auctions"),
    ("/about/", "About KC"), ("/attorneys-lenders/", "For Attorneys & Lenders"), ("/contact/", "Contact"),
]

ORG_ID = SITE_URL + "/#org"
KC_ID = SITE_URL + "/about/#kc"
CHAPMAN = {"@type": "RealEstateAgent", "@id": "https://chapmancresfl.com/#org",
           "name": "Chapman Commercial Real Estate, Inc.", "url": "https://chapmancresfl.com/"}
ORG = {
    "@context": "https://schema.org", "@type": "RealEstateAgent", "@id": ORG_ID, "name": "Daniel Commercial",
    "url": SITE_URL + "/", "telephone": "+1-772-732-0206", "image": SITE_URL + "/kc-daniel.jpg",
    "logo": SITE_URL + "/brand/logo/daniel-commercial-logo-black.png",
    "address": {"@type": "PostalAddress", "streetAddress": STREET, "addressLocality": "Stuart",
                "addressRegion": "FL", "postalCode": "34994", "addressCountry": "US"},
    # 100 SW Albany Ave, Stuart (OpenStreetMap / Nominatim)
    "geo": {"@type": "GeoCoordinates", "latitude": 27.199864, "longitude": -80.256459},
    "parentOrganization": CHAPMAN,
    "employee": {"@type": "Person", "@id": KC_ID, "name": "KC Daniel", "jobTitle": "Broker Associate"},
    "areaServed": ["Martin County, FL", "St. Lucie County, FL", "Palm Beach County, FL",
                   "Broward County, FL", "Miami-Dade County, FL"],
}


# ---------------------------------------------------------------- building blocks
def tel(label=None, cls="", where="page"):
    label = label or PHONE
    c = f' class="{cls}"' if cls else ""
    return f'<a{c} href="tel:{PHONE_TEL}" data-where="{where}">{e(label)}</a>'


def btn(label, href, kind="", where=None):
    cls = "btn" + (f" btn-{kind}" if kind else "")
    w = f' data-where="{where}"' if where else ""
    return f'<a class="{cls}" href="{href}"{w}>{e(label)}</a>'


def picture(name, alt, sizes="(min-width: 900px) 44vw, 100vw", eager=False):
    load = ' fetchpriority="high"' if eager else ' loading="lazy"'
    return (f'<picture><source type="image/webp" srcset="/img/{name}-720.webp 720w, /img/{name}-1200.webp 1200w" '
            f'sizes="{sizes}"><img src="/img/{name}-1200.webp" alt="{e(alt)}" width="1200" height="900"{load}></picture>')


def portrait(eager=False, sizes="(min-width: 900px) 44vw, 100vw"):
    load = ' fetchpriority="high"' if eager else ' loading="lazy"'
    return ('<picture><source type="image/webp" srcset="/kc-daniel-480.webp 480w, /kc-daniel-720.webp 720w, '
            f'/kc-daniel-960.webp 960w" sizes="{sizes}"><img src="/kc-daniel.jpg" '
            f'alt="KC Daniel, broker associate with Chapman Commercial Real Estate" width="960" height="1200"{load}></picture>')


def hero(band, h1, lead, actions="", photo=None, extra=""):
    """Navy panel left with the band and the headline; photo right with the angled edge."""
    plain = "" if photo else " hero--plain"
    ph = f'<div class="hero-photo{photo[1]}">{photo[0]}</div>' if photo else ""
    acts = f'<div class="actions">{actions}</div>' if actions else ""
    return f"""<section class="hero on-navy{plain}">
  <div class="hero-grid">
    <div class="hero-copy">
      <p class="band">{e(band)}</p>
      <h1>{h1}</h1>
      <p class="lead">{lead}</p>
      {acts}{extra}
    </div>
    {ph}
  </div>
</section>"""


def section(inner, cls="", id_=None):
    i = f' id="{id_}"' if id_ else ""
    c = f"section {cls}".strip()
    return f'<section class="{c}"{i}><div class="wrap">{inner}</div></section>'


def split(title, intro, body, h="h2"):
    it = f'<p class="intro">{intro}</p>' if intro else ""
    return f'<div class="split"><div><{h}>{title}</{h}>{it}</div><div>{body}</div></div>'


def defs(rows):
    return '<ul class="defs">' + "".join(f"<li><b>{k}</b><span>{v}</span></li>" for k, v in rows) + "</ul>"


def steps(rows):
    return '<ol class="steps">' + "".join(f"<li><div><b>{k}</b><p>{v}</p></div></li>" for k, v in rows) + "</ol>"


def promises(rows):
    return '<ul class="promises">' + "".join(f"<li>{r}</li>" for r in rows) + "</ul>"


def faq(items):
    return '<div class="faq">' + "".join(
        f"<details><summary>{e(q)}</summary><div><p>{a}</p></div></details>" for q, a in items) + "</div>"


def callout(title, text, button, id_="callout-h"):
    return f"""<aside class="callout" aria-labelledby="{id_}"><div class="wrap">
  <div><h2 id="{id_}">{title}</h2><p>{text}</p></div>
  <div>{button}</div>
</div></aside>"""


PARTNER = callout("Attorneys, CPAs and lenders",
                  "Send KC the property and what your client needs. He’ll listen, put a price range in writing and walk your "
                  "client through the options.",
                  btn("Refer a client", "/attorneys-lenders/#refer", "line"))

# ---------------------------------------------------------------- forms
ROLES_OWNER = ["The owner", "Executor or trustee", "A partner", "Lender or receiver", "Attorney", "CPA or fiduciary",
               "Buyer or 1031 investor", "Other"]
COUNTIES = ["Martin", "St. Lucie", "Palm Beach", "Broward", "Miami-Dade", "Other or not sure"]
TYPES = ["Industrial or flex", "Office", "Retail", "Land", "Marina or waterfront", "Multifamily", "Mixed use", "Other"]


def _f(fid, name, label, kind="text", required=False, opt=False, wide=False, options=None, ac=None, what=None, ph=None):
    req = " required" if required else ""
    w = f' data-what="{e(what)}"' if what else ""
    o = ' <span class="opt">(optional)</span>' if opt else ""
    a = f' autocomplete="{ac}"' if ac else ""
    p = f' placeholder="{e(ph)}"' if ph else ""
    cls = "field wide" if wide else "field"
    if kind == "select":
        opts = "".join(f"<option>{e(x)}</option>" for x in options)
        ctl = f'<select id="{fid}" name="{name}"{req}{w}>{opts}</select>'
    elif kind == "textarea":
        ctl = f'<textarea id="{fid}" name="{name}"{req}{w}{p}></textarea>'
    else:
        ctl = f'<input id="{fid}" name="{name}" type="{kind}"{a}{req}{w}{p}>'
    return f'<div class="{cls}"><label for="{fid}">{e(label)}{o}</label>{ctl}</div>'


def contact_fields(p, email_required=False):
    return (_f(f"{p}-name", "name", "Your name", required=True, ac="name", what="your name")
            + _f(f"{p}-phone", "phone", "Phone", "tel", ac="tel", opt=email_required)
            + _f(f"{p}-email", "email", "Email", "email", ac="email", required=email_required,
                 opt=not email_required, what="your email address"))


def lead_form(p, form_name, title, fields, button, note=""):
    """Every form posts JSON to /api/lead/ with `form`, `role` and a separate, unchecked SMS box."""
    n = f'<p class="disclaimer">{note}</p>' if note else ""
    return f"""<form class="lead-form" data-form="{e(form_name)}" novalidate>
  <h3>{e(title)}</h3>
  <div class="fields">{fields}</div>
  <div class="hp" aria-hidden="true"><label for="{p}-hp">Leave this empty</label><input id="{p}-hp" type="text" name="company_website" tabindex="-1" autocomplete="off"></div>
  <label class="check" for="{p}-sms"><input type="checkbox" id="{p}-sms" name="sms_consent" value="yes"><span>Optional: text me about this request. I agree to receive texts from Daniel Commercial at the phone number above about my inquiry, scheduling and property updates I asked for. Consent is not required to send this form or to buy, sell or lease. Msg frequency varies. Msg &amp; data rates may apply. Reply STOP to opt out, HELP for help. <a href="/sms-terms/">SMS terms</a> and <a href="/privacy/">Privacy policy</a>.</span></label>
  <button class="btn btn-gold" type="submit">{e(button)}</button>
  {n}
  <p class="form-status" data-status aria-live="polite"></p>
</form>"""


def price_form(p="pr"):
    fields = (_f(f"{p}-addr", "property_address", "Property address", required=True, wide=True,
                 ac="street-address", what="the property address")
              + contact_fields(p)
              + _f(f"{p}-role", "role", "I am", "select", options=ROLES_OWNER))
    return lead_form(p, "Price range request", "Get a written price range", fields, "Send it to KC", BPO)


def contact_block(id_="price", title="Talk to KC", text="Tell KC about the property and what you need. He’ll call you back to talk it through.", form=None):
    return f"""<section class="contact" id="{id_}" aria-labelledby="{id_}-h">
  <div class="contact-side on-navy">
    <h2 id="{id_}-h" class="visually-hidden">{e(title)}</h2>
    <p class="label">{e(title)}</p>
    {tel(cls="num", where="contact")}
    <p>{text}</p>
    <p class="small">{e(STREET)}<br>{e(CITY_LINE)}</p>
  </div>
  <div class="contact-form">{form or price_form()}</div>
</section>"""


# ---------------------------------------------------------------- listings
# Source: Chapman Commercial Real Estate's LoopLink feed on chapmancresfl.com (LoopNet site 7130), read Dec 4, 2026.
# Only the fields that feed shows. Every listing is Chapman's; "agent" is the listing agent it names.
# Held out on purpose: 2201 SE Commerce Ave, Stuart (9.43 AC, $10,000,000) pending Alex's call on the ownership
# disclosure. Photos: drop Chapman's own file at static/listings/<loopnet id>.jpg and the card picks it up.
CHAPMAN_URL = "https://chapmancresfl.com/"
KC = "Karlin Daniel"
LISTINGS = [
    # sale
    dict(deal="sale", id="39049855", slug="3240-SE-Kanner-Hwy-Stuart-FL", street="3240 SE Kanner Hwy", city="Stuart", zip="34994",
         kind="Office", size="1,100 SF office building · 0.21 AC lot", built="1959", price="$675,000", agent=KC),
    dict(deal="sale", id="39049854", slug="1001-S-Kanner-Hwy-Stuart-FL", street="1001 S Kanner Hwy", city="Stuart", zip="",
         kind="Specialty", size="16,000 SF lodge and meeting hall · 2.29 AC lot", built="1955", price="Price upon request", agent=KC),
    dict(deal="sale", id="30850238", slug="1150-Bell-Ave-Fort-Pierce-FL", street="1150 Bell Ave", city="Fort Pierce", zip="",
         kind="Industrial", size="19,380 SF industrial · 2.63 AC lot", built="1956", price="$2,500,000", agent=KC),
    dict(deal="sale", id="43284479", slug="1239-SE-Indian-St-Stuart-FL", street="1239 SE Indian St", city="Stuart", zip="34997",
         kind="Flex", size="1,685 SF flex condo", built="", price="$459,000", agent="John Chapman"),
    dict(deal="sale", id="43027678", slug="2602-2630-SE-Willoughby-Blvd-Stuart-FL", street="2602-2630 SE Willoughby Blvd", city="Stuart", zip="34994",
         kind="Office / medical", size="2,640 SF office condo", built="", price="$680,000", agent="John Chapman"),
    dict(deal="sale", id="30954785", slug="755-W-Midway-Rd-Fort-Pierce-FL", street="755 W Midway Rd", city="Fort Pierce", zip="",
         kind="Land", size="0.82 AC commercial lot", built="", price="$375,000", agent="John Chapman"),
    # lease
    dict(deal="lease", id="42529506", slug="4816-SE-Railway-Ave-Stuart-FL", street="4816 SE Railway Ave", city="Stuart", zip="34997",
         kind="Office", size="900 SF office · 1 space", built="1954", price="$34.00 SF/YR", agent=KC),
    dict(deal="lease", id="29555557", slug="759-SW-Federal-Hwy-Stuart-FL", name="Royal Palm Financial Center", street="759 SW Federal Hwy", city="Stuart", zip="34994",
         kind="Office", size="1,338–7,453 SF office · 4 spaces", built="1989", price="$29.50 SF/YR", agent="John Chapman"),
    dict(deal="lease", id="4207720", slug="1111-SE-Federal-Hwy-Stuart-FL", name="Royal Palm South", street="1111 SE Federal Hwy", city="Stuart", zip="34994",
         kind="Office / medical", size="303–5,281 SF · 3 spaces", built="1982", price="$25.50 SF/YR", agent="John Chapman"),
    dict(deal="lease", id="41777421", slug="610-628-SE-Central-Pky-Stuart-FL", name="Central Parkway Professional Plaza", street="610-628 SE Central Pky", city="Stuart", zip="34994",
         kind="Office", size="1,763 SF office · 1 space", built="2004", price="$22.00 SF/YR", agent="John Chapman"),
    dict(deal="lease", id="30366945", slug="1605-NW-Federal-Hwy-Stuart-FL", name="North Stuart Centre", street="1605 NW Federal Hwy", city="Stuart", zip="34994",
         kind="Office / retail", size="2,584 SF · 1 space", built="2000", price="$20.00 SF/YR", agent="John Chapman"),
    dict(deal="lease", id="34522178", slug="7766-SW-Ellipse-Way-Stuart-FL", street="7766 SW Ellipse Way", city="Stuart", zip="34997",
         kind="Industrial", size="3,063–19,263 SF warehouse near I-95 · 3 spaces", built="1999", price="$16.00–$19.00 SF/YR", agent="Janine Landolina"),
    dict(deal="lease", id="42202805", slug="857-SW-Enterprise-Way-Stuart-FL", street="857 SW Enterprise Way", city="Stuart", zip="34997",
         kind="Industrial", size="6,150 SF in 3,075 SF units with offices · 2 spaces", built="2005", price="$17.00 SF/YR", agent="Janine Landolina"),
    dict(deal="lease", id="41364399", slug="11900-SE-Federal-Hwy-Hobe-Sound-FL", street="11900 SE Federal Hwy", city="Hobe Sound", zip="33455",
         kind="Office", size="8,000 SF office · 1 space", built="1972", price="$25.00 SF/YR", agent="John Chapman"),
    dict(deal="lease", id="17278331", slug="580-584-NW-University-Blvd-Port-Saint-Lucie-FL", name="PSL Business Center", street="580-584 NW University Blvd", city="Port Saint Lucie", zip="34986",
         kind="Office", size="1,475–25,025 SF office · 4 spaces", built="2006", price="$25.00–$30.00 SF/YR", agent="John Chapman"),
    dict(deal="lease", id="37220565", slug="6550-6564-S-US-Highway-1-Port-Saint-Lucie-FL", street="6550-6564 S US Highway 1", city="Port Saint Lucie", zip="34952",
         kind="Office", size="3,250 SF office · 1 space", built="1992", price="$21.00 SF/YR", agent="John Chapman"),
    dict(deal="lease", id="42204524", slug="11950-SW-Tom-Mackie-Blvd-Port-Saint-Lucie-FL", name="Tradition Flex Space", street="11950 SW Tom Mackie Blvd", city="Port Saint Lucie", zip="34953",
         kind="Flex", size="3,600 SF flex · 3 spaces", built="2025", price="$25.00 SF/YR", agent="Janine Landolina"),
    dict(deal="lease", id="42341191", slug="1270-Bell-Ave-Fort-Pierce-FL", street="1270 Bell Ave", city="Fort Pierce", zip="34982",
         kind="Industrial", size="13,000 SF industrial · 1 space", built="1982", price="$16.80 SF/YR", agent="John Chapman"),
    dict(deal="lease", id="40803010", slug="3801-3815-Oleander-Ave-Fort-Pierce-FL", street="3801-3815 Oleander Ave", city="Fort Pierce", zip="34982",
         kind="Flex / industrial", size="3,000 SF · 2 spaces", built="2023", price="$18.40 SF/YR", agent="John Chapman"),
    dict(deal="lease", id="40772926", slug="205-Coastal-Ln-West-Melbourne-FL", name="West Melbourne Business Center", street="205 Coastal Ln", city="West Melbourne", zip="32904",
         kind="Flex / industrial", size="752–17,232 SF · 9 spaces", built="2026", price="$18.00 SF/YR", agent="Janine Landolina"),
    dict(deal="lease", id="41707784", slug="215-Coastal-Ln-West-Melbourne-FL", name="I-95 & US 192 build-to-suit", street="215 Coastal Ln", city="West Melbourne", zip="32904",
         kind="Industrial", size="50,000 SF build-to-suit on 6 AC", built="", price="Price upon request", agent="Janine Landolina"),
]


# Map pin for each listing: US Census geocoder (address match). Entries ending in True are street-level only
# (OpenStreetMap street match), so the map is zoomed out one step and shows the street, not the building.
GEO = {
    "17278331": (27.321815, -80.405473),
    "29555557": (27.192811, -80.256058),
    "30366945": (27.224641, -80.264267),
    "30850238": (27.396569, -80.338975),
    "30954785": (27.374214, -80.331562),
    "34522178": (27.111413, -80.266382),
    "37220565": (27.345863, -80.325703),
    "39049854": (27.189785, -80.253004),
    "39049855": (27.165846, -80.250075),
    "40772926": (28.08224, -80.703534, True),
    "40803010": (27.389132, -80.334016),
    "41364399": (27.059579, -80.136829),
    "41707784": (28.08224, -80.703534, True),
    "41777421": (27.180807, -80.246447),
    "4207720": (27.189699, -80.249759),
    "42202805": (27.110479, -80.264918),
    "42204524": (27.250766, -80.423226, True),
    "42341191": (27.396627, -80.339886),
    "42529506": (27.146149, -80.199027),
    "43027678": (27.17322, -80.246811),
    "43284479": (27.162612, -80.235804),
}
# Same listing on Crexi (Chapman's Crexi profiles, checked Dec 4, 2026). Crexi redirects /lease/properties/<id>.
CREXI = {"41364399": "lease/1223535", "40803010": "lease/1198357", "4207720": "lease/1161100",
         "37220565": "lease/1143993", "17278331": "lease/894578"}
MAP_ZOOM = 16


def map_tiles(lat, lon, z):
    """3x3 OpenStreetMap tiles around the point. Returns the tiles and the point's x/y offset inside them in px,
    so CSS can put the point at the centre of the frame. Free, no key; attribution is printed on the card."""
    import math
    n = 2 ** z
    xt = (lon + 180) / 360 * n
    yt = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    x0, y0 = int(xt) - 1, int(yt) - 1
    imgs = "".join(f'<img src="https://tile.openstreetmap.org/{z}/{x0 + c}/{y0 + r}.png" alt="" width="256" '
                   'height="256" loading="lazy" decoding="async">' for r in range(3) for c in range(3))
    return imgs, round((xt - x0) * 256), round((yt - y0) * 256)


def listing_card(x, where="listings"):
    is_kc = x["agent"] == KC
    url = f'https://www.loopnet.com/Listing/{x["slug"]}/{x["id"]}/'
    photo_file = ROOT / "static" / "listings" / f'{x["id"]}.jpg'
    q = f'{x["street"]}, {x["city"]}, FL {x["zip"]}'.strip()
    gmaps = "https://www.google.com/maps/search/?api=1&query=" + q.replace(" ", "+").replace(",", "%2C")
    if photo_file.exists():
        ph = (f'<img src="/listings/{x["id"]}.jpg" alt="{e(x["street"])}, {e(x["city"])}" width="800" height="600" '
              'loading="lazy">')
    elif x["id"] in GEO:
        lat, lon, *rough = GEO[x["id"]]
        tiles, ox, oy = map_tiles(lat, lon, MAP_ZOOM - 1 if rough else MAP_ZOOM)
        ph = (f'<a class="lc-map" href="{gmaps}" rel="noopener" target="_blank" aria-label="Map of {e(q)}, opens '
              f'Google Maps" style="--ox:{ox}px;--oy:{oy}px"><span class="lc-tiles">{tiles}</span>'
              '<span class="lc-pin"></span></a>'
              '<a class="lc-osm" href="https://www.openstreetmap.org/copyright" rel="noopener">© OpenStreetMap</a>')
    else:
        ph = f'<span class="lc-ph" aria-hidden="true">{e(x["kind"])}</span>'
    name = f'<p class="lc-name">{e(x["name"])}</p>' if x.get("name") else ""
    built = f' · Built {e(x["built"])}' if x["built"] else ""
    agent = ("KC Daniel, Broker Associate" if is_kc else e(x["agent"]))
    tag = '<span class="lc-tag">KC’s listing</span>' if is_kc else ""
    cx = CREXI.get(x["id"])
    crexi = (f'<a href="https://www.crexi.com/{cx.split("/")[0]}/properties/{cx.split("/")[1]}" rel="noopener" '
             f'target="_blank" data-where="{where}">Crexi</a>') if cx else ""
    return f"""<li class="lc{' lc-kc' if is_kc else ''}" data-deal="{x['deal']}" data-kind="{e(x['kind'])}">
  <div class="lc-photo">{ph}{tag}</div>
  <div class="lc-body">
    <p class="lc-kind">{e(x['kind'])} for {x['deal']}</p>
    {name}<h3>{e(x['street'])}</h3>
    <p class="lc-city">{e(x['city'])}, FL {e(x['zip'])}</p>
    <p class="lc-price">{e(x['price'])}</p>
    <p class="lc-size">{e(x['size'])}{built}</p>
    <p class="lc-agent">Listing agent: {agent}<br>Listed by <a href="{CHAPMAN_URL}" rel="noopener">Chapman Commercial Real Estate</a></p>
    <p class="lc-links"><a href="{url}" rel="noopener" target="_blank" data-where="{where}">Full details on LoopNet</a>{crexi}</p>
  </div>
</li>"""


def listing_grid(rows, where="listings"):
    return '<ul class="lcards">' + "".join(listing_card(x, where) for x in rows) + "</ul>"


FIND_SPACE = [
        ("/office-space-for-lease-stuart-fl/", "Office space for lease in Stuart"),
        ("/warehouse-flex-space-for-lease-stuart-fl/", "Warehouse and flex space for lease"),
        ("/commercial-property-for-sale-stuart-fl/", "Commercial property for sale in Stuart"),
    ]


def find_space_block(title, intro):
    links = "".join(f'<li><a href="{h}">{e(l)}</a></li>' for h, l in FIND_SPACE)
    return f'<h2>{e(title)}</h2><p class="intro">{e(intro)}</p><ul class="related">{links}</ul>'


def crumb_name(title):
    """Breadcrumb label: the title up to its first separator."""
    return re.split(r" \| |, (?=Stuart|Treasure)", title)[0]


# ---------------------------------------------------------------- template
def page(path, title, description, body, partner=True, index=True, jsonld=None):
    cur = ' aria-current="page"'
    nav = "".join(f'<li><a href="{h}"{cur if h == path else ""}>{e(l)}</a></li>' for h, l in NAV)
    robots = '<meta name="robots" content="noindex, nofollow">\n' if (NOINDEX or not index) else ""
    draft = ('<div class="draft" role="note"><strong>Draft · Do not advertise.</strong> '
             'This site is a work in progress and is not approved for distribution.</div>\n') if DRAFT else ""
    org = dict(ORG, telephone="+1-" + PHONE.replace("(", "").replace(") ", "-"))
    ld = [org] + (jsonld or [])
    if path == "/":
        ld.append({"@context": "https://schema.org", "@type": "WebSite", "@id": SITE_URL + "/#site",
                   "url": SITE_URL + "/", "name": "Daniel Commercial", "publisher": {"@id": ORG_ID}})
    elif index and not NOINDEX:
        ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE_URL + "/"},
            {"@type": "ListItem", "position": 2, "name": crumb_name(title), "item": SITE_URL + path}]})
    ld_tags = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in ld)
    url = SITE_URL + path
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
{robots}<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#1B2540">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Daniel Commercial | Chapman Commercial Real Estate">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE_URL}/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="/fonts/montserrat-latin-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/barlow-condensed-800.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
{ld_tags}<script defer src="/_vercel/insights/script.js"></script>
</head>
<body data-phone="{PHONE}" data-tel="{PHONE_TEL}" data-ga="{GA4_ID}" data-pixel="{META_PIXEL_ID}" data-gtm="{GTM_ID}">
<a class="skip" href="#main">Skip to content</a>
{draft}<header class="site-header">
  <div class="wrap">
    <a class="logo" href="/"><img src="/brand/logo/daniel-commercial-logo-primary.svg" alt="Daniel Commercial, Chapman Commercial Real Estate" width="794" height="153"></a>
    <nav class="nav" aria-label="Main"><ul>{nav}</ul></nav>
    {tel(cls="head-phone", where="header")}
    {btn("Get a price range", "/sell/#price", "", "header").replace('class="btn"', 'class="btn head-cta"')}
    <button class="menu-btn" type="button" data-menu aria-expanded="false" aria-controls="sheet">Menu</button>
  </div>
  <div class="sheet" id="sheet" hidden><ul>{nav}<li><a href="/sell/#price">Get a price range</a></li><li>{tel("Call " + PHONE, where="menu")}</li></ul></div>
</header>
<main id="main">
{body}
</main>
{PARTNER if partner else ""}
<footer class="footer">
  <div class="wrap">
    <div class="top">
      <div>
        <img class="flogo" src="/brand/logo/daniel-commercial-logo-reversed.svg" alt="Daniel Commercial, Chapman Commercial Real Estate" width="794" height="153">
        <p>{tel(cls="fphone", where="footer")}</p>
        <p>{e(STREET)}<br>{e(CITY_LINE)}</p>
      </div>
      <nav aria-label="Footer"><h2>The work</h2><ul>
        <li><a href="/sell/">Sell</a></li><li><a href="/buy/">Buy &amp; Invest</a></li><li><a href="/lease/">Lease</a></li><li><a href="/listings/">Listings</a></li>
        <li><a href="/office-space-for-lease-stuart-fl/">Office for lease</a></li><li><a href="/warehouse-flex-space-for-lease-stuart-fl/">Warehouse and flex for lease</a></li>
        <li><a href="/commercial-property-for-sale-stuart-fl/">Commercial for sale</a></li>
        <li><a href="/auctions/">Auctions</a></li><li><a href="/distressed/">Lenders and receivers</a></li>
        <li><a href="/benefit-auctions/">Benefit auctions</a></li></ul></nav>
      <nav aria-label="About"><h2>Daniel Commercial</h2><ul>
        <li><a href="/about/">About KC</a></li><li><a href="/attorneys-lenders/">For Attorneys &amp; Lenders</a></li>
        <li><a href="/contact/">Contact</a></li></ul></nav>
      <nav aria-label="Legal"><h2>Legal</h2><ul>
        <li><a href="/privacy/">Privacy policy</a></li><li><a href="/terms/">Terms of use</a></li><li><a href="/sms-terms/">SMS terms</a></li>
        <li><a href="/accessibility/">Accessibility</a></li>{COOKIE_LINK if TRACKING else ""}</ul></nav>
    </div>
    <div class="legal">
      <p>{LICENSE_HTML}</p>
      <p>Price ranges are broker opinions of value, not appraisals. KC Daniel holds a law degree; nothing on this site is legal or tax advice, and contacting KC does not create an attorney-client relationship.</p>
    </div>
  </div>
</footer>
{cookie_notice()}<div class="mbar" role="region" aria-label="Quick contact">{btn("Call KC", "tel:" + PHONE_TEL, "", "mobile-bar")}{btn("Get a price range", "/sell/#price", "line")}</div>
<script src="/assets/site.js" defer></script>
</body>
</html>
"""


# ---------------------------------------------------------------- pages
RECORD = [
    ("2010", "Florida State Bid Calling Champion"),
    ("Auctioneer", "Second generation"),
    ("Board member", "Florida Auctioneers Association"),
    ("Special Magistrate", "Former; presided over hearings"),
    ("J.D.", "Nova Southeastern University"),
    ("Taught law", "Indian River State College"),
    ("Broker associate", "Chapman Commercial Real Estate · BK3435557"),
]

# KC's commitments (Dec 11 tone review): only things KC controls. No promised dates, prices or outcomes.
FOUR_LINES = [
    "We explain your options side by side, in plain language, before you choose one.",
    "We tell you in writing how we’re paid on each option, and we disclose any conflict of interest up front.",
    "We plan around your deadlines and set target dates with you, and we tell you early if a date is at risk.",
    "You see every offer, term and fee in writing, and we keep you informed from the first call to closing.",
]

# How working with KC goes (KC, Dec 11: understand, lay out the options, help the client decide).
WORKING_WITH_KC = [
    ("Listen first", "KC learns the property and the people behind it: what you need, who has a say, and what "
     "matters most to you."),
    ("Lay out the options", "Each realistic path side by side: what it involves, roughly how long it takes, what it "
     "costs you and how KC is paid on it."),
    ("Help you decide", "KC gives you his honest view and answers every question. The decision is yours."),
    ("Stay with you", "Once there’s a plan, KC keeps you updated and stays with you through the deal."),
]

# Client stories. Empty on purpose: add only real stories, in the client's words, with written permission.
# Nothing renders until this list has an entry. Example:
#   dict(quote="...", name="First name, Stuart", kind="Estate sale, industrial building")
STORIES = []

# KC's own story, in his words (his family's auction business, why he does this work). Empty until KC writes it;
# the About page shows nothing for it until then.
KC_STORY = ""

TOWNS = ["Stuart", "Palm City", "Port Salerno", "Jensen Beach", "Hutchinson Island"]


def stories_block():
    """Client stories section, or nothing until STORIES has a real, approved entry."""
    if not STORIES:
        return ""
    items = "".join(f'<li><blockquote><p>{e(x["quote"])}</p></blockquote><p class="small muted">{e(x["name"])}'
                    f' · {e(x["kind"])}</p></li>' for x in STORIES)
    return section(f'<h2>Client stories</h2><ul class="promises">{items}</ul>', "pale")


def towns_block():
    t = "".join(f"<li>{e(x)}</li>" for x in TOWNS)
    return (f'<h2>Where KC works</h2><ul class="towns">{t}</ul>'
            '<p class="counties">Martin and St. Lucie counties first. Palm Beach, Broward and Miami-Dade when the '
            'property calls for it. KC has built relationships with owners, lenders, attorneys, '
            'builders and other brokers up and down the Treasure Coast. The office is on SW Albany Ave in downtown '
            'Stuart.</p>')


def home():
    body = hero(
        "Commercial real estate · Stuart, FL",
        "Every property has a story.",
        "I’m KC Daniel, a Treasure Coast commercial broker and second-generation auctioneer. I’ll help you "
        "understand your options, make a clear plan, and stay with you through the deal.",
        btn("Call KC", "tel:" + PHONE_TEL, "light", "hero") + btn("Get a written price range", "#price", "line"),
        photo=(portrait(eager=True), " portrait"),
        extra='<p class="side">Broker · Second-generation auctioneer · J.D.</p>',
    )
    work = (
        '<h2>The people KC works with</h2>'
        '<p class="lead muted" style="margin-top:18px">Owners, buyers, tenants, investors, families and lenders. '
        'Behind every building is someone with a plan, a worry or a decision to make.</p>'
        '<div class="quad">'
        '<div><h3>Buying or leasing space</h3><p>A business that needs a home, an investor looking for the next '
        '<a href="/buy/">property to buy</a>, a tenant who wants the <a href="/lease/">lease</a> negotiated before '
        'signing.</p></div>'
        '<div><h3>Selling or leasing out a property</h3><p>An owner ready to <a href="/sell/">sell</a>, or a '
        'landlord with space to fill. Priced against the market and marketed to the people likely to want it.</p></div>'
        '<div><h3>Land and development</h3><p>Acreage and development sites in Martin and St. Lucie counties, '
        'for the owners who hold them and the builders and investors who use them.</p></div>'
        '<div><h3>Estates, lenders and deadlines</h3><p>A building in an estate, a partnership that’s ending, a '
        'loan that has to be resolved. KC plans around the dates that matter and keeps everyone informed.</p></div>'
        '<div><h3>Waterfront and marine</h3><p>Marinas, boatyards and waterfront commercial sites, from Stuart '
        'to Hutchinson Island.</p></div>'
        '<div><h3>Auctions</h3><p>When an <a href="/auctions/">auction</a> fits: a target sale date set with you, '
        'and terms published before the first bid.</p></div>'
        '</div>')
    calls = split(
        "Call KC about", "Any commercial property that has to be priced, sold, leased or bought.",
        defs([
            ('<a href="/sell/#price">What it’s worth</a>', "A price range in writing. A broker’s opinion of value, not an appraisal."),
            ('<a href="/sell/">Selling it</a>', "On the open market, or privately and under NDA where that fits."),
            ('<a href="/auctions/">Auctioning it</a>', "A target auction date set with you, and terms published before the first bid."),
            ('<a href="/distressed/">Lenders and estates</a>', "REO, receivership, loan workouts, probate and trusts."),
            ('<a href="/lease/">Leasing it</a>', "Landlord and tenant representation."),
            ('<a href="/buy/">Buying</a>', "Including replacement property for a 1031 exchange."),
        ]))
    record = split("Earned at the auction podium and in the hearing room",
                   "A legal background means the terms get the same scrutiny as the price.",
                   defs([(e(k), e(v)) for k, v in RECORD]))
    working = split("What working with KC is like", "Understand the situation, lay out the options, help you "
                    "decide.", steps(WORKING_WITH_KC))
    how = split("What KC commits to", "", promises(FOUR_LINES))
    body += (section(work) + section(working, "pale") + section(calls) + section(record, "on-navy") + section(how)
             + stories_block() + section(towns_block(), "pale"))
    body += section(find_space_block("Find space in Stuart", "Current Chapman listings by property type."))
    kc = [x for x in LISTINGS if x["agent"] == KC]
    body += section(f'<div class="split"><div><h2>KC’s current listings</h2><p class="intro">Listed by KC through '
                    f'Chapman Commercial Real Estate. {len(LISTINGS)} Chapman listings in all are on the listings page.'
                    f'</p></div><div class="lc-more">{btn("See all listings", "/listings/")}</div></div>' + listing_grid(kc, "home"), "pale")
    body += contact_block()
    return page("/", "KC Daniel | Commercial Real Estate Broker in Stuart, FL",
                "KC Daniel, Treasure Coast commercial broker and second-generation auctioneer, helps owners, buyers, "
                "tenants and investors understand their options and make a clear plan. Daniel Commercial at Chapman "
                "Commercial Real Estate, Stuart, FL.", body, partner=True)


def sell():
    body = hero(
        "Sell · Owners, families and partners",
        "Selling commercial property on the Treasure Coast",
        "Maybe it’s time to retire, the business has moved, or a building came to you through an estate. Every sale "
        "starts with a conversation. KC listens first, puts a price range in writing and lays out your options "
        "before you sign anything with him.",
        btn("Get a written price range", "#price", "light") + btn("Call KC", "tel:" + PHONE_TEL, "line", "hero"),
        photo=(picture("inlet-aerial", "Aerial view of a coastal inlet with boats and waterfront property", eager=True), ""),
    )
    exits = (
        '<h2>Your options, side by side</h2>'
        '<p class="lead muted" style="margin-top:18px">Whether it’s a sale you’ve planned for years or one a '
        'deadline has forced, KC lays these out with what each involves, roughly how long it takes and how he’s '
        'paid on it.</p>'
        '<div class="quad">'
        '<div><h3>List it</h3><p>On the open market, or as a private sale handled discreetly and under NDA where '
        'appropriate.</p></div>'
        '<div><h3>Auction it</h3><p>A target auction date set with you. The terms are published before the first '
        'bid, so the owners and the buyers read the same rules.</p></div>'
        '<div><h3>Work it out</h3><p>When there’s a loan behind the property, a workout with the lender can come '
        'before any sale.</p></div>'
        '<div><h3>Lease it</h3><p>If you can hold the building, a tenant can carry it while you decide.</p></div>'
        '</div>')
    one = split("You decide, with the facts in writing",
                "KC gives you his honest view of each option. Then the decision is yours.",
                promises(FOUR_LINES))
    qa = [
        ("Whose side are you on?", "Florida law lets a broker work with you as a transaction broker or as your "
         "single agent, and the duties differ. KC explains which relationship you’d have, in writing, before you "
         "sign anything."),
        ("Is a price range an appraisal?", BPO + " If the estate needs a formal appraisal, the estate’s lawyer or CPA can "
         "order one from a licensed appraiser."),
        ("Can the sale stay private?", "Yes. Off-market and private sales are handled discreetly, under NDA where "
         "appropriate."),
        ("When does an auction make sense?", "Often when there’s a deadline to plan around, or when heirs or "
         "partners need a price everyone can see. KC walks you through how an auction compares with a listing for "
         "your property, and how he’s paid on each."),
        ("Does my attorney stay involved?", "Yes. Your lawyer keeps the legal side. KC acts as the broker, and nothing he "
         "provides is legal or tax advice."),
    ]
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}
    body += section(exits) + section(one, "pale") + contact_block(
        title="Start with a price range", text="Send the address. KC’s office calls you back to talk it through.")
    body += section(split("Questions owners ask", "", faq(qa)))
    return page("/sell/", "Selling Commercial Property in Stuart, FL | Daniel Commercial",
                "Selling a commercial building on the Treasure Coast, including estates, trusts and partnership splits. "
                "KC Daniel puts a price range in writing and lays out your options: list, auction, work it out or lease.",
                body, jsonld=[faq_ld])


def buy():
    form = lead_form("bc", "Buyer criteria", "Tell KC what you’re looking for",
                     contact_fields("bc", email_required=True)
                     + _f("bc-type", "property_type", "Property type", "select", options=TYPES)
                     + _f("bc-county", "county", "County", "select", options=COUNTIES)
                     + _f("bc-price", "price_range", "Price range", ph="e.g. $1M to $3M")
                     + _f("bc-time", "timeline", "Timeline", "select",
                          options=["Ready now", "Within 3 months", "3 to 12 months", "Just looking"])
                     + _f("bc-1031", "exchange_1031", "Is this a 1031 exchange?", "select", options=["No", "Yes", "Not sure"])
                     + '<input type="hidden" name="role" value="Buyer or 1031 investor">',
                     "Send my criteria")
    body = hero(
        "Buy & invest · 1031 buyers",
        "Buying commercial property on the Treasure Coast",
        "Representing you means negotiating for you, not just opening doors. Tell KC the county, the size, the price "
        "range and whether it’s a 1031, and he’ll tell you what fits.",
        btn("Send your criteria", "#criteria", "light") + btn("Call KC", "tel:" + PHONE_TEL, "line", "hero"),
        photo=(picture("marina-aerial", "Aerial view of a marina with boat slips and waterfront buildings", eager=True), ""),
    )
    what = split("What buyer representation covers", "", defs([
        ("The search", "Listed property, plus private sales that never reach the market, handled under NDA where appropriate."),
        ("The numbers", "Rents, expenses and comparable sales gathered before you make an offer."),
        ("The offer", "Price, deposit, due-diligence period and closing date negotiated for you."),
        ("Auctions", "If a property is headed to auction, KC walks you through the published terms before you bid."),
    ]))
    x1031 = split("Buying for a 1031 exchange", "",
                  '<p class="measure">Two dates run a 1031 exchange. You have 45 days from the sale of the property '
                  'you’re giving up to identify replacement property in writing, and 180 days to close on it. KC '
                  'builds the search around those dates and tells you early when a property won’t make them.</p>'
                  '<p class="measure muted small">This isn’t tax advice. A qualified intermediary and your CPA run '
                  'the exchange.</p>')
    types = split("What KC sells and buys", "", defs([
        ("Industrial and flex", "Warehouses, shops and flex space with roll-up doors."),
        ("Marinas and waterfront", "Working waterfront, boatyards and marine retail."),
        ("Land", "Acreage and development sites."),
        ("Retail and office", "Storefronts, strip centers and small office buildings."),
    ]))
    body += section(what) + section(x1031, "pale") + section(types)
    body += section(find_space_block("Property for sale and lease now", "Current Chapman listings in Stuart and the Treasure Coast."))
    body += section(f'<div class="split"><div><h2>Send your criteria</h2><p class="intro">KC reads every one '
                    f'and calls you about what fits. Or call {tel(where="criteria")}.</p></div><div>{form}</div></div>',
                    "pale", "criteria")
    return page("/buy/", "Buy Commercial Property & 1031 Replacement | Treasure Coast",
                "Buyer representation for commercial property in Martin and St. Lucie counties: industrial, flex, "
                "waterfront, land, retail and office, including 1031 replacement property. KC Daniel, Stuart, FL.", body)


def lease():
    form = lead_form("ls", "Lease inquiry", "Ask about leasing",
                     contact_fields("ls")
                     + _f("ls-role", "role", "I am", "select", options=["A landlord", "A tenant looking for space", "Other"])
                     + _f("ls-type", "property_type", "Property type", "select", options=TYPES)
                     + _f("ls-size", "size", "Size or address", opt=True, wide=True, ph="e.g. 3,000 SF flex, or the property address"),
                     "Send it to KC")
    body = hero(
        "Lease · Landlords and tenants",
        "Commercial space for lease in Stuart",
        "Landlords get the space priced, marketed and leased. Tenants get space found and terms negotiated before "
        "they sign. Industrial, flex, office and retail across Martin and St. Lucie counties.",
        btn("Ask about leasing", "#lease-form", "light") + btn("Call KC", "tel:" + PHONE_TEL, "line", "hero"),
        photo=(picture("office-glass", "Glass-fronted commercial office building", eager=True), ""),
    )
    sides = split("Two sides of a lease", "", defs([
        ("For landlords", "Asking rent set against the market, the space marketed, tenants screened and the lease "
         "negotiated on your terms."),
        ("For tenants", "Space found to fit the use, the size and the budget, and the rent, term and build-out "
         "negotiated before you sign."),
        ("Lease or sell", "Holding a building you may sell later? KC can price both paths so you can compare them."),
    ]))
    body += section(sides)
    body += section('<h2>Space for lease now</h2><ul class="related"><li><a href="/office-space-for-lease-stuart-fl/">Office space for lease in Stuart</a></li>'
                    '<li><a href="/warehouse-flex-space-for-lease-stuart-fl/">Warehouse and flex space for lease</a></li></ul>', "pale")
    body += section(f'<div class="split"><div><h2>Ask about leasing</h2><p class="intro">Tell KC the space or what '
                    f'you need. Or call {tel(where="lease")}.</p></div><div>{form}</div></div>', "pale", "lease-form")
    return page("/lease/", "Tenant & Landlord Representation, Stuart FL | Daniel Commercial",
                "Landlord and tenant representation for industrial, flex, office and retail space in Stuart, Martin "
                "County and St. Lucie County. KC Daniel, Daniel Commercial at Chapman Commercial Real Estate.", body)


def auctions():
    form = lead_form("au", "Auction alerts", "Get notified of the next auction",
                     contact_fields("au", email_required=True)
                     + _f("au-role", "role", "I am", "select", options=["A buyer", "An owner thinking about auction", "A broker", "Other"]),
                     "Notify me")
    body = hero(
        "Auctions · Real estate",
        "Commercial property auction in Stuart, FL",
        "A target sale date set with you, and terms published before the first bid, so every buyer reads the same "
        "rules. Run by a second-generation auctioneer.",
        btn("Talk to KC about an auction", "tel:" + PHONE_TEL, "light", "hero") + btn("Get a price range first", "/sell/#price", "line"),
    )
    fits = split("When an auction can fit", "KC walks you through how an auction compares with a listing for your "
                 "property.", defs([
        ("An estate", "The heirs want it sold, and they want a price everyone can see."),
        ("A partnership split", "A set date and published terms take the argument out of the price."),
        ("A lender deadline", "There’s a date on the calendar to plan around."),
        ("A business closing", "The real estate is sold, and the equipment and contents go to auction with it."),
    ]))
    how = split("How it works", "From the first call to closing.", steps([
        ("Price range and options", "KC prices the property and explains in writing how an auction and a listing "
         "compare for you, including how he’s paid on each."),
        ("Date and terms", "You and KC set a target auction date around your deadlines. The terms of sale are agreed "
         "with you and published before marketing starts."),
        ("Marketing and previews", "Buyers see the property, the terms and the documents ahead of the sale."),
        ("Sale day and after", "KC calls the sale. A winning bidder signs on the published terms, and KC keeps you "
         "informed through closing."),
    ]))
    who = split("Who calls the sale", "",
                '<p class="measure">KC Daniel is a second-generation auctioneer and the 2010 Florida State Bid Calling '
                'Champion. He sits on the board of the Florida Auctioneers Association.</p>'
                + btn("About KC", "/about/", "line"))
    upcoming = (f'<div class="split"><div><h2>Upcoming auctions</h2></div><div><div class="empty">'
                f'<h3 style="margin-bottom:10px">No auction is scheduled right now</h3>'
                f'<p>Leave your email and KC’s office will tell you when the next one is set.</p>{form}</div></div></div>')
    body += section(fits) + section(how, "on-navy") + section(who) + section(upcoming, "pale", "upcoming")
    return page("/auctions/", "Commercial Property Auctions in Stuart, FL | Daniel Commercial",
                "Sell commercial property at auction with a target date set with you and terms published before the "
                "first bid. "
                "KC Daniel, 2010 Florida State Bid Calling Champion, Stuart, FL.", body)


def about():
    bio = ('<p class="measure">KC Daniel is a broker associate with Chapman Commercial Real Estate in Stuart and '
           'leads Daniel Commercial, a team at Chapman. He has spent 17+ years in commercial and residential '
           'transactions.</p>'
           '<p class="measure">He is a second-generation auctioneer, won the Florida State Bid Calling Championship '
           'in 2010 and sits on the board of the Florida Auctioneers Association.</p>'
           '<p class="measure">KC earned his J.D. at Nova Southeastern University, served as a Special Magistrate and '
           'taught law at Indian River State College. A legal background means the terms get the same scrutiny as '
           'the price. KC acts as a broker, not a lawyer, and nothing he provides is legal advice.</p>')
    body = hero(
        "About KC Daniel",
        "Broker, auctioneer, J.D.",
        "KC Daniel leads Daniel Commercial, a team at Chapman Commercial Real Estate in Stuart. He works with "
        "owners, buyers, tenants, investors, families and lenders, and starts every deal by listening.",
        btn("Call KC", "tel:" + PHONE_TEL, "light", "hero") + btn("Get a written price range", "/sell/#price", "line"),
        photo=(portrait(eager=True), " portrait"),
    )
    if KC_STORY:
        body += section(split("In KC’s words", "", f'<p class="measure">{e(KC_STORY)}</p>'), "pale")
    body += section(split("KC’s background", "", bio))
    body += section(split("What working with KC is like", "Understand the situation, lay out the options, help you "
                          "decide.", steps(WORKING_WITH_KC)), "pale")
    body += stories_block()
    body += section(split("The record", "", defs([(e(k), e(v)) for k, v in RECORD])), "on-navy")
    body += section(towns_block(), "pale")
    body += section(split("Licenses", "", f'<p class="measure">{LICENSE_HTML}</p>'
                          f'<p class="measure muted">Office: {e(ADDRESS)}.</p>'))
    person = {"@context": "https://schema.org", "@type": "Person", "name": "KC Daniel", "jobTitle": "Broker Associate",
              "@id": KC_ID, "url": SITE_URL + "/about/", "image": SITE_URL + "/kc-daniel.jpg",
              "worksFor": [{"@id": ORG_ID}, CHAPMAN],
              "knowsAbout": ["Commercial real estate brokerage", "Real estate auctions", "Benefit auctions",
                             "1031 exchanges", "Receivership and REO property"],
              "memberOf": {"@type": "Organization", "name": "Florida Auctioneers Association"},
              "alumniOf": "Nova Southeastern University", "telephone": "+1-772-732-0206",
              "award": "Florida State Bid Calling Champion, 2010"}
    return page("/about/", "About KC Daniel, Commercial Broker & Auctioneer | Stuart FL",
                "KC Daniel: broker associate with Chapman Commercial Real Estate, second-generation auctioneer, 2010 "
                "Florida State Bid Calling Champion, J.D. Nova Southeastern, former Special Magistrate.", body, jsonld=[person])


def referral_form(p="rf", role_default=None):
    roles = ["Attorney", "CPA", "Trust officer or fiduciary", "Lender or special servicer", "Receiver", "Other"]
    if role_default:
        roles = [role_default] + [r for r in roles if r != role_default]
    fields = (_f(f"{p}-name", "name", "Your name", required=True, ac="name", what="your name")
              + _f(f"{p}-firm", "firm", "Firm", ac="organization")
              + _f(f"{p}-role", "role", "Your role", "select", options=roles)
              + _f(f"{p}-phone", "phone", "Phone", "tel", ac="tel")
              + _f(f"{p}-email", "email", "Email", "email", ac="email", required=True, what="your email address")
              + _f(f"{p}-addr", "property_address", "Property address", opt=True, wide=True)
              + _f(f"{p}-deadline", "deadline", "Deadline", opt=True, wide=True, ph="e.g. close the estate by June 30"))
    return lead_form(p, "Referral partner", "Send KC the property and the deadline", fields, "Send it to KC")


def attorneys():
    body = hero(
        "For attorneys, CPAs and lenders",
        "When a client’s property comes with a deadline",
        "Send KC the property and the deadline. He’ll listen to your client, put a price range in writing and lay "
        "out the options side by side: list it, auction it, work it out or lease it. Your client decides.",
        btn("Refer a client", "#refer", "light") + btn("Call KC", "tel:" + PHONE_TEL, "line", "hero"),
    )
    who = split("Who sends KC work", "", defs([
        ("Estate and trust attorneys", "A building in the estate, heirs who want a number, a closing date to hit."),
        ("CPAs and fiduciaries", "A client selling, splitting with a partner or buying for a 1031."),
        ("Lenders and receivers", '<a href="/distressed/">REO, receivership and non-performing loans</a>.'),
    ]))
    process = split("How a referral works", "", steps([
        ("Send the property and the deadline", f"Use the form below or call {tel(where='referral')}."),
        ("KC calls your client", "He confirms the facts, sees the property and asks what the deadline really is."),
        ("Your client sees the options in writing", "A price range, each option with its likely timing, and how KC "
         "is paid on each. KC gives his view; your client decides."),
        ("KC stays with it", "The plan is built around the deadline, and you’re kept informed with your client’s "
         "consent through closing."),
    ]))
    lunch = split("Lunch-and-learns", "",
                  '<p class="measure">KC can speak to your firm or bank team about selling commercial property in '
                  'estates, trusts and workouts. Call to set a date.</p>'
                  + btn("Call to book a lunch-and-learn", "tel:" + PHONE_TEL, "", "lunch-and-learn"))
    body += section(who) + section(process, "on-navy") + section(
        f'<div class="split"><div><h2>Refer a client</h2><p class="intro">The property and the '
        f'deadline are enough to start.</p></div><div>{referral_form()}</div></div>', "pale", "refer") + section(lunch)
    return page("/attorneys-lenders/", "Attorney & Lender Referrals | Daniel Commercial, Stuart FL",
                "Estate and trust attorneys, CPAs, fiduciaries and lenders: send KC Daniel the property and the deadline. "
                "Your client gets a written price range and the options laid out side by side.", body, partner=False)


def distressed():
    body = hero(
        "Lenders and receivers",
        "Lender-owned and receivership property",
        "You have a loan that isn’t performing and a date you need it resolved by. A sale, a workout and an auction "
        "each take a different amount of time. KC lays them side by side in writing and plans around your date.",
        btn("Send the asset", "#refer", "light") + btn("Call KC", "tel:" + PHONE_TEL, "line", "hero"),
        photo=(picture("loading-docks", "Loading docks on an industrial building", eager=True), ""),
    )
    what = split("What KC handles", "", defs([
        ("REO", "Bank-owned commercial property, priced, marketed and sold."),
        ("Receivership", "Property under a court-appointed receiver, sold on the receiver’s timeline."),
        ("Non-performing loans", "The collateral priced so you can weigh a workout against a sale."),
        ("Price opinions", BPO),
    ]))
    body += section(what) + section(
        f'<div class="split"><div><h2>Send the asset</h2><p class="intro">The address and the date you need it '
        f'resolved by are enough to start.</p></div><div>{referral_form("ln", "Lender or special servicer")}</div></div>',
        "pale", "refer")
    return page("/distressed/", "REO & Receivership Commercial Property | Treasure Coast FL",
                "For lenders, special servicers and receivers: REO, receivership sales and non-performing loan "
                "collateral on the Treasure Coast. Options laid out in writing by KC Daniel.", body)


def listings():
    sale = [x for x in LISTINGS if x["deal"] == "sale"]
    lease = [x for x in LISTINGS if x["deal"] == "lease"]
    kinds = sorted({x["kind"].split(" / ")[0] for x in LISTINGS})
    chips = "".join(f'<button type="button" data-kind="{e(k)}">{e(k)}</button>' for k in kinds)
    body = hero("Listings", "Commercial property for sale and lease",
                f"{len(sale)} properties for sale and {len(lease)} for lease from Chapman Commercial Real Estate, "
                "KC’s brokerage, from Hobe Sound to Fort Pierce. KC’s own listings are marked.",
                btn("For sale", "#sale", "light") + btn("For lease", "#lease", "line"))
    filt = (f'<div class="lfilter" data-lfilter role="group" aria-label="Filter by property type">'
            f'<button type="button" data-kind="" aria-pressed="true">All types</button>{chips}</div>')
    note = (f'<p class="lnote">Listings are Chapman Commercial Real Estate’s, shown with each listing agent. Prices, sizes '
            f'and availability come from the listing and can change; confirm before relying on them. Last checked '
            f'{UPDATED}. To ask about any of them, call {tel(where="listings")}.</p>'
            '<ul class="related"><li><a href="/office-space-for-lease-stuart-fl/">Office space for lease in Stuart</a></li>'
            '<li><a href="/warehouse-flex-space-for-lease-stuart-fl/">Warehouse and flex space for lease</a></li>'
            '<li><a href="/commercial-property-for-sale-stuart-fl/">Commercial property for sale</a></li></ul>')
    body += section(filt + f'<h2 id="sale-h">For sale</h2>' + listing_grid(sale), id_="sale")
    body += section(f'<h2>For lease</h2>' + listing_grid(lease) + note, "pale", "lease")
    body += callout("Don’t see the right one?", "Send KC what you need. He’ll call when something fits, "
                    "including property that isn’t on the market yet.", btn("Send your criteria", "/buy/#criteria", "light"), "callout-more")
    return page("/listings/", "Chapman Commercial Listings, Stuart & Treasure Coast",
                "Office, industrial, flex and land for sale and lease in Stuart, Port St. Lucie, Fort Pierce and Hobe "
                "Sound, listed by Chapman Commercial Real Estate.", body)


def closed():
    body = hero("Closed transactions", "Closed transactions",
                "Closed deals are listed here once each client approves it.")
    body += section(f'<div class="empty"><h2>None are published yet</h2><p>To talk about a sale KC handled, call '
                    f'{tel(where="closed")}.</p></div>')
    return page("/closed-transactions/", "Closed Transactions | Daniel Commercial",
                "Closed commercial real estate transactions by Daniel Commercial.", body, index=False)


def benefit():
    form = lead_form("bn", "Benefit auction inquiry", "Check KC’s availability",
                     contact_fields("bn", email_required=True)
                     + _f("bn-org", "organization", "Organization", ac="organization")
                     + _f("bn-date", "event_date", "Event date", "date")
                     + _f("bn-venue", "venue", "Venue and city", opt=True, wide=True)
                     + '<input type="hidden" name="role" value="Nonprofit or event planner">',
                     "Check the date")
    body = hero("Benefit auctions", "Benefit auctioneer for galas and fundraisers",
                "KC calls live auctions and paddle raises for nonprofit events on the Treasure Coast.")
    body += section(split("What KC does on the night", "", defs([
        ("Before", "Helps you order the lots and set opening bids."),
        ("On stage", "Calls the live auction and the paddle raise."),
        ("With your team", "Works with your emcee and event staff on timing."),
    ])))
    body += section(f'<div class="split"><div><h2>Check a date</h2></div><div>{form}</div></div>', "pale", "book")
    return page("/benefit-auctions/", "Benefit Auctioneer for Galas, Treasure Coast | KC Daniel",
                "KC Daniel calls live auctions and paddle raises for nonprofit galas and fundraisers on the Treasure Coast.",
                body, partner=False)


def contact():
    form = lead_form("ct", "Contact", "Send KC a message",
                     contact_fields("ct")
                     + _f("ct-role", "role", "I am", "select", options=ROLES_OWNER)
                     + _f("ct-msg", "message", "Message", "textarea", wide=True, required=True, what="a message"),
                     "Send it to KC")
    body = hero("Contact", "Call KC",
                f"The fastest way to reach KC is the phone. For a price range, send the address with the "
                f'<a href="/sell/#price" style="color:#fff">price range form</a>.')
    body += contact_block("message", "Call KC", "Daniel Commercial is a team at Chapman Commercial Real Estate.", form)
    return page("/contact/", "Contact KC Daniel | Daniel Commercial, Stuart FL",
                f"Call KC Daniel at {PHONE}. Daniel Commercial at Chapman Commercial Real Estate, {ADDRESS}.", body)


def sms_terms():
    prose = f"""<div class="prose">
<p class="muted">Last updated {UPDATED}.</p>
<h2>Program</h2>
<p>Daniel Commercial updates. Messages come from Daniel Commercial, a team at Chapman Commercial Real Estate, Inc., about the request you sent: replies to your inquiry, appointment and call scheduling, and property updates you asked for.</p>
<h2>How you join</h2>
<p>By ticking the optional text box on a form on this website. Consent to texts is not a condition of any purchase or service, and you can send any form without it.</p>
<h2>Frequency and cost</h2>
<p>Message frequency varies. Msg &amp; data rates may apply.</p>
<h2>Stopping and help</h2>
<p>Reply STOP to opt out. Reply HELP for help, or call {tel(where="sms-terms")}.</p>
<h2>Privacy</h2>
<p>No mobile information will be shared with third parties or affiliates for marketing or promotional purposes. Text messaging opt-in data and consent are not shared with any third parties. See the <a href="/privacy/">Privacy policy</a> and <a href="/terms/">Terms of use</a>.</p>
<h2>Carriers</h2>
<p>Carriers are not liable for delayed or undelivered messages.</p>
</div>"""
    body = hero("SMS terms", "SMS terms", "The terms for text messages from Daniel Commercial.")
    body += section(prose)
    return page("/sms-terms/", "SMS Terms | Daniel Commercial", "Terms for text messages from Daniel Commercial updates.",
                body, partner=False)


COOKIE_LINK = '<li><button class="linkish" type="button" data-cookie-settings>Cookie settings</button></li>'


def cookie_notice():
    """Opt-in notice for ad cookies. Hidden until JS shows it: only when GA4_ID, META_PIXEL_ID or GTM_ID is set and the
    visitor hasn't chosen yet, or when the address ends in #cookies (for previewing it)."""
    who = " and ".join(x for x in (("Google" if (GA4_ID or GTM_ID) else ""), ("Meta" if META_PIXEL_ID else "")) if x) or "Google and Meta"
    return f"""<div class="cookie on-navy" id="cookie" role="region" aria-label="Cookie choice" hidden>
  <p><strong>{"Cookies for ads." if (META_PIXEL_ID or GTM_ID) else "Analytics cookies."}</strong> We'd like to use cookies from {who} to see {"which ads bring people to this site" if (META_PIXEL_ID or GTM_ID) else "which pages people use, so we can improve the site"}. They stay off unless you allow them. <a href="/privacy/#cookies">Privacy policy</a></p>
  <div class="cookie-btns"><button class="btn btn-light" type="button" data-consent="yes">Allow</button><button class="btn btn-line" type="button" data-consent="no">No thanks</button></div>
</div>
"""


def privacy():
    ads = ", ".join(x for x in (("Google Tag Manager and the Google tags it loads" if GTM_ID else ""),
                                ("Google Analytics" if GA4_ID else ""), ("the Meta pixel" if META_PIXEL_ID else "")) if x)
    ads_now = (f"<p>This site can also use {ads} to see which pages and sources bring people here. Advertising features are turned off. Those tools set cookies, so they "
               "load only after you choose Allow in the cookie notice. If you choose No thanks, they never load.</p>") if TRACKING else (
               "<p>This site does not use advertising or tracking cookies today. If we add Google Analytics or the Meta pixel later, "
               "they will load only after you allow them in a cookie notice, and this page will be updated first.</p>")
    prose = f"""<div class="prose">
<p class="muted">Last updated {UPDATED}.</p>
<p>This policy explains what Daniel Commercial collects through this website, how we use it, who we share it with, and the choices you have. Daniel Commercial is a team at Chapman Commercial Real Estate, Inc., a licensed Florida real estate brokerage. “We” and “us” mean Daniel Commercial and Chapman Commercial Real Estate.</p>
<h2>What you send us</h2>
<p>When you send a form, we receive what you type: your name, phone number, email address, the property address, your role (for example, owner or attorney), your message, and whether you ticked the box to get texts. We also record which form you used, the page it was on and the time.</p>
<h2>What is collected automatically</h2>
<p>Our host, Vercel, keeps short-lived server logs (your IP address, browser type and the pages requested) to run and protect the site. Vercel Web Analytics counts page views and clicks, such as taps on the phone number. It does not use cookies and does not identify you.</p>
<p>The maps on listing cards are drawn from OpenStreetMap, so your browser asks openstreetmap.org for the map images, which shares your IP address with them. Clicking a map opens Google Maps, and listing links open LoopNet or Crexi. Those sites have their own privacy policies.</p>
<h2 id="cookies">Cookies</h2>
{ads_now}
<p>Your cookie choice is saved in your browser, not in a cookie, and you can change it with Cookie settings at the bottom of any page{"" if TRACKING else " once that notice is live"}.</p>
<h2>How we use it</h2>
<p>To answer your request: to call, email or text you back, to prepare a price range if you asked for one, to send listing or auction updates you asked for, and to keep a record of the conversation. We also use it to keep the site working and secure, and to see which pages are useful.</p>
<h2>Who we share it with</h2>
<p>Form submissions go to our customer relationship management system, GoHighLevel, which stores the record and sends us a notification. Vercel hosts the site. Brokers and staff at Chapman Commercial Real Estate may see your request so we can serve you. We share information when the law requires it, or to protect our rights. We don’t sell your information, and we don’t share it with other companies for their own marketing.</p>
<h2>Text messages</h2>
<p>We text you only if you tick the optional box on a form. Your mobile number and text consent are not shared with third parties or affiliates for marketing or promotional purposes. Reply STOP to any message to stop, or HELP for help. See the <a href="/sms-terms/">SMS terms</a>.</p>
<h2>How long we keep it</h2>
<p>We keep inquiries and the records of a deal for as long as we need them to serve you and as long as Florida real estate record-keeping rules require. Then we delete them.</p>
<h2>Security</h2>
<p>The site runs over an encrypted connection, and form data goes straight to our CRM. No system is perfectly secure, so please don’t send account numbers or other sensitive financial details through a form.</p>
<h2>Children</h2>
<p>This site is for business and property owners. It is not meant for anyone under 18, and we don’t knowingly collect information from children.</p>
<h2>Your choices</h2>
<p>You can ask what we hold about you, ask us to correct it, or ask us to delete it, except where we must keep a record by law. Call {tel(where="privacy")} or write to Daniel Commercial, Chapman Commercial Real Estate, {e(ADDRESS)}.</p>
<h2>Changes</h2>
<p>When we change this policy we update the date at the top of this page.</p>
</div>"""
    body = hero("Privacy", "Privacy policy", "What this website collects, why, who sees it, and how to ask us to delete it.")
    body += section(prose)
    return page("/privacy/", "Privacy Policy | Daniel Commercial", "How Daniel Commercial collects, uses and protects the information you send through this website.",
                body, partner=False)


def terms():
    prose = f"""<div class="prose">
<p class="muted">Last updated {UPDATED}.</p>
<p>These terms apply to your use of this website. By using it, you agree to them. Daniel Commercial is a team at Chapman Commercial Real Estate, Inc., a licensed Florida real estate brokerage. “We” and “us” mean Daniel Commercial and Chapman Commercial Real Estate.</p>
<h2>Listing information</h2>
<p>Property information on this site, including prices, sizes, rates and availability, comes from the listing broker and other sources we believe are reliable, but it is not guaranteed. It may contain errors, and it can change, or the property can be withdrawn, sold or leased, without notice. Check every fact yourself, with your own advisors, before you rely on it.</p>
<h2>Not an offer</h2>
<p>Nothing on this site is an offer to sell, lease or buy property, or a solicitation of an offer where one would be unlawful. A transaction happens only under a written agreement signed by the parties.</p>
<h2>Price ranges and opinions</h2>
<p>{BPO} Market comments on this site are general information, not advice for your situation.</p>
<h2>No legal, tax or investment advice</h2>
<p>KC Daniel holds a law degree, but nothing on this site is legal, tax, financial or investment advice, and contacting us does not create an attorney-client relationship. Talk to your own attorney, CPA or advisor.</p>
<h2>Brokerage relationship</h2>
<p>Using this site or sending a form does not create a brokerage relationship. Florida law requires us to tell you in writing what kind of relationship we have with you before or at the time we enter into one.</p>
<h2>Other websites</h2>
<p>Links to LoopNet, Crexi, Google Maps, Chapman Commercial Real Estate and other sites are for your convenience. We don’t control those sites and aren’t responsible for what they say or do.</p>
<h2>Our content</h2>
<p>The text, photos, logos and design of this site belong to Daniel Commercial, Chapman Commercial Real Estate, or the people who licensed them to us. Don’t copy them for commercial use without written permission.</p>
<h2>Using the site</h2>
<p>Don’t use the site for anything unlawful, try to break or overload it, or scrape it in bulk.</p>
<h2>No warranty and limits on liability</h2>
<p>The site is provided as is, without warranties of any kind. To the fullest extent the law allows, we are not liable for any loss that comes from using the site or relying on its content.</p>
<h2>Florida law</h2>
<p>Florida law governs these terms, without regard to its conflict-of-law rules. Any dispute about them belongs in the state or federal courts for Martin County, Florida.</p>
<h2>Changes</h2>
<p>When we change these terms we update the date at the top of this page. Questions: call {tel(where="terms")}.</p>
</div>"""
    body = hero("Terms", "Terms of use", "The rules for using this website and the listing information on it.")
    body += section(prose)
    return page("/terms/", "Terms of Use | Daniel Commercial", "Terms of use for DanielCommercial.com, including how to read listing information.",
                body, partner=False)


def accessibility():
    prose = f"""<div class="prose">
<p class="muted">Last updated {UPDATED}.</p>
<p>We want everyone to be able to use this website, including people who use a screen reader, a keyboard instead of a mouse, magnification or voice control.</p>
<h2>What we aim for</h2>
<p>Our goal is to meet the Web Content Accessibility Guidelines (WCAG) 2.1 at level AA. We build the site with readable text contrast, labels on every form field, a skip link, visible keyboard focus, and text descriptions for photos. We don’t use an accessibility overlay widget.</p>
<h2>What we know isn’t perfect</h2>
<p>The listing maps are images from OpenStreetMap. Each card also gives the full street address in text, and the map opens the address in Google Maps. Pages on other sites we link to, such as LoopNet and Crexi, are outside our control.</p>
<h2>Tell us about a problem</h2>
<p>If something on this site is hard to use, call {tel(where="accessibility")} or write to Daniel Commercial, Chapman Commercial Real Estate, {e(ADDRESS)}. Tell us the page and what went wrong. We’ll get you the information another way and fix the page.</p>
</div>"""
    body = hero("Accessibility", "Accessibility", "How we keep this site usable for everyone, and how to tell us when it isn’t.")
    body += section(prose)
    return page("/accessibility/", "Accessibility | Daniel Commercial", "Daniel Commercial's accessibility statement and how to report a problem with this website.",
                body, partner=False)


def not_found():
    acts = btn("See current listings", "/listings/", "light", "404") + btn("Back to the home page", "/", "line", "404")
    body = hero("404", "That page isn’t here.", "The link may be old, or the property may have sold or leased. The rest of the site is right where you left it.", acts)
    links = """<div class="prose"><h2>Where to go next</h2><ul>
<li><a href="/sell/">Sell a property</a></li>
<li><a href="/buy/">Buy or invest</a></li>
<li><a href="/lease/">Lease space</a></li>
<li><a href="/auctions/">Auctions</a></li>
<li><a href="/contact/">Contact KC</a></li>
</ul><p>Or call """ + tel(where="404") + ".</p></div>"
    body += section(links)
    html_ = page("/404/", "Page not found | Daniel Commercial", "This page isn't on DanielCommercial.com.", body, partner=False, index=False)
    # A 404 has no canonical address of its own.
    return "\n".join(l for l in html_.split("\n") if not l.startswith('<link rel="canonical"'))


# ---------------------------------------------------------------- deal-type landing pages (search + future ads)
# One page per deal type, built only where Chapman has live inventory. Listings come from LISTINGS, so the
# pages change when the listings do. No invented rents, vacancy or market stats: the only numbers shown are
# the asking prices on the listings themselves.
MARTIN = {"Stuart", "Hobe Sound", "Palm City", "Jensen Beach", "Port Salerno"}
ST_LUCIE = {"Port Saint Lucie", "Fort Pierce"}


def _rate_range(rows):
    """Lowest and highest asking rate printed on the listings, e.g. ('$20.00', '$34.00'). None if none parse."""
    import re as _re
    nums = []
    for x in rows:
        nums += [float(n.replace(",", "")) for n in _re.findall(r"\$([\d,]+\.?\d*)", x["price"])]
    if not nums:
        return None
    return f"${min(nums):,.2f}", f"${max(nums):,.2f}"


def _faq_ld(items):
    import re as _re
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": _re.sub("<[^>]+>", "", a)}}
        for q, a in items]}


def _deal_form(p, form_name, title, role_options, kind_default):
    return lead_form(p, form_name, title,
                     contact_fields(p)
                     + _f(f"{p}-role", "role", "I am", "select", options=role_options)
                     + _f(f"{p}-need", "message", "What you need", "textarea", wide=True, opt=True,
                          ph=kind_default)
                     + f'<input type="hidden" name="deal_type" value="{e(form_name)}">',
                     "Send it to KC")


def _deal_page(path, title, description, band, h1, lead, photo, listings_rows, listings_title, listings_note,
               body_sections, faq_items, form, form_title, form_intro, related):
    body = hero(band, h1, lead,
                btn("See the spaces", "#available", "light") + btn("Call KC", "tel:" + PHONE_TEL, "line", "hero"),
                photo=photo)
    note = (f'<p class="lnote">{listings_note} Listings are Chapman Commercial Real Estate’s, shown with each listing '
            f'agent. Prices, sizes and availability come from the listing and can change; confirm before relying on '
            f'them. Last checked {UPDATED}.</p>')
    body += section(f"<h2>{listings_title}</h2>" + listing_grid(listings_rows, path.strip("/")) + note, id_="available")
    for i, s in enumerate(body_sections):
        body += section(s, "pale" if i % 2 == 0 else "")
    body += section(split("Questions people ask", "", faq(faq_items)), "pale" if len(body_sections) % 2 == 0 else "")
    body += section(f'<div class="split"><div><h2>{form_title}</h2><p class="intro">{form_intro} Or call '
                    f'{tel(where=path.strip("/"))}.</p></div><div>{form}</div></div>', "pale", "ask")
    links = "".join(f'<li><a href="{h}">{e(t)}</a></li>' for h, t in related)
    body += section(f'<h2>Related</h2><ul class="related">{links}</ul>')
    return page(path, title, description, body, jsonld=[_faq_ld(faq_items)])


def office_lease_lp():
    rows = [x for x in LISTINGS if x["deal"] == "lease" and x["kind"].startswith("Office") and x["city"] in MARTIN]
    r = _rate_range(rows)
    rates = (f" Asking rents on these run from {r[0]} to {r[1]} per square foot a year." if r else "")
    corridors = split("Where Stuart’s office space is", "", defs([
        ("Federal Highway", "The main office corridor through Stuart, with visible buildings that clients find easily."),
        ("Central Parkway and Kanner Highway", "Professional plazas and office condos south and west of downtown."),
        ("Downtown Stuart", "Smaller suites close to the courthouse and the waterfront."),
    ]))
    what = split("What KC does for a tenant", "You tell KC the use, the size and the budget. He does the rest.", defs([
        ("The search", "Listed space from every brokerage, not just Chapman, plus space a landlord hasn’t listed yet."),
        ("The real cost", "Base rent, plus the taxes, insurance and common-area charges (CAM) that come with it, so "
         "you compare spaces on what you’ll actually pay."),
        ("The terms", "Rent, term, renewal options, build-out and signage negotiated before you sign."),
    ]))
    landlord = split("Own office space in Martin County?", "", '<p class="measure">KC prices the space against what’s '
                     'leasing now, markets it, screens tenants and negotiates the lease. <a href="/lease/">How landlord '
                     'representation works</a>.</p>')
    faqs = [
        ("Who pays KC when I’m the tenant?", "Usually the landlord pays the leasing commission. KC tells you how he’s "
         "paid, in writing, before you tour anything."),
        ("Is the advertised rent what I’ll pay?", "Often not. Ask whether the rate is gross, modified gross or NNN. "
         "With NNN you also pay a share of taxes, insurance and common-area costs, so two spaces at the same rate "
         "can cost very different amounts."),
        ("Can you find office space that isn’t listed?", "Often, yes. KC asks landlords directly about space coming "
         "open, including space that never reaches LoopNet."),
        ("How early should I start looking?", "Leave time for the search, the negotiation and any build-out. If your "
         "current lease has a notice date, start well before it."),
        ("Do you handle medical office?", "Yes. Medical office has its own needs, like plumbing, parking and "
         "accessibility, and KC checks them before you see a space."),
    ]
    form = _deal_form("ol", "Office lease inquiry", "Tell KC what you need",
                      ["A tenant looking for space", "A landlord", "Other"], "e.g. 2,000 SF office, Federal Hwy, by March")
    return _deal_page(
        "/office-space-for-lease-stuart-fl/",
        "Office Space for Lease in Stuart, FL | Daniel Commercial",
        "Office and medical office space for lease in Stuart, Hobe Sound and Martin County, FL. Current Chapman "
        "Commercial Real Estate listings, plus tenant representation from KC Daniel.",
        "Lease · Office", "Office space for lease in Stuart, FL",
        "Office and medical office space in Stuart and Martin County, listed by Chapman Commercial Real Estate. "
        "Tell KC the size and the budget and he’ll find it, including space that isn’t listed yet.",
        (picture("office-glass", "Glass-fronted commercial office building", eager=True), ""),
        rows, f"{len(rows)} office listings available now", rates.strip(),
        [corridors, what, landlord], faqs, form, "Tell KC what you need",
        "Size, area, budget and move-in date are enough to start.",
        [("/listings/", "All Chapman listings"), ("/warehouse-flex-space-for-lease-stuart-fl/", "Warehouse and flex space for lease"),
         ("/commercial-property-for-sale-stuart-fl/", "Commercial property for sale"), ("/lease/", "Landlord and tenant representation")])


def warehouse_lease_lp():
    rows = [x for x in LISTINGS if x["deal"] == "lease" and any(k in x["kind"] for k in ("Industrial", "Flex"))
            and x["city"] in MARTIN | ST_LUCIE]
    r = _rate_range(rows)
    rates = (f" Asking rents on these run from {r[0]} to {r[1]} per square foot a year." if r else "")
    areas = split("Where the warehouse and flex space is", "", defs([
        ("Stuart, near I-95", "The industrial parks around SW Enterprise Way and SW Ellipse Way."),
        ("Port St. Lucie", "Newer flex space in Tradition."),
        ("Fort Pierce", "Larger industrial buildings around Bell Ave and Oleander Ave."),
    ]))
    check = split("What to check before you sign", "KC walks every space with these in hand.", defs([
        ("Loading", "Dock-high or grade-level doors, how many, and how big. Can a box truck or a semi get in?"),
        ("Clear height", "The usable height inside, which decides how high you can stack."),
        ("Power", "Amps and phase. Equipment that needs three-phase power rules out a lot of buildings."),
        ("Zoning", "Whether your use is allowed there, before you sign, not after."),
        ("Office share", "How much of the space is finished office, and whether you need more or less."),
    ]))
    landlord = split("Own warehouse or flex space?", "", '<p class="measure">KC prices the space against what’s '
                     'leasing now, markets it to local and out-of-area users, and negotiates the lease. '
                     '<a href="/lease/">How landlord representation works</a>.</p>')
    faqs = [
        ("Who pays KC when I’m the tenant?", "Usually the landlord pays the leasing commission. KC tells you how he’s "
         "paid, in writing, before you tour anything."),
        ("What does NNN mean on a warehouse lease?", "You pay base rent plus your share of the property’s taxes, "
         "insurance and common-area costs. Ask for the current NNN estimate so you know the full monthly cost."),
        ("What’s the difference between flex and warehouse?", "Flex space mixes finished office with shop or storage, "
         "usually with grade-level doors. Warehouse space is mostly open floor with loading built for trucks."),
        ("Can you find space that isn’t listed?", "Often, yes. KC asks owners directly about space coming open, "
         "including space that never reaches LoopNet."),
        ("Do you only cover Stuart?", "No. Martin and St. Lucie counties, from Hobe Sound to Fort Pierce."),
    ]
    form = _deal_form("wl", "Warehouse lease inquiry", "Tell KC what you need",
                      ["A tenant looking for space", "A landlord", "Other"], "e.g. 5,000 SF, 2 grade-level doors, near I-95")
    return _deal_page(
        "/warehouse-flex-space-for-lease-stuart-fl/",
        "Warehouse & Flex Space for Lease, Stuart FL | Daniel Commercial",
        "Warehouse, industrial and flex space for lease in Stuart, Port St. Lucie and Fort Pierce. Current Chapman "
        "Commercial Real Estate listings, plus tenant representation from KC Daniel.",
        "Lease · Warehouse and flex", "Warehouse and flex space for lease in Stuart and the Treasure Coast",
        "Warehouse, industrial and flex space in Martin and St. Lucie counties, listed by Chapman Commercial Real "
        "Estate. Tell KC the size, the doors and the power you need.",
        (picture("loading-docks", "Warehouse loading docks with roll-up doors", eager=True), ""),
        rows, f"{len(rows)} warehouse and flex listings available now", rates.strip(),
        [areas, check, landlord], faqs, form, "Tell KC what you need",
        "Size, doors, power and area are enough to start.",
        [("/listings/", "All Chapman listings"), ("/office-space-for-lease-stuart-fl/", "Office space for lease"),
         ("/commercial-property-for-sale-stuart-fl/", "Commercial property for sale"), ("/lease/", "Landlord and tenant representation")])


def sale_lp():
    rows = [x for x in LISTINGS if x["deal"] == "sale" and x["city"] in MARTIN | ST_LUCIE]
    what = split("What KC does for a buyer", "", defs([
        ("The search", "Any listed property, not just Chapman’s, plus private sales that never reach the market, "
         "under NDA where appropriate."),
        ("The numbers", "Rents, expenses and comparable sales gathered before you make an offer."),
        ("The offer", "Price, deposit, due-diligence period and closing date negotiated for you."),
        ("1031 buyers", "The search built around your 45-day and 180-day dates. <a href=\"/buy/\">How 1031 "
         "buying works</a>."),
    ]))
    owners = split("Thinking of selling instead?", "", '<p class="measure">KC gives you a written price range first, '
                   'then lays out your options: list it, sell it privately, or sell it at auction with a target date set with you. '
                   '<a href="/sell/#price">Get a price range</a>.</p>')
    faqs = [
        ("Does KC only show Chapman’s listings?", "No. He can show you any listed property, and he hears about "
         "private sales that aren’t advertised."),
        ("Can you help with a 1031 exchange?", "Yes. You have 45 days after your sale to identify replacement property "
         "and 180 days to close. KC builds the search around those dates. Your qualified intermediary and CPA run "
         "the exchange itself."),
        ("What happens after I send my criteria?", "KC reads it and calls you about what fits. If nothing fits yet, "
         "he keeps it and calls when something does."),
        ("Do you sell property at auction too?", "Yes. If a property is headed to auction, KC walks you through the "
         "published terms before you bid. <a href=\"/auctions/\">How KC’s auctions work</a>."),
    ]
    form = _deal_form("sp", "Commercial purchase inquiry", "Send KC your criteria",
                      ["Buyer or 1031 investor", "An owner thinking about selling", "Other"],
                      "e.g. Industrial, Martin County, up to $2M, 1031 exchange")
    return _deal_page(
        "/commercial-property-for-sale-stuart-fl/",
        "Commercial Property for Sale in Stuart, FL | Daniel Commercial",
        "Commercial property for sale in Stuart, Martin County and St. Lucie County: office, industrial, flex and "
        "land. Current Chapman Commercial Real Estate listings, plus buyer representation from KC Daniel.",
        "Buy · Commercial property", "Commercial property for sale in Stuart and the Treasure Coast",
        "Office, industrial, flex and land for sale in Martin and St. Lucie counties, listed by Chapman Commercial "
        "Real Estate. Send KC your criteria and he’ll tell you what fits, listed or not.",
        (picture("marina-aerial", "Aerial view of a marina with boat slips and waterfront buildings", eager=True), ""),
        rows, f"{len(rows)} properties for sale now", "",
        [what, owners], faqs, form, "Send KC your criteria",
        "Type, area, price range and whether it’s a 1031 are enough to start.",
        [("/listings/", "All Chapman listings"), ("/buy/", "Buying and 1031 exchanges"),
         ("/office-space-for-lease-stuart-fl/", "Office space for lease"), ("/warehouse-flex-space-for-lease-stuart-fl/", "Warehouse and flex space for lease")])


PAGES = {
    "index.html": ("/", home, True),  # (path, builder, listed in sitemap)
    "sell/index.html": ("/sell/", sell, True),
    "buy/index.html": ("/buy/", buy, True),
    "lease/index.html": ("/lease/", lease, True),
    "auctions/index.html": ("/auctions/", auctions, True),
    "about/index.html": ("/about/", about, True),
    "attorneys-lenders/index.html": ("/attorneys-lenders/", attorneys, True),
    "distressed/index.html": ("/distressed/", distressed, True),
    "contact/index.html": ("/contact/", contact, True),
    "benefit-auctions/index.html": ("/benefit-auctions/", benefit, True),
    "listings/index.html": ("/listings/", listings, True),
    "closed-transactions/index.html": ("/closed-transactions/", closed, False),
    "privacy/index.html": ("/privacy/", privacy, True),
    "sms-terms/index.html": ("/sms-terms/", sms_terms, True),
    "terms/index.html": ("/terms/", terms, True),
    "accessibility/index.html": ("/accessibility/", accessibility, True),
    "office-space-for-lease-stuart-fl/index.html": ("/office-space-for-lease-stuart-fl/", office_lease_lp, True),
    "warehouse-flex-space-for-lease-stuart-fl/index.html": ("/warehouse-flex-space-for-lease-stuart-fl/", warehouse_lease_lp, True),
    "commercial-property-for-sale-stuart-fl/index.html": ("/commercial-property-for-sale-stuart-fl/", sale_lp, True),
    "404.html": ("/404/", not_found, False),
}


AUCTION_PAGES = {"/auctions/", "/benefit-auctions/"}

# Search and AI crawlers named so it is explicit that they may read the site. A crawler that matches a named
# group ignores the "*" group, so the named group repeats the same rules.
AI_CRAWLERS = [
    "Googlebot", "Google-Extended", "Bingbot", "Applebot", "Applebot-Extended", "DuckDuckBot", "DuckAssistBot",
    "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User",
    "PerplexityBot", "Perplexity-User", "Amazonbot", "Meta-ExternalAgent", "MistralAI-User", "CCBot",
]
ROBOTS_RULES = "Allow: /\nAllow: /brand/logo/\nDisallow: /brand/\nDisallow: /branding/\n"


def robots_txt():
    named = "".join(f"User-agent: {x}\n" for x in AI_CRAWLERS)
    return (f"{named}{ROBOTS_RULES}\nUser-agent: *\n{ROBOTS_RULES}\n"
            f"Sitemap: {SITE_URL}/sitemap.xml\n# Plain-text summary for AI assistants: {SITE_URL}/llms.txt\n")


def llms_txt():
    """/llms.txt (llmstxt.org): what the site is and where each answer lives. Facts only, from the pages."""
    def meta(rel):
        h = (DIST / rel).read_text(encoding="utf-8")
        t = html.unescape(re.search(r"<title>(.*?)</title>", h).group(1))
        d = html.unescape(re.search(r'<meta name="description" content="(.*?)"', h).group(1))
        return t, d

    def items(rels):
        out = []
        for rel in rels:
            path = PAGES[rel][0]
            t, d = meta(rel)
            out.append(f"- [{t.split(' | ')[0]}]({SITE_URL}{path}): {d}")
        return "\n".join(out)

    sale = sum(1 for x in LISTINGS if x["deal"] == "sale")
    lease = len(LISTINGS) - sale
    return f"""# Daniel Commercial

> Daniel Commercial is a commercial real estate team at Chapman Commercial Real Estate, Inc. in Stuart, Florida, led by KC Daniel (broker associate and auctioneer). It prices, sells, auctions and leases commercial property on the Treasure Coast, mainly Martin and St. Lucie counties.

Key facts:
- Broker of record: Chapman Commercial Real Estate, Inc., licensed Florida real estate brokerage, CQ1067433 ({"https://chapmancresfl.com/"}). Daniel Commercial is a team at Chapman, not a separate brokerage.
- KC Daniel, Broker Associate, BK3435557. 2010 Florida State Bid Calling Champion; second-generation auctioneer; board member, Florida Auctioneers Association; former Special Magistrate; J.D., Nova Southeastern University; taught law at Indian River State College.
- Office: {ADDRESS}. Phone: {COMMERCIAL_PHONE[0]}. For an auction, use the contact details on the auctions page.
- Towns: {", ".join(TOWNS)}. Counties: Martin and St. Lucie first; Palm Beach, Broward and Miami-Dade when the property calls for it.
- Property types: office, industrial and flex, waterfront and marinas, retail, land, and 1031 replacement property.
- Current listings: {sale} for sale and {lease} for lease, all listed by Chapman Commercial Real Estate (updated {UPDATED}). Listing details are subject to change; confirm with the listing agent.
- A written price range from KC is a broker price opinion, not an appraisal. KC holds a law degree but acts as a broker; nothing on the site is legal or tax advice.

## Services
{items(["sell/index.html", "buy/index.html", "lease/index.html", "auctions/index.html", "distressed/index.html", "attorneys-lenders/index.html", "benefit-auctions/index.html"])}

## Property for sale and lease
{items(["listings/index.html", "office-space-for-lease-stuart-fl/index.html", "warehouse-flex-space-for-lease-stuart-fl/index.html", "commercial-property-for-sale-stuart-fl/index.html"])}

## About and contact
{items(["about/index.html", "contact/index.html"])}

## Optional
{items(["privacy/index.html", "terms/index.html", "sms-terms/index.html", "accessibility/index.html"])}
"""


# AI training and answer crawlers, blocked while NOINDEX is on.
AI_BLOCK = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User",
            "anthropic-ai", "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot-Extended", "CCBot",
            "Amazonbot", "Meta-ExternalAgent", "Meta-ExternalFetcher", "FacebookBot", "Bytespider", "cohere-ai",
            "MistralAI-User", "DuckAssistBot", "YouBot", "Diffbot", "ImagesiftBot", "Omgilibot", "Timpibot"]


def robots_hold():
    """Not indexed: AI crawlers may not crawl at all. Search engines may crawl, so they can read the
    noindex on each page and drop it from results. A Disallow would hide the noindex from them."""
    ai = "".join(f"User-agent: {x}\n" for x in AI_BLOCK)
    return f"{ai}Disallow: /\n\nUser-agent: *\nAllow: /\n"


def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    (DIST / "assets").mkdir(parents=True)
    for f in ("site.css", "site.js"):
        shutil.copy(ROOT / "assets" / f, DIST / "assets" / f)
    shutil.copytree(ROOT / "static", DIST, dirs_exist_ok=True)
    shutil.copy(REPO / "concepts" / "og-image.jpg", DIST / "og-image.jpg")
    global PHONE, PHONE_TEL
    for rel, (path, fn, _) in PAGES.items():
        PHONE, PHONE_TEL = AUCTION_PHONE if path in AUCTION_PAGES else COMMERCIAL_PHONE
        p = DIST / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(fn(), encoding="utf-8")
    # /palm-city-auction/: auction page (source: palm-city-auction/). Not linked until Alex approves it.
    auction = (REPO / "palm-city-auction" / "index.html").read_text(encoding="utf-8").replace("{{SITE_URL}}", SITE_URL)
    shutil.copytree(REPO / "palm-city-auction", DIST / "palm-city-auction")
    (DIST / "palm-city-auction" / "index.html").write_text(auction, encoding="utf-8")
    # /branding/ (direction review) and /brand/ (style guide): internal, always noindex.
    shutil.copytree(REPO / "branding", DIST / "branding")
    shutil.copytree(REPO / "brand", DIST / "brand")
    listed = [path for path, _, ok in PAGES.values() if ok]
    lastmod = datetime.datetime.strptime(UPDATED, "%B %d, %Y").date().isoformat()
    urls = "".join(f"  <url><loc>{SITE_URL}{p}</loc><lastmod>{lastmod}</lastmod></url>\n" for p in listed)
    (DIST / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")
    (DIST / "robots.txt").write_text(robots_hold() if NOINDEX else robots_txt())
    if not NOINDEX:
        (DIST / "llms.txt").write_text(llms_txt(), encoding="utf-8")
    print(f"Built {len(PAGES)} pages into {DIST}")


if __name__ == "__main__":
    main()
