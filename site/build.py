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
                "Daniel Commercial is a team at Chapman Commercial Real Estate. KC Daniel, Broker Associate, BK3435557; Florida Auctioneer, AU3602.")
# Same line with the broker linked to Chapman's site, for the footer, About and Listings.
LICENSE_HTML = ('Broker: <a href="https://chapmancresfl.com/" rel="noopener">Chapman Commercial Real Estate, Inc.</a>, '
                "licensed Florida real estate brokerage, CQ1067433. Daniel Commercial is a team at Chapman Commercial "
                "Real Estate. KC Daniel, Broker Associate, BK3435557; Florida Auctioneer, AU3602.")
# Florida auction ads must show the auctioneer's name and license number, and the auction business's (s. 468.388(11), F.S.).
# KC has no active auction business (AB) license as of Dec 21, 2026: never print an AB number until he has a current one.
AUCTIONEER_LINE = "Auctioneer: KC Daniel, Florida license AU3602."
BPO = ("A written price range is a broker price opinion of value. It is not an appraisal and was not prepared "
       "by a licensed appraiser.")
UPDATED = "December 5, 2026"

# INDEXING SWITCH. True: every page is noindex, nofollow (meta tag here, X-Robots-Tag header in vercel.json),
# robots.txt blocks AI crawlers and lets search engines crawl only so they can see the noindex and drop pages.
# False: robots.txt allows crawling and points to sitemap.xml, and listed pages become indexable.
# Off since Dec 21, 2026 (Alex). To hide the site again, set True and restore the "/(.*)" X-Robots-Tag header in vercel.json.
# IndexNow (Bing and others, not Google): the key file is site/static/<key>.txt and must stay at the site root.
NOINDEX = False
# Keep the "Draft · Do not advertise" banner on every page until Alex says to remove it.
DRAFT = False
# Absolute base URL for canonical, Open Graph and the sitemap. Change when DanielCommercial.com is live.
SITE_URL = "https://danielcommercial.com"
# Ad measurement. Empty = off. Setting either turns on the cookie notice; the tag loads only after the
# visitor taps "Allow". Vercel Web Analytics and Speed Insights are cookieless and need no consent.
GA4_ID = "G-88QZDFS059"  # Google Analytics 4 (Alex, Dec 5); ad features off, loads only after "Allow"
META_PIXEL_ID = ""   # e.g. "123456789012345"
GTM_ID = ""          # Google Tag Manager container, e.g. "GTM-XXXXXXX" (Alex chose GA4 direct instead, Dec 5)
TRACKING = bool(GA4_ID or META_PIXEL_ID or GTM_ID)

e = html.escape

NAV = [
    ("/sell/", "Sell"), ("/buy/", "Buy & Invest"), ("/lease/", "Lease"), ("/listings/", "Listings"), ("/investment-sales/", "Investors"), ("/auctions/", "Auctions"),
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


# ---------------------------------------------------------------- site photos
# Every photo was checked on its source page for the license. CC BY and CC BY-SA ask for the credit, the license link
# and a note of changes: page() lists the credits for each photo a page uses, so keep the source fields filled in.
# Only a photo whose source names the place gets a caption. The others are general pictures and never name a place.
CC4 = ("CC BY-SA 4.0", "https://creativecommons.org/licenses/by-sa/4.0/")
BY2 = ("CC BY 2.0", "https://creativecommons.org/licenses/by/2.0/")
BYSA2 = ("CC BY-SA 2.0", "https://creativecommons.org/licenses/by-sa/2.0/")
PD = ("public domain", "")
PIXABAY = ("Pixabay Content License", "https://pixabay.com/service/license-summary/")
COMMONS = "https://commons.wikimedia.org/wiki/File:"
_PX = "https://pixabay.com/photos/"
_FL = "https://www.flickr.com/photos/"
# name: (alt, caption, focus point, source or None). source = (photographer, license, license link, photo page)
PHOTOS = {
    "inlet-aerial": ("Aerial view of a coastal inlet with boats and waterfront property", "", "", None),
    "marina-aerial": ("Aerial view of a marina with boat slips and waterfront buildings", "", "", None),
    "office-glass": ("Glass-fronted commercial office building", "", "", None),
    "office-gray": ("Two-story office building with tall windows and trees in front", "", "", None),
    "loading-docks": ("Warehouse loading docks with roll-up doors", "", "", None),
    "warehouse-aisle": ("Warehouse aisle between tall racks of boxes and pallets", "", "",
                        ("tianya1223", *PIXABAY, _PX + "store-stacks-shelves-stock-5619201/")),
    "flex-doors": ("Two rows of metal units with green roll-up doors along a paved drive", "", "",
                   ("paulbr75", *PIXABAY, _PX + "storage-warehouse-storage-warehouse-1553550/")),
    "meeting-room": ("Bright, empty meeting room with a white table and tall windows", "", "",
                     ("Pexels", *PIXABAY, _PX + "chairs-table-contemporary-furniture-2181960/")),
    "pasture": ("Green pasture behind a black board fence in Florida", "", "",
                ("babylass", *PIXABAY, _PX + "country-countryside-rural-fence-404309/")),
    "gavel": ("Wooden gavel resting on its block", "", "45% 50%",
              ("MiamiAccidentLawyer", *PIXABAY, _PX + "law-lawyer-attorney-justice-judge-4617873/")),
    "gala-table": ("Banquet table set with white linens, glasses and flowers", "", "35% 50%",
                   ("itusers", *PIXABAY, _PX + "gala-dinner-linens-gastronomy-hotel-3884732/")),
    "law-books": ("Shelf of bound law volumes", "", "",
                  ("a Pixabay contributor", *PIXABAY, _PX + "law-books-legal-books-library-blue-291687/")),
    "calculator": ("Pen and calculator on a page of figures", "", "70% 50%",
                   ("Edar", *PIXABAY, _PX + "business-calculator-calculation-861325/")),
    "floor-plan": ("Ruler lying across a building floor plan", "", "",
                   ("WOKANDAPIX", *PIXABAY, _PX + "blueprint-ruler-architecture-964630/")),
    "veterans-park": ("Flagpole and plaza at Veterans Memorial Park in Port St. Lucie",
                      "Veterans Memorial Park, Port St. Lucie", "", ("Phil Galdys", *BY2, _FL + "philgaldys/16170352187/")),
    "stuart-arch": ("Stuart Welcome Arch over NE Dixie Highway", "Stuart Welcome Arch, NE Dixie Highway", "48% 50%",
                    ("lsmadison", *BYSA2, _FL + "lashanley/9878985315/")),
    "riverside-park": ("White mansion above a terraced lawn at Indian Riverside Park in Jensen Beach",
                       "Indian Riverside Park, Jensen Beach", "60% 50%", ("lsmadison", *BYSA2, _FL + "lashanley/9878982245/")),
}
PHOTO_ALTS = {
    "old-roosevelt-bridge": ("Old Roosevelt Bridge over the St. Lucie River in Stuart", "85% 50%"),
    "stuart-downtown": ("Aerial view of downtown Stuart and its water tower", "28% 50%"),
    "palm-city-canal": ("Homes and docks along a Palm City canal at dusk", "70% 50%"),
    "manatee-pocket-sunrise": ("Sunrise over the water off Manatee Pocket in Port Salerno", "62% 50%"),
    "jensen-causeway-sunrise": ("Jensen Beach Causeway against a red sunrise", "35% 50%"),
    "lyons-bridge": ("Pier and open water near the Ernest Lyons Bridge on Hutchinson Island", "75% 50%"),
    "st-lucie-inlet": ("Aerial view of the St. Lucie Inlet and its jetty", "40% 50%"),
}


def photo_info(name):
    """(alt, caption, focus, source) for a site photo or one of the town photos."""
    if name in PHOTOS:
        return PHOTOS[name]
    _f, place, *source = next(p for p in TOWN_PHOTOS if p[0] == name)
    alt, focus = PHOTO_ALTS[name]
    return alt, place, focus, tuple(source)


def site_photo(name, sizes="(min-width: 900px) 44vw, 100vw", eager=False):
    alt, _cap, focus, _src = photo_info(name)
    town = name not in PHOTOS
    base, small, big = (f"/img/towns/{name}", 800, 1500) if town else (f"/img/{name}", 720, 1200)
    load = ' fetchpriority="high"' if eager else ' loading="lazy"'
    pos = f' style="object-position:{focus}"' if focus else ""
    return (f'<img src="{base}-{big}.webp" srcset="{base}-{small}.webp {small}w, {base}-{big}.webp {big}w" sizes="{sizes}" '
            f'alt="{e(alt)}" width="{big}" height="{big * 2 // 3}" decoding="async" data-photo="{name}"{pos}{load}>')


def hero_photo(name):
    return site_photo(name, eager=True), ""


def side_photo(name):
    """Photo under the heading in the left column of split()."""
    cap = photo_info(name)[1]
    c = f'<figcaption class="figure-note">{e(cap)}</figcaption>' if cap else ""
    return (f'<figure class="side-photo"><div class="cutphoto">{site_photo(name, "(min-width: 900px) 38vw, 100vw")}</div>'
            f'{c}</figure>')


def page_credits(body):
    """Credits for the photos on this page, in the order they appear. The slideshow keeps its own list."""
    items = []
    for name in dict.fromkeys(re.findall(r'data-photo="([^"]+)"', body)):
        alt, cap, _focus, source = photo_info(name)
        if not source:
            continue
        who, lic, lic_url, url = source
        lic_ = f'<a href="{lic_url}" rel="noopener">{e(lic)}</a>' if lic_url else e(lic)
        items.append(f'<li><a href="{url}" rel="noopener">{e(cap or alt)}</a> by {e(who)}, {lic_}</li>')
    if not items:
        return ""
    return ('<div class="page-credits"><div class="wrap"><details class="photo-credits"><summary>Photo credits</summary>'
            f'<ul>{"".join(items)}</ul><p>Photos are cropped and resized. Cropped CC BY-SA photos are shared under the same '
            'license.</p></details></div></div>')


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


def split(title, intro, body, h="h2", photo=None):
    it = f'<p class="intro">{intro}</p>' if intro else ""
    ph = side_photo(photo) if photo else ""
    return f'<div class="split"><div><{h}>{title}</{h}>{it}{ph}</div><div>{body}</div></div>'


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
    # Not on LoopNet yet: no slug, so the card links to KC's phone instead. Add the LoopNet id and slug once it is.
    dict(deal="lease", id="heritage-3475", slug="", name="Heritage Square Industrial Park", street="3475 SW Palm City School Ave", city="Palm City", zip="34990",
         kind="Industrial", size="About 7,500 SF warehouse and office · 2-year terms and up", built="", price="$18.00–$20.00 SF/YR NNN", agent=KC),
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
    "heritage-3475": (27.161799, -80.278561),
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
    details = (f'<a href="https://www.loopnet.com/Listing/{x["slug"]}/{x["id"]}/" rel="noopener" target="_blank" '
               f'data-where="{where}">Full details on LoopNet</a>') if x["slug"] else (
               f'<a href="tel:{PHONE_TEL}" data-where="{where}">Call KC about this space</a>')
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
    <p class="lc-links">{details}{crexi}</p>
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
<script defer src="/_vercel/speed-insights/script.js"></script>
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
{body}{page_credits(body)}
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
      <nav aria-label="Who we help"><h2>Who KC helps</h2><ul>
        <li><a href="/tenant-representation/">Tenants</a></li><li><a href="/landlord-leasing/">Landlords</a></li>
        <li><a href="/investment-sales/">Investors</a></li><li><a href="/owner-users/">Owner-users</a></li></ul></nav>
      <nav aria-label="Areas and tools"><h2>Areas &amp; tools</h2><ul>
        <li><a href="/commercial-real-estate-stuart-fl/">Stuart</a></li><li><a href="/commercial-real-estate-palm-city-fl/">Palm City</a></li>
        <li><a href="/commercial-real-estate-jensen-beach-fl/">Jensen Beach</a></li><li><a href="/commercial-real-estate-port-st-lucie-fl/">Port St. Lucie</a></li>
        <li><a href="/market-report/">Market report</a></li><li><a href="/tools/cap-rate-calculator/">Cap rate calculator</a></li>
        <li><a href="/tools/lease-cost-calculator/">Lease cost calculator</a></li><li><a href="/off-market/">Off-market list</a></li></ul></nav>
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


TOWN_PAGES = {"Stuart": "/commercial-real-estate-stuart-fl/", "Palm City": "/commercial-real-estate-palm-city-fl/",
              "Jensen Beach": "/commercial-real-estate-jensen-beach-fl/"}


def stories_block():
    """Client stories section, or nothing until STORIES has a real, approved entry."""
    if not STORIES:
        return ""
    items = "".join(f'<li><blockquote><p>{e(x["quote"])}</p></blockquote><p class="small muted">{e(x["name"])}'
                    f' · {e(x["kind"])}</p></li>' for x in STORIES)
    return section(f'<h2>Client stories</h2><ul class="promises">{items}</ul>', "pale")


# Photos behind "Where KC works": (file, place shown, photographer, license, license link, source page).
# Every photo was checked against its source page for the place and the license (see PHOTOS for the rules).
TOWN_PHOTOS = [
    ("old-roosevelt-bridge", "Old Roosevelt Bridge, Stuart", "Ragestrike", *PD,
     COMMONS + "OldRooseveltBridge10-19-2014.jpg"),
    ("stuart-downtown", "Downtown Stuart", "JonathanPuello", *CC4, COMMONS + "Stuart,_FL._Downtown.jpg"),
    ("palm-city-canal", "Canal at dusk, Palm City", "luvjnx", *BY2,
     "https://www.flickr.com/photos/jpck/2800663914/"),
    ("manatee-pocket-sunrise", "Sunrise off Manatee Pocket, Port Salerno", "WIDTTF", *BYSA2,
     "https://www.flickr.com/photos/widttf/8645427817/"),
    ("jensen-causeway-sunrise", "Jensen Beach Causeway", "Taimesmom", *PIXABAY,
     "https://pixabay.com/photos/sunrise-causeway-jensen-beach-1709951/"),
    ("house-of-refuge", "House of Refuge, Hutchinson Island", "RobertNCloutier", *CC4,
     COMMONS + "Giilbert%27s_Bar_House_of_Refuge.jpg"),
    ("anchorage-marina", "Anchorage Marina, Stuart", "Daniel Di Palma", *CC4,
     COMMONS + "Stuart_-_Anchorage_Marina_boats.jpg"),
    ("lyons-bridge", "Ernest Lyons Bridge, Hutchinson Island", "Tamanoeconomico", *CC4,
     COMMONS + "Ernest_Lyons_Bridge.jpg"),
    ("st-lucie-inlet", "St. Lucie Inlet", "Tony Santana, U.S. Army Corps of Engineers", *PD,
     COMMONS + "St_Lucie_Inlet_aerial_view.jpg"),
]


def towns_slides():
    """Background slideshow. The first photo is in the page; site.js loads and rotates the rest."""
    out = []
    for i, (f, place, *_rest) in enumerate(TOWN_PHOTOS):
        srcset = f"/img/towns/{f}-800.webp 800w, /img/towns/{f}-1500.webp 1500w"
        src = (f'src="/img/towns/{f}-1500.webp" srcset="{srcset}" loading="lazy" class="is-on"' if i == 0
               else f'data-src="/img/towns/{f}-1500.webp" data-srcset="{srcset}"')
        out.append(f'<img {src} sizes="100vw" alt="" decoding="async" data-place="{e(place)}">')
    return f'<div class="slides" data-slides aria-hidden="true">{"".join(out)}</div>'


def towns_credits():
    def one(p):
        _f, place, who, lic, lic_url, page_url = p
        name = f'<a href="{lic_url}" rel="noopener">{e(lic)}</a>' if lic_url else e(lic)
        return f'<li><a href="{page_url}" rel="noopener">{e(place)}</a> by {e(who)}, {name}</li>'
    return ('<details class="photo-credits"><summary>Photo credits</summary>'
            f'<ul>{"".join(one(p) for p in TOWN_PHOTOS)}</ul>'
            '<p>Photos are cropped, resized and shown under a color tint. The cropped CC BY-SA photos are shared under '
            'the same license.</p></details>')


def towns_block():
    t = "".join(f'<li><a href="{TOWN_PAGES[x]}">{e(x)}</a></li>' if x in TOWN_PAGES else f"<li>{e(x)}</li>" for x in TOWNS)
    inner = (f'<h2>Where KC works</h2><ul class="towns">{t}</ul>'
            '<p class="counties">Martin and St. Lucie counties first, including <a href="/commercial-real-estate-port-st-lucie-fl/">'
            'Port St. Lucie</a>. Palm Beach, Broward and Miami-Dade when the '
            'property calls for it. KC has built relationships with owners, lenders, attorneys, '
            'builders and other brokers up and down the Treasure Coast. The office is on SW Albany Ave in downtown '
            'Stuart.</p>'
            f'<div class="slide-bar"><p class="slide-place" data-slide-place>{e(TOWN_PHOTOS[0][1])}</p>'
            '<button type="button" class="slide-toggle" data-slide-toggle hidden>Pause slideshow</button></div>'
            + towns_credits())
    return f'<section class="section on-navy towns-band">{towns_slides()}<div class="wrap">{inner}</div></section>'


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
        ]), photo="stuart-arch")
    record = split("Earned at the auction podium and in the hearing room",
                   "A legal background means the terms get the same scrutiny as the price.",
                   defs([(e(k), e(v)) for k, v in RECORD]))
    working = split("What working with KC is like", "Understand the situation, lay out the options, help you "
                    "decide.", steps(WORKING_WITH_KC))
    how = split("What KC commits to", "", promises(FOUR_LINES), photo="marina-aerial")
    body += (section(work) + section(working, "pale") + section(calls) + section(record, "on-navy") + section(how)
             + stories_block() + towns_block())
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
        photo=hero_photo("inlet-aerial"),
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
                promises(FOUR_LINES), photo="floor-plan")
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
    body += section(split("Questions owners ask", "", faq(qa), photo="flex-doors"))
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
        photo=hero_photo("marina-aerial"),
    )
    what = split("What buyer representation covers", "", defs([
        ("The search", "Listed property, plus private sales that never reach the market, handled under NDA where appropriate."),
        ("The numbers", "Rents, expenses and comparable sales gathered before you make an offer."),
        ("The offer", "Price, deposit, due-diligence period and closing date negotiated for you."),
        ("Auctions", "If a property is headed to auction, KC walks you through the published terms before you bid."),
    ]), photo="office-gray")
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
    ]), photo="pasture")
    body += section(what) + section(x1031, "pale") + section(types)
    body += section(find_space_block("Property for sale and lease now", "Current Chapman listings in Stuart and the Treasure Coast."))
    body += section('<h2>More for buyers</h2><ul class="related"><li><a href="/investment-sales/">Investment property</a></li>'
                    '<li><a href="/owner-users/">Buying for your own business</a></li><li><a href="/off-market/">Off-market list</a></li>'
                    '<li><a href="/tools/cap-rate-calculator/">Cap rate calculator</a></li></ul>')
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
        photo=hero_photo("office-glass"),
    )
    sides = split("Two sides of a lease", "", defs([
        ("For landlords", "Asking rent set against the market, the space marketed, tenants screened and the lease "
         "negotiated on your terms."),
        ("For tenants", "Space found to fit the use, the size and the budget, and the rent, term and build-out "
         "negotiated before you sign."),
        ("Lease or sell", "Holding a building you may sell later? KC can price both paths so you can compare them."),
    ]), photo="meeting-room")
    body += section(sides)
    body += section('<h2>Space for lease now</h2><ul class="related"><li><a href="/office-space-for-lease-stuart-fl/">Office space for lease in Stuart</a></li>'
                    '<li><a href="/warehouse-flex-space-for-lease-stuart-fl/">Warehouse and flex space for lease</a></li>'
                    '<li><a href="/tenant-representation/">Tenant representation</a></li><li><a href="/landlord-leasing/">Landlord leasing</a></li>'
                    '<li><a href="/tools/lease-cost-calculator/">Lease cost calculator</a></li></ul>', "pale")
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
                photo=hero_photo("gavel"))
    fits = split("When an auction can fit", "KC walks you through how an auction compares with a listing for your "
                 "property.", defs([
        ("An estate", "The heirs want it sold, and they want a price everyone can see."),
        ("A partnership split", "A set date and published terms take the argument out of the price."),
        ("A lender deadline", "There’s a date on the calendar to plan around."),
        ("A business closing", "The owner is winding down and wants the building sold on published terms."),
    ]), photo="stuart-downtown")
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
                f'<p class="measure muted">{AUCTIONEER_LINE}</p>'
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
    body += section(split("KC’s background", "", bio, photo="law-books"))
    body += section(split("What working with KC is like", "Understand the situation, lay out the options, help you "
                          "decide.", steps(WORKING_WITH_KC), photo="floor-plan"), "pale")
    body += stories_block()
    body += section(split("The record", "", defs([(e(k), e(v)) for k, v in RECORD])), "on-navy")
    body += towns_block()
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
                photo=hero_photo("law-books"))
    who = split("Who sends KC work", "", defs([
        ("Estate and trust attorneys", "A building in the estate, heirs who want a number, a closing date to hit."),
        ("CPAs and fiduciaries", "A client selling, splitting with a partner or buying for a 1031."),
        ("Lenders and receivers", '<a href="/distressed/">REO, receivership and non-performing loans</a>.'),
    ]), photo="stuart-downtown")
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
                  + btn("Call to book a lunch-and-learn", "tel:" + PHONE_TEL, "", "lunch-and-learn"), photo="meeting-room")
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
        photo=hero_photo("loading-docks"),
    )
    what = split("What KC handles", "", defs([
        ("REO", "Bank-owned commercial property, priced, marketed and sold."),
        ("Receivership", "Property under a court-appointed receiver, sold on the receiver’s timeline."),
        ("Non-performing loans", "The collateral priced so you can weigh a workout against a sale."),
        ("Price opinions", BPO),
    ]), photo="office-gray")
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
                btn("For sale", "#sale", "light") + btn("For lease", "#lease", "line"),
                photo=hero_photo("st-lucie-inlet"))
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
                "KC calls live auctions and paddle raises for nonprofit events on the Treasure Coast.",
                photo=hero_photo("gala-table"))
    body += section(split("What KC does on the night", "", defs([
        ("Before", "Helps you order the lots and set opening bids."),
        ("On stage", "Calls the live auction and the paddle raise."),
        ("With your team", "Works with your emcee and event staff on timing."),
    ]) + f'<p class="measure muted" style="margin-top:18px">{AUCTIONEER_LINE}</p>'))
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
                f'<a href="/sell/#price" style="color:#fff">price range form</a>.',
                photo=hero_photo("stuart-arch"))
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
<p>Our host, Vercel, keeps short-lived server logs (your IP address, browser type and the pages requested) to run and protect the site. Vercel Web Analytics counts page views and clicks, such as taps on the phone number. Vercel Speed Insights measures how fast pages load for visitors. Neither tool uses cookies or identifies you.</p>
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
    ]), photo="stuart-downtown")
    what = split("What KC does for a tenant", "You tell KC the use, the size and the budget. He does the rest.", defs([
        ("The search", "Listed space from every brokerage, not just Chapman, plus space a landlord hasn’t listed yet."),
        ("The real cost", "Base rent, plus the taxes, insurance and common-area charges (CAM) that come with it, so "
         "you compare spaces on what you’ll actually pay."),
        ("The terms", "Rent, term, renewal options, build-out and signage negotiated before you sign."),
    ]))
    landlord = split("Own office space in Martin County?", "", '<p class="measure">KC prices the space against what’s '
                     'leasing now, markets it, screens tenants and negotiates the lease. <a href="/lease/">How landlord '
                     'representation works</a>.</p>', photo="meeting-room")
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
        hero_photo("office-gray"),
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
        ("Palm City", "Heritage Square Industrial Park on SW Palm City School Ave."),
    ]), photo="flex-doors")
    check = split("What to check before you sign", "KC walks every space with these in hand.", defs([
        ("Loading", "Dock-high or grade-level doors, how many, and how big. Can a box truck or a semi get in?"),
        ("Clear height", "The usable height inside, which decides how high you can stack."),
        ("Power", "Amps and phase. Equipment that needs three-phase power rules out a lot of buildings."),
        ("Zoning", "Whether your use is allowed there, before you sign, not after."),
        ("Office share", "How much of the space is finished office, and whether you need more or less."),
    ]), photo="warehouse-aisle")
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
        hero_photo("loading-docks"),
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
    ]), photo="office-glass")
    owners = split("Thinking of selling instead?", "", '<p class="measure">KC gives you a written price range first, '
                   'then lays out your options: list it, sell it privately, or sell it at auction with a target date set with you. '
                   '<a href="/sell/#price">Get a price range</a>.</p>', photo="flex-doors")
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
        hero_photo("pasture"),
        rows, f"{len(rows)} properties for sale now", "",
        [what, owners], faqs, form, "Send KC your criteria",
        "Type, area, price range and whether it’s a 1031 are enough to start.",
        [("/listings/", "All Chapman listings"), ("/buy/", "Buying and 1031 exchanges"),
         ("/office-space-for-lease-stuart-fl/", "Office space for lease"), ("/warehouse-flex-space-for-lease-stuart-fl/", "Warehouse and flex space for lease")])


# ---------------------------------------------------------------- service pages, market report, tools, areas
# Added Dec 5, 2026. Same rules as the rest of the site: only verified facts, no invented numbers. Every outside
# fact carries its source link. Market numbers come only from MARKET_REPORT below, which Alex/KC fill in.
SOURCES = {
    "rent_tax": ("https://www.hklaw.com/en/insights/publications/2025/07/florida-hb-7031-becomes-effective-oct-1-2025",
                 "Holland & Knight on Florida HB 7031"),
    "sba504": ("https://www.sba.gov/funding-programs/loans/504-loans", "SBA: 504 loans"),
    "mc_cra": ("https://www.martin.fl.us/about-cra", "Martin County CRA"),
}


def src(key):
    u, t = SOURCES[key]
    return f'<a href="{u}" rel="noopener">{e(t)}</a>'


PROVIDER = {"@type": "RealEstateAgent", "name": "Daniel Commercial", "url": SITE_URL + "/"}


def _service_ld(path, name, desc, audience):
    return {"@context": "https://schema.org", "@type": "Service", "name": name, "description": desc,
            "serviceType": name, "url": SITE_URL + path, "provider": PROVIDER,
            "audience": {"@type": "BusinessAudience", "audienceType": audience},
            "areaServed": [{"@type": "AdministrativeArea", "name": "Martin County, FL"},
                           {"@type": "AdministrativeArea", "name": "St. Lucie County, FL"}]}


def _related(links, title="Related"):
    li = "".join(f'<li><a href="{h}">{e(t)}</a></li>' for h, t in links)
    return f'<h2>{e(title)}</h2><ul class="related">{li}</ul>'


def _ask(p, form_name, title, roles, ph, extra=""):
    return lead_form(p, form_name, title,
                     contact_fields(p)
                     + _f(f"{p}-role", "role", "I am", "select", options=roles)
                     + extra
                     + _f(f"{p}-need", "message", "What you need", "textarea", wide=True, opt=True, ph=ph)
                     + f'<input type="hidden" name="deal_type" value="{e(form_name)}">',
                     "Send it to KC")


def _ask_section(where, title, intro, form):
    return section(f'<div class="split"><div><h2>{title}</h2><p class="intro">{intro} Or call '
                   f'{tel(where=where)}.</p></div><div>{form}</div></div>', "pale", "ask")


SERVICES = [("/tenant-representation/", "Tenants"), ("/landlord-leasing/", "Landlords"),
            ("/investment-sales/", "Investors"), ("/owner-users/", "Owner-users")]
AREAS = [("/commercial-real-estate-stuart-fl/", "Stuart"), ("/commercial-real-estate-palm-city-fl/", "Palm City"),
         ("/commercial-real-estate-jensen-beach-fl/", "Jensen Beach"),
         ("/commercial-real-estate-port-st-lucie-fl/", "Port St. Lucie")]
TOOLS = [("/market-report/", "Treasure Coast market report"), ("/tools/cap-rate-calculator/", "Cap rate calculator"),
         ("/tools/lease-cost-calculator/", "Lease cost calculator"), ("/off-market/", "Off-market deal list")]


def tenant_rep():
    faqs = [
        ("Who pays KC when I’m the tenant?", "In most leases the landlord pays the leasing commission. KC tells you "
         "how he’s paid, in writing, before you tour anything."),
        ("How early should I start?", "Work back from the notice date in your current lease, not the end date. A "
         "search, a negotiation and a build-out each take time, and the notice date is when you lose leverage on a renewal."),
        ("Is the advertised rent what I’ll pay?", "Often not. A NNN rate leaves out your share of taxes, insurance "
         "and common-area costs. Two spaces at the same base rent can cost very different amounts. The "
         '<a href="/tools/lease-cost-calculator/">lease cost calculator</a> adds it up.'),
        ("Is there still sales tax on commercial rent in Florida?", "No. Florida’s sales tax on commercial rent "
         f"ended on October 1, 2025 (HB 7031). Source: {src('rent_tax')}. Check that your landlord stopped billing it."),
        ("Does my attorney still review the lease?", "Yes. KC negotiates the business terms; your attorney reviews "
         "the lease. Nothing KC provides is legal advice."),
    ]
    body = hero("Tenants · Office, industrial, retail", "Tenant representation in Stuart and the Treasure Coast",
                "Looking for office, industrial or retail space? KC will help you understand your options, work out "
                "what each space will really cost, and stay with you through the lease. How he’s paid is in writing "
                "before you sign.",
                btn("Tell KC what you need", "#ask", "light") + btn("Lease cost calculator", "/tools/lease-cost-calculator/", "line"),
                photo=hero_photo("meeting-room"))
    body += section(split("How a search runs", "From the first call to the keys.", steps([
        ("What you need", "Use, size, area, budget, move-in date, and the notice date in your current lease."),
        ("The search", "Listed space from every brokerage, plus space a landlord hasn’t listed yet. KC tours it with you."),
        ("The comparison", "Each space priced on the full cost: base rent, NNN or CAM charges, yearly increases, "
         "free rent and build-out, side by side."),
        ("The negotiation", "Letters of intent to more than one landlord where it helps, so they compete for you."),
        ("The lease", "Your attorney reviews it. KC keeps track of the dates that matter later: options, notices, increases."),
    ])))
    body += section(split("What gets negotiated", "Rent is one line of a lease. These are the others.", defs([
        ("Yearly increases", "A fixed percentage or a set schedule, agreed up front."),
        ("Free rent", "Months at the start with no base rent, often traded for a longer term."),
        ("Build-out", "Who pays to fit the space to your use, and how much the landlord contributes."),
        ("Renewal options", "Your right to stay, and how the rent is set when you do."),
        ("Signage", "Building and road signage, which matters most for retail and medical."),
        ("Assignment", "Whether you can sublease or hand the lease to a buyer if you sell the business."),
        ("Exclusive use", "For retail: a promise the landlord won’t lease the next unit to your competitor."),
    ]), photo="floor-plan"), "pale")
    body += section(split("Already in a space?", "",
                          '<p class="measure">A renewal is a negotiation too. Your landlord knows what it costs you to '
                          'move. KC prices what else is available so you know what staying should cost, and starts '
                          'before your notice date.</p>', photo="office-gray"))
    body += section(split("Questions tenants ask", "", faq(faqs)), "pale")
    body += _ask_section("tenant-rep", "Tell KC what you need", "Use, size, area and move-in date are enough to start.",
                         _ask("tr", "Tenant representation", "Tell KC what you need",
                              ["A tenant looking for space", "A tenant up for renewal", "Other"],
                              "e.g. 2,500 SF office on Federal Hwy by June, current lease notice date March 1"))
    body += section(_related([("/office-space-for-lease-stuart-fl/", "Office space for lease"),
                              ("/warehouse-flex-space-for-lease-stuart-fl/", "Warehouse and flex space for lease"),
                              ("/tools/lease-cost-calculator/", "Lease cost calculator"), ("/owner-users/", "Thinking of buying instead?")]))
    desc = ("Tenant representation for office, industrial, flex, retail and medical space in Stuart, Martin County and "
            "St. Lucie County. KC Daniel finds the space and negotiates the lease. The landlord usually pays.")
    return page("/tenant-representation/", "Tenant Representation, Stuart & Treasure Coast FL | Daniel Commercial", desc,
                body, jsonld=[_service_ld("/tenant-representation/", "Commercial tenant representation", desc,
                                          "Businesses leasing commercial space"), _faq_ld(faqs)])


def landlord_leasing():
    faqs = [
        ("How is KC paid?", "A leasing commission set out in writing in the listing agreement before any marketing "
         "starts. You see the terms before you sign."),
        ("Will my space be on LoopNet and Crexi?", "Yes. KC lists through Chapman Commercial Real Estate, and "
         "Chapman’s listings run on LoopNet and Crexi as well as Chapman’s own site."),
        ("Should I offer free rent or a build-out allowance?", "Sometimes. Both cut what you net, so KC prices them as "
         "effective rent and compares them with holding out for a higher rate."),
        ("Can I lease it now and sell later?", "Yes. A building with a signed lease often sells better than an empty "
         "one. KC can price both paths so you can compare. <a href=\"/sell/\">How selling works</a>."),
    ]
    body = hero("Landlords · Office, industrial, retail", "Leasing your commercial space in Stuart and the Treasure Coast",
                "Have space to lease? KC will look at what’s leasing nearby, lay out your pricing and terms options, "
                "put the space in front of tenants and their brokers, and keep you informed through the lease.",
                btn("Talk to KC about your space", "#ask", "light") + btn("Call KC", "tel:" + PHONE_TEL, "line", "hero"),
                photo=hero_photo("flex-doors"))
    body += section(split("How a space gets leased", "", steps([
        ("Price it", "Asking rent set against comparable leases, not just comparable asking rents."),
        ("Get it ready", "What to fix before showing it, and what to leave for the tenant’s build-out."),
        ("Market it", "Chapman’s site, LoopNet and Crexi, a sign on the property, and calls to tenant brokers "
         "and local businesses that need space."),
        ("Check the tenant", "Financials, the business, the use, and whether zoning allows it. Personal guarantees "
         "where the credit calls for one."),
        ("Negotiate the lease", "Rent, term, increases, expense recovery, build-out and renewal options. Your "
         "attorney reviews the document."),
    ])))
    body += section(split("What KC watches for you", "", defs([
        ("Effective rent", "What you net after free rent, build-out and commissions, which is the number to compare offers on."),
        ("Credit", "A higher rent from a weak tenant can be worth less than a lower rent from a strong one."),
        ("Use and zoning", "A use that zoning won’t allow, or that bothers your other tenants, costs you later."),
        ("Expense recovery", "How taxes, insurance and common-area costs pass through, and how they’re reconciled each year."),
    ]), photo="office-glass"), "pale")
    body += section(split("Questions landlords ask", "", faq(faqs)))
    body += _ask_section("landlord", "Talk to KC about your space", "The address, the size and when it’s free are enough to start.",
                         _ask("ll", "Landlord leasing", "Tell KC about the space",
                              ["A landlord or owner", "A property manager", "Other"],
                              "e.g. 3,000 SF flex unit on SW Enterprise Way, vacant January 1"))
    body += section(_related([("/lease/", "Leasing overview"), ("/sell/", "Selling instead"),
                              ("/market-report/", "Treasure Coast market report"), ("/listings/", "Current Chapman listings")]))
    desc = ("Landlord leasing for office, industrial, flex and retail space in Stuart, Martin County and St. Lucie "
            "County. Pricing, marketing, tenant screening and lease negotiation from KC Daniel.")
    return page("/landlord-leasing/", "Landlord Leasing & Representation, Stuart FL | Daniel Commercial", desc, body,
                jsonld=[_service_ld("/landlord-leasing/", "Commercial landlord leasing", desc,
                                    "Owners of commercial property"), _faq_ld(faqs)])


def investment_sales():
    faqs = [
        ("What is a cap rate?", "Net operating income divided by price. A building that nets $100,000 a year and "
         "sells for $1,600,000 trades at a 6.25% cap rate. It ignores financing, lease term and condition, so it’s "
         'a starting point. Try the <a href="/tools/cap-rate-calculator/">cap rate calculator</a>.'),
        ("How does KC price an income property?", "From the leases and the expenses, not the asking price of the "
         "building next door. You get the price range in writing, with the numbers behind it."),
        ("Can the sale stay confidential?", "Yes. Tenants and staff often shouldn’t hear about a sale early. KC "
         "markets it privately, under NDA where appropriate."),
        ("Can you help with a 1031 exchange?", "Yes. You have 45 days after your sale to identify replacement property "
         "and 180 days to close. KC builds the search around those dates. Your qualified intermediary and CPA run the "
         "exchange itself; this isn’t tax advice."),
    ]
    body = hero("Investors · Income property", "Investment property sales on the Treasure Coast",
                "For investors buying or selling income property in Martin and St. Lucie counties: retail centers, "
                "flex and industrial, office and single-tenant buildings. KC underwrites the rent roll before anyone "
                "talks about price.",
                btn("Talk to KC", "#ask", "light") + btn("Join the off-market list", "/off-market/", "line"),
                photo=hero_photo("old-roosevelt-bridge"))
    body += section('<h2>Four ways KC works with investors</h2><div class="quad">'
                    '<div><h3>Selling</h3><p>Priced from the leases and expenses, marketed to buyers who own this kind '
                    'of property, openly or privately.</p></div>'
                    '<div><h3>Buying</h3><p>Listed property from every brokerage, plus owners who will sell but won’t '
                    'list. The numbers checked before you offer.</p></div>'
                    '<div><h3>1031 exchanges</h3><p>Replacement property found inside your 45-day and 180-day windows, '
                    'and a warning early when one won’t make it.</p></div>'
                    '<div><h3>Off-market</h3><p>Owners who want a quiet sale. <a href="/off-market/">Tell KC what you '
                    'buy</a> and he calls when one fits.</p></div></div>')
    body += section(split("What gets underwritten", "The same list whether you’re buying or selling.", defs([
        ("The rent roll", "Who pays what, and whether it matches the leases."),
        ("The leases", "Term left, renewal options, increases, and who pays taxes, insurance and repairs."),
        ("Expenses", "Taxes, insurance, maintenance, management and utilities the owner pays. In Florida, insurance "
         "and roof age move this line more than most."),
        ("Net operating income", "Income after vacancy and expenses, before debt."),
        ("Cap rate", "Net operating income divided by price, checked against recent sales of similar property."),
    ]), photo="calculator"), "pale")
    links = "".join(f'<li><a href="{h}">{e(t)}</a></li>' for h, t in TOOLS)
    body += section(split("Investor tools", "Free. The calculators run in your browser.", f'<ul class="related">{links}</ul>'))
    body += section(split("Questions investors ask", "", faq(faqs)), "pale")
    body += _ask_section("investor", "Talk to KC", "Tell KC what you own or what you’re looking for.",
                         _ask("iv", "Investment sales", "Tell KC about the deal",
                              ["Selling an investment property", "Buying for income", "A 1031 buyer", "Other"],
                              "e.g. selling a 4-tenant flex building in Stuart, or buying NNN retail up to $3M"))
    desc = ("Investment property sales in Martin and St. Lucie counties: retail, flex, industrial, office and "
            "single-tenant property. Underwriting, 1031 replacement property and off-market deals with KC Daniel.")
    return page("/investment-sales/", "Investment Property Sales, Treasure Coast FL | Daniel Commercial", desc, body,
                jsonld=[_service_ld("/investment-sales/", "Commercial investment property sales", desc,
                                    "Real estate investors"), _faq_ld(faqs)])


def owner_users():
    faqs = [
        ("Should my business buy or lease?", "It depends on how long you’ll stay, how much cash you want tied up, and "
         "how much the building has to change. KC prices both for the same need so you can compare. Your CPA should "
         "weigh in on the tax side."),
        ("What is an SBA 504 loan?", "Long-term, fixed-rate financing for owner-occupied commercial real estate and "
         "major equipment, made through a Certified Development Company. It can’t be used for rental property. "
         f"Source: {src('sba504')}. Your lender sets the down payment and terms."),
        ("Can I buy a building bigger than I need and lease the rest?", "Often, yes. Check the occupancy rules of the "
         "loan you plan to use before you choose the building."),
        ("What should I check before I buy?", "Zoning for your use, power, loading, parking, flood zone and "
         "insurance cost. KC checks them before you make an offer."),
    ]
    body = hero("Owner-users · Buy or lease your own building", "Buying or leasing the building your business runs from",
                "A contractor who needs a yard. A medical practice that wants its own office. A shop that needs "
                "three-phase power. KC helps you decide whether to buy or lease, then finds the building and negotiates it.",
                btn("Tell KC what you need", "#ask", "light") + btn("Call KC", "tel:" + PHONE_TEL, "line", "hero"),
                photo=hero_photo("warehouse-aisle"))
    body += section(split("Buy or lease", "KC prices both for the same need.", defs([
        ("Buying", "You build equity, control the building, and can lock in a fixed payment with fixed-rate financing. "
         "It ties up cash, and repairs are yours."),
        ("Leasing", "Cash stays in the business, and moving or growing is easier. Rent goes up over time, and the "
         "landlord decides what happens to the building."),
        ("Both", "Some owners buy more building than they need and lease the rest to a tenant."),
    ]), photo="floor-plan"))
    body += section(split("Financing an owner-occupied building", "", defs([
        ("SBA 504", f"Long-term, fixed-rate financing for owner-occupied real estate through a Certified Development "
         f"Company; not for rental property. {src('sba504')}."),
        ("Bank loans", "Conventional commercial mortgages from local and regional banks."),
        ("Your lender", "Sets the down payment, rate and term. KC can introduce lenders he has worked with."),
    ])), "pale")
    body += section(split("What KC checks first", "Before you fall for a building.", defs([
        ("Zoning", "Whether your use is allowed there, and who decides: the city or the county."),
        ("Power", "Amps and phase. Equipment that needs three-phase power rules out a lot of buildings."),
        ("Loading and parking", "Doors, truck access, and enough spaces for staff and customers."),
        ("Flood zone", "The zone, the elevation, and what that does to insurance."),
        ("Signage", "What the code allows on the building and the road."),
    ]), photo="flex-doors"))
    body += section(split("Questions owner-users ask", "", faq(faqs)), "pale")
    body += _ask_section("owner-user", "Tell KC what you need", "The business, the size and the area are enough to start.",
                         _ask("ou", "Owner-user inquiry", "Tell KC what you need",
                              ["A business looking to buy", "A business looking to lease", "Not sure yet"],
                              "e.g. HVAC contractor, 5,000 SF with a fenced yard, Stuart or Palm City"))
    body += section(_related([("/commercial-property-for-sale-stuart-fl/", "Commercial property for sale"),
                              ("/warehouse-flex-space-for-lease-stuart-fl/", "Warehouse and flex space for lease"),
                              ("/tools/lease-cost-calculator/", "Lease cost calculator"), ("/tenant-representation/", "Tenant representation")]))
    desc = ("Help for businesses buying or leasing their own building in Stuart, Martin County and St. Lucie County: "
            "buy-or-lease comparison, SBA 504 basics, zoning and power checks. KC Daniel, Daniel Commercial.")
    return page("/owner-users/", "Buy or Lease Your Business’s Building, Stuart FL | Daniel Commercial", desc, body,
                jsonld=[_service_ld("/owner-users/", "Owner-user commercial real estate", desc,
                                    "Businesses buying or leasing their own building"), _faq_ld(faqs)])


# ---------------------------------------------------------------- market report
# Fill in when an edition is ready. Every number needs a source; leave the list empty until then and the page says
# the first edition is in preparation. Example:
#   dict(quarter="Q1 2027", published="April 15, 2027", headline="...", points=[("Industrial", "...", "source url")])
MARKET_REPORT = [
    dict(quarter="December 2026", published="December 2026",
         headline="St. Lucie County sales rose 30% in the first half of 2026 while Martin County sales fell by half, "
                  "and Treasure Coast industrial leasing more than doubled.",
         points=[
             ("St. Lucie County sales", "$117.7M across 54 deals in January–June 2026, up 30% from $90.3M. "
              "Multifamily led at $71M, up from $19M.", "https://www.miamirealtors.com/wp-content/uploads/bsk-pdf-manager/2026/07/South-Florida-Commercial-Report_-MIAMI-Realtors_2026Q2.pdf"),
             ("Martin County sales", "$31.8M across 37 deals in January–June 2026, down 50% from $64.2M. "
              "Median office price per SF rose 8% to $229.", "https://www.miamirealtors.com/wp-content/uploads/bsk-pdf-manager/2026/07/South-Florida-Commercial-Report_-MIAMI-Realtors_2026Q2.pdf"),
             ("Industrial vacancy", "15.0% in Q3 2026, down from 15.7% at the end of 2025. Availability 18.5%.", "https://www.cbre.com/insights/figures/treasure-coast-industrial-figures-q3-2026"),
             ("Industrial leasing", "516,212 SF leased through Q3 2026, against 208,579 SF a year earlier.", "https://www.cbre.com/insights/figures/treasure-coast-industrial-figures-q3-2026"),
             ("Asking rents on Chapman listings", "Martin County office $20.00–$34.00/SF/yr; Treasure Coast "
              "industrial and flex $16.00–$25.00/SF/yr (asking, checked Dec 5, 2026).", "/listings/"),
         ]),
]
ROLES_REPORT = ["An owner", "An investor", "A tenant", "A broker", "An attorney or lender", "Other"]


def market_report():
    form = lead_form("mr", "Market report signup", "Get the quarterly report",
                     contact_fields("mr", email_required=True)
                     + _f("mr-role", "role", "I am", "select", options=ROLES_REPORT)
                     + _f("mr-county", "county", "Most interested in", "select",
                          options=["Martin County", "St. Lucie County", "Both"]),
                     "Email me the report",
                     "The report comes by email from Daniel Commercial. Unsubscribe any time.")
    if MARKET_REPORT:
        r = MARKET_REPORT[0]
        latest = (f'<h2>{e(r["quarter"])} highlights</h2><p class="intro">Published {e(r["published"])}. '
                  f'{e(r["headline"])}</p>' + defs([(e(k), f'{e(v)} <a href="{u}" rel="noopener">Source</a>')
                                                    for k, v, u in r["points"]]))
    else:
        latest = ('<div class="empty"><h2>The first edition is in preparation</h2><p>Sign up and it comes to your '
                  'inbox when it’s out. Every number in it will name its source.</p></div>')
    faqs = [
        ("Is it free?", "Yes."),
        ("How often does it come out?", "Once a quarter, by email."),
        ("Where do the numbers come from?", "Published market reports from MIAMI Realtors and CBRE, current "
         "Chapman Commercial Real Estate listings, and public records. Each number names and links its source, "
         "and asking rents are labeled as asking, not signed."),
        ("Will you share my email?", "No. See the <a href=\"/privacy/\">privacy policy</a>."),
    ]
    body = hero("Market report · Quarterly", "Treasure Coast commercial real estate market report",
                "A short quarterly read on commercial property in Martin and St. Lucie counties: what’s leasing, what’s "
                "selling, and at what rents and prices. By email, free.",
                btn("Get the report", "#get", "light") + btn("Call KC", "tel:" + PHONE_TEL, "line", "hero"),
                photo=hero_photo("lyons-bridge"))
    body += section(latest)
    body += section(split("What’s in each edition", "Short, and every number sourced.", defs([
        ("Office", "Asking rents and space on the market along Federal Highway, Kanner Highway and in Port St. Lucie."),
        ("Industrial and flex", "Space available near I-95, and what’s leasing."),
        ("Retail", "Strip centers and storefronts: what’s open, what’s leasing, what’s being built."),
        ("Sales", "Recorded commercial sales from public records, by property type."),
        ("Land", "Commercial and development sites on the market in Martin and St. Lucie counties."),
        ("What to watch", "Zoning changes, road projects and large developments that will move values."),
    ]), photo="stuart-downtown"), "pale")
    body += section(split("Get the report", "Name and email are enough.", form), id_="get")
    body += section(split("Questions about the report", "", faq(faqs)), "pale")
    body += section(_related([("/investment-sales/", "Investment sales"), ("/tools/cap-rate-calculator/", "Cap rate calculator"),
                              ("/off-market/", "Off-market deal list"), ("/listings/", "Current Chapman listings")]))
    desc = ("A free quarterly commercial real estate market report for Martin and St. Lucie counties: office, "
            "industrial, retail, sales and land, with every number sourced. From KC Daniel, Daniel Commercial.")
    return page("/market-report/", "Treasure Coast Commercial Market Report | Daniel Commercial", desc, body,
                jsonld=[_faq_ld(faqs)])


# ---------------------------------------------------------------- investor tools (client-side, /assets/tools.js)
def _num(cid, label, unit="", value="", hint="", step="any", minv="0"):
    h = f'<p class="hint" id="{cid}-h">{hint}</p>' if hint else ""
    d = f' aria-describedby="{cid}-h"' if hint else ""
    u = f'<span class="unit" aria-hidden="true">{e(unit)}</span>' if unit else ""
    return (f'<div class="field"><label for="{cid}">{e(label)}</label><div class="num-in">{u}'
            f'<input id="{cid}" name="{cid}" type="number" inputmode="decimal" step="{step}" min="{minv}" '
            f'value="{value}"{d}></div>{h}</div>')


def _tool_ld(path, name, desc):
    return {"@context": "https://schema.org", "@type": "WebApplication", "name": name, "description": desc,
            "url": SITE_URL + path, "applicationCategory": "FinanceApplication", "operatingSystem": "Any",
            "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
            "provider": PROVIDER}


TOOL_NOTE = ("Estimates only, for comparing options. Not an appraisal, a broker price opinion, or financial, legal or "
             "tax advice. Nothing you type leaves your browser.")


def cap_rate_tool():
    calc = f"""<form class="calc" data-calc="cap" aria-labelledby="calc-h" novalidate>
  <h2 id="calc-h" class="visually-hidden">Cap rate calculator</h2>
  <div class="calc-in">
  <fieldset><legend>Income and expenses</legend><div class="fields">
    {_num("cr-rent", "Gross annual rent", "$", "120000", "All rent the leases call for in a year.")}
    {_num("cr-other", "Other annual income", "$", "0", "Parking, storage, signage. Optional.")}
    {_num("cr-vac", "Vacancy and credit loss", "%", "5", "Rent you expect to lose to empty space or late payers.", "0.1")}
    {_num("cr-exp", "Annual operating expenses", "$", "30000", "Taxes, insurance, repairs, management and utilities the owner pays. Not the mortgage.")}
  </div></fieldset>
  <fieldset><legend>Price</legend><div class="fields">
    {_num("cr-price", "Price", "$", "1400000", "Asking or offer price.")}
    {_num("cr-target", "Target cap rate", "%", "7", "To see what price a cap rate implies.", "0.05")}
  </div></fieldset>
  </div>
  <div class="calc-out" aria-live="polite">
    <dl>
      <div><dt>Effective gross income</dt><dd data-out="egi">–</dd></div>
      <div><dt>Net operating income</dt><dd data-out="noi">–</dd></div>
      <div class="big"><dt>Cap rate at this price</dt><dd data-out="cap">–</dd></div>
      <div><dt>Price at the target cap rate</dt><dd data-out="val">–</dd></div>
    </dl>
    <p class="form-status bad" data-out="msg"></p>
  </div>
  <noscript><p class="disclaimer">The calculator needs JavaScript. The formula is below.</p></noscript>
</form>"""
    how = split("How it’s worked out", "", defs([
        ("Effective gross income", "Gross rent plus other income, minus the vacancy and credit loss."),
        ("Net operating income", "Effective gross income minus operating expenses. Debt payments, depreciation and "
         "major capital work are left out."),
        ("Cap rate", "Net operating income divided by price."),
        ("Price at a cap rate", "Net operating income divided by the cap rate."),
    ]))
    limits = split("What a cap rate leaves out", "", '<p class="measure">Financing, how long the leases have left, '
                   'whether the tenants pay their share of expenses, and the condition of the roof and systems. Two '
                   'buildings at the same cap rate can be very different investments. KC can underwrite a specific '
                   'property with you.</p>' + btn("Talk to KC about a property", "/investment-sales/#ask", "line"))
    body = hero("Investor tools · Calculator", "Cap rate calculator",
                "Work out a property’s cap rate from its income, expenses and price, or the price a cap rate implies. "
                "It runs in your browser.",
                photo=hero_photo("calculator"))
    body += section(calc + f'<p class="disclaimer">{TOOL_NOTE}</p>')
    body += section(how, "pale") + section(limits)
    body += section(_related([(h, t) for h, t in TOOLS if h != "/tools/cap-rate-calculator/"] + [("/investment-sales/", "Investment sales")],
                             "More for investors"), "pale")
    body += '<script src="/assets/tools.js" defer></script>'
    desc = ("Free cap rate calculator for commercial property: net operating income, cap rate at a price, and the price "
            "a target cap rate implies. From Daniel Commercial, Stuart, FL.")
    return page("/tools/cap-rate-calculator/", "Cap Rate Calculator for Commercial Property | Daniel Commercial", desc,
                body, jsonld=[_tool_ld("/tools/cap-rate-calculator/", "Cap rate calculator", desc)])


def lease_cost_tool():
    calc = f"""<form class="calc" data-calc="lease" aria-labelledby="calc-h" novalidate>
  <h2 id="calc-h" class="visually-hidden">Lease cost calculator</h2>
  <div class="calc-in">
  <fieldset><legend>The space</legend><div class="fields">
    {_num("lc-sf", "Size", "SF", "2500", "Rentable square feet.")}
    {_num("lc-base", "Base rent", "$/SF/yr", "24", "The advertised rate.", "0.01")}
    {_num("lc-nnn", "NNN or CAM charges", "$/SF/yr", "8", "Your share of taxes, insurance and common-area costs. Enter 0 for a gross lease.", "0.01")}
  </div></fieldset>
  <fieldset><legend>The terms</legend><div class="fields">
    {_num("lc-term", "Term", "years", "5", "", "1", "1")}
    {_num("lc-esc", "Yearly increase on base rent", "%", "3", "", "0.1")}
    {_num("lc-free", "Free rent", "months", "0", "Months with no base rent at the start.", "1")}
  </div></fieldset>
  </div>
  <div class="calc-out" aria-live="polite">
    <dl>
      <div class="big"><dt>Monthly cost, year 1</dt><dd data-out="m1">–</dd></div>
      <div><dt>Cost per SF per year, year 1</dt><dd data-out="sf1">–</dd></div>
      <div><dt>Total over the term</dt><dd data-out="total">–</dd></div>
      <div><dt>Average per SF per year</dt><dd data-out="avg">–</dd></div>
    </dl>
    <p class="form-status bad" data-out="msg"></p>
  </div>
  <div class="calc-table" data-out="table"></div>
  <noscript><p class="disclaimer">The calculator needs JavaScript. The method is below.</p></noscript>
</form>"""
    how = split("How it’s worked out", "", defs([
        ("Base rent", "Size times the rate, increased each year by the percentage you enter."),
        ("NNN or CAM", "Held flat at today’s estimate. In practice it changes each year with taxes and insurance, so "
         "ask the landlord for the last two years’ actual charges."),
        ("Free rent", "Removes base rent for the first months. NNN or CAM is usually still owed, so it stays in."),
        ("Sales tax", f"None. Florida’s sales tax on commercial rent ended October 1, 2025. Source: {src('rent_tax')}."),
    ]))
    body = hero("Investor tools · Calculator", "Commercial lease cost calculator",
                "Put two spaces on the same footing. Enter the size, the rent, the NNN charges and the terms, and see "
                "what the lease costs per month, per year and over the term.",
                photo=hero_photo("floor-plan"))
    body += section(calc + f'<p class="disclaimer">{TOOL_NOTE}</p>')
    body += section(how, "pale")
    body += section(split("Comparing real spaces?", "", '<p class="measure">KC can help you compare spaces on '
                          'their full cost and talk through the options. How he’s paid is in writing before you sign.</p>'
                          + btn("How tenant representation works", "/tenant-representation/", "line")))
    body += section(_related([(h, t) for h, t in TOOLS if h != "/tools/lease-cost-calculator/"] +
                             [("/office-space-for-lease-stuart-fl/", "Office space for lease")], "More tools"), "pale")
    body += '<script src="/assets/tools.js" defer></script>'
    desc = ("Free commercial lease cost calculator: monthly and total cost of an office, retail or industrial lease "
            "with NNN charges, yearly increases and free rent. From Daniel Commercial, Stuart, FL.")
    return page("/tools/lease-cost-calculator/", "Commercial Lease Cost Calculator (NNN) | Daniel Commercial", desc,
                body, jsonld=[_tool_ld("/tools/lease-cost-calculator/", "Commercial lease cost calculator", desc)])


def off_market():
    form = lead_form("om", "Off-market list", "Tell KC what you buy",
                     contact_fields("om", email_required=True)
                     + _f("om-type", "property_type", "Property type", "select", options=TYPES)
                     + _f("om-county", "county", "County", "select", options=COUNTIES)
                     + _f("om-price", "price_range", "Price range", ph="e.g. $1M to $3M")
                     + _f("om-1031", "exchange_1031", "Is this a 1031 exchange?", "select", options=["No", "Yes", "Not sure"])
                     + _f("om-need", "message", "Anything else", "textarea", wide=True, opt=True,
                          ph="e.g. NNN retail with 5+ years left on the lease, or a building I can occupy")
                     + '<input type="hidden" name="role" value="Buyer or 1031 investor">',
                     "Add me to the list")
    faqs = [
        ("How often will I hear from KC?", "Only when something fits what you sent. There may be weeks with nothing."),
        ("Will I have to sign an NDA?", "Sometimes. Owners who sell privately often ask for one before they share "
         "the rent roll or the address."),
        ("Is there a fee to join?", "No."),
    ]
    body = hero("Investors · Off-market", "Off-market commercial property on the Treasure Coast",
                "Some owners won’t put a building on LoopNet: an estate that wants privacy, a partner buyout, a lender "
                "that wants it handled quietly. When one fits what you buy, KC calls you.",
                btn("Tell KC what you buy", "#join", "light") + btn("Call KC", "tel:" + PHONE_TEL, "line", "hero"),
                photo=hero_photo("manatee-pocket-sunrise"))
    body += section(split("How it works", "", steps([
        ("Send your criteria", "Type, area, price range, and whether it’s a 1031."),
        ("KC matches it", "When an owner wants a private sale, KC calls the buyers whose criteria fit."),
        ("NDA if asked", "Where the owner asks for one, you sign before you see the details."),
        ("You decide", "You get the numbers and the property, and make an offer or pass."),
    ]), photo="pasture"))
    body += section(split("Tell KC what you buy", "KC reads each one himself.", form), "pale", "join")
    body += section(split("Questions", "", faq(faqs)))
    body += section(_related([("/investment-sales/", "Investment sales"), ("/buy/", "Buying and 1031 exchanges"),
                              ("/market-report/", "Treasure Coast market report"), ("/listings/", "Listed property")]), "pale")
    desc = ("Join KC Daniel’s off-market list for commercial property in Martin and St. Lucie counties. Private "
            "sales, estates and quiet sales, matched to what you buy, under NDA where the owner asks.")
    return page("/off-market/", "Off-Market Commercial Property, Treasure Coast FL | Daniel Commercial", desc, body,
                jsonld=[_faq_ld(faqs)])


# ---------------------------------------------------------------- area pages (one real town each, no town-swap copy)
def _area_page(path, town, county, band, h1, lead, photo, rows, empty_note, places, rules, faqs, extra="", ph="", side=None):
    body = hero(band, h1, lead, btn("Talk to KC about " + town, "#ask", "light") + btn("Call KC", "tel:" + PHONE_TEL, "line", "hero"),
                photo=photo)
    body += section(split(f"Where the commercial property is in {town}", "", defs(places), photo=side))
    where = f"area-{town.lower().replace(' ', '-').replace('.', '')}"
    if rows:
        note = ('<p class="lnote">Listings are Chapman Commercial Real Estate’s, shown with each listing agent. Prices, '
                f'sizes and availability come from the listing and can change; confirm before relying on them. Last '
                f'checked {UPDATED}.</p>')
        body += section(f"<h2>Listed in {e(town)} now</h2>" + listing_grid(rows, where) + note, "pale", "available")
    else:
        body += section(f'<div class="empty"><h2>No Chapman listings in {e(town)} right now</h2><p>{empty_note}</p></div>',
                        "pale", "available")
    body += section(split("Zoning, permits and records", "Who you’ll deal with.", defs(rules)))
    if extra:
        body += section(extra, "pale")
    body += section(split(f"Questions about {town}", "", faq(faqs)), "" if extra else "pale")
    body += _ask_section(where, f"Buying, selling or leasing in {town}?", "Tell KC the property or what you need.",
                         _ask(where[5:7] + "a", f"{town} inquiry", "Tell KC what you need",
                              ["An owner", "A buyer or investor", "A tenant looking for space", "Other"], ph,
                              f'<input type="hidden" name="area" value="{e(town)}">'))
    others = [(h, f"Commercial real estate in {t}") for h, t in AREAS if h != path]
    body += section(_related(others + [("/listings/", "All Chapman listings")], "Nearby"))
    place = {"@context": "https://schema.org", "@type": "Place", "name": f"{town}, Florida",
             "containedInPlace": {"@type": "AdministrativeArea", "name": county}}
    svc = {"@context": "https://schema.org", "@type": "Service", "name": f"Commercial real estate brokerage in {town}, FL",
           "provider": PROVIDER, "areaServed": place, "url": SITE_URL + path}
    return body, [svc, _faq_ld(faqs)]


def area_stuart():
    rows = [x for x in LISTINGS if x["city"] == "Stuart"]
    places = [
        ("Federal Highway (US-1)", "Stuart’s main office and retail corridor, with financial and medical office "
         "buildings north and south of downtown."),
        ("Downtown", "Small office and retail around Osceola Street and Flagler Avenue by the St. Lucie River. KC’s "
         "office is on SW Albany Avenue."),
        ("Kanner Highway and Central Parkway", "Office condos, professional plazas and medical space southwest of downtown."),
        ("Indian Street and Willoughby Boulevard", "Flex and office condos, many owned by the businesses in them."),
        ("Near I-95", "The industrial parks around SW Enterprise Way and SW Ellipse Way: warehouses with offices "
         "and roll-up doors."),
    ]
    rules = [
        ("City or county?", "A Stuart mailing address doesn’t always mean the City of Stuart. Much of the 34994, "
         "34996 and 34997 area is unincorporated Martin County, where the county handles zoning and permits. KC "
         "checks which one before you rely on a use."),
        ("Downtown", "Downtown Stuart sits in the City of Stuart’s Community Redevelopment Area. Talk to the city "
         "early if you plan to change a building’s use."),
        ("Records", "Ownership, sales and assessed values are public through the Martin County Property Appraiser."),
    ]
    faqs = [
        ("Is Stuart the county seat?", "Yes. Stuart is the county seat of Martin County, so the courthouse and many "
         "county offices are here, along with the law firms and title companies around them."),
        ("What kind of commercial property is in Stuart?", "Mostly small and mid-size: office and medical office "
         "along US-1, retail along US-1 and Kanner, flex and warehouse near I-95, and waterfront and marine "
         "property along the St. Lucie River."),
        ("Does KC only work in Stuart?", "No. Martin and St. Lucie counties first, from Hobe Sound to Fort Pierce."),
    ]
    body, ld = _area_page(
        "/commercial-real-estate-stuart-fl/", "Stuart", "Martin County, FL", "Areas · Stuart · Martin County",
        "Commercial real estate in Stuart, FL",
        "KC’s office is in downtown Stuart, the county seat of Martin County. Office on Federal Highway, flex "
        "near I-95, retail on Kanner, and waterfront along the St. Lucie River: this is home turf.",
        hero_photo("stuart-downtown"),
        rows, "", places, rules, faqs, ph="e.g. 2,000 SF office on US-1, or selling a flex building near I-95",
        side="old-roosevelt-bridge")
    return page("/commercial-real-estate-stuart-fl/", "Commercial Real Estate in Stuart, FL | Daniel Commercial",
                "Commercial real estate in Stuart, FL: office on Federal Highway, flex and warehouse near I-95, retail "
                "and waterfront. Current Chapman listings and local help from KC Daniel, based downtown.", body, jsonld=ld)


def area_palm_city():
    rows = [x for x in LISTINGS if x["city"] == "Palm City"]
    places = [
        ("SW Martin Highway (SR 714)", "The road that ties Palm City to I-95 and Florida’s Turnpike, with "
         "industrial and flex buildings and contractors’ yards along it."),
        ("Martin Downs", "Neighborhood shopping centers, professional offices and medical space around SW Martin "
         "Downs Boulevard."),
        ("Old Palm City", "The older center of Palm City near the St. Lucie River, with small offices, shops "
         "and restaurants."),
    ]
    rules = [
        ("Martin County", "Palm City is unincorporated, so Martin County handles zoning and permits, not a city."),
        ("Old Palm City CRA", f"Old Palm City is one of Martin County’s six Community Redevelopment Areas, set up "
         f"in 2002. Source: {src('mc_cra')}."),
        ("Records", "Ownership, sales and assessed values are public through the Martin County Property Appraiser."),
    ]
    faqs = [
        ("Is Palm City part of Stuart?", "No. Palm City is an unincorporated community in Martin County, across the "
         "St. Lucie River from Stuart. Addresses can be close together and still fall under different rules."),
        ("What kind of commercial property is in Palm City?", "Neighborhood retail and office in Martin Downs, small "
         "commercial in Old Palm City, and industrial and flex along Martin Highway near I-95 and the Turnpike."),
        ("Does KC have Palm City listings?", "Yes. KC is leasing warehouse and office space at Heritage Square "
         "Industrial Park on SW Palm City School Ave. He also hears about space before it’s listed."),
    ]
    body, ld = _area_page(
        "/commercial-real-estate-palm-city-fl/", "Palm City", "Martin County, FL", "Areas · Palm City · Martin County",
        "Commercial real estate in Palm City, FL",
        "Across the St. Lucie River from KC’s Stuart office. Shopping centers and medical office in Martin Downs, "
        "small commercial in Old Palm City, and industrial and flex out along Martin Highway.",
        hero_photo("palm-city-canal"), rows, "KC can still find property here, including space that isn’t listed. Or see the "
        '<a href="/commercial-real-estate-stuart-fl/">Stuart listings</a> next door.',
        places, rules, faqs, ph="e.g. 4,000 SF flex with a yard near Martin Hwy")
    return page("/commercial-real-estate-palm-city-fl/", "Commercial Real Estate in Palm City, FL | Daniel Commercial",
                "Commercial real estate in Palm City, FL: Martin Downs retail and office, Old Palm City, and industrial "
                "and flex along Martin Highway near I-95 and the Turnpike. KC Daniel, Daniel Commercial.", body, jsonld=ld)


def area_jensen_beach():
    places = [
        ("US-1 between Stuart and Port St. Lucie", "Big-box and strip retail, restaurants and service businesses, "
         "including Treasure Coast Square mall."),
        ("Downtown Jensen Beach", "Small shops, restaurants and offices around Jensen Beach Boulevard near the "
         "Indian River Lagoon."),
        ("Indian River Drive", "The waterfront road along the lagoon: marinas, restaurants and mostly residential frontage."),
    ]
    rules = [
        ("Martin County", "Jensen Beach is unincorporated, so Martin County handles zoning and permits."),
        ("Jensen Beach CRA", f"Jensen Beach was one of Martin County’s first two Community Redevelopment Areas, set "
         f"up in 1999. Source: {src('mc_cra')}."),
        ("Records", "Ownership, sales and assessed values are public through the Martin County Property Appraiser."),
    ]
    faqs = [
        ("Is Jensen Beach its own city?", "No. It’s an unincorporated community in Martin County, north of Stuart, so "
         "the county’s zoning and permitting apply."),
        ("What kind of commercial property is in Jensen Beach?", "Mostly retail and restaurants: big-box and strip "
         "centers on US-1, small storefronts downtown, and marine businesses on the lagoon."),
        ("Does KC have Jensen Beach listings?", "Not at the moment. KC works Jensen Beach for owners, buyers and "
         "tenants, and hears about space before it’s listed."),
    ]
    body, ld = _area_page(
        "/commercial-real-estate-jensen-beach-fl/", "Jensen Beach", "Martin County, FL",
        "Areas · Jensen Beach · Martin County", "Commercial real estate in Jensen Beach, FL",
        "North of Stuart on the Indian River Lagoon. Retail along US-1, small storefronts and restaurants "
        "downtown, and marine businesses on the water.",
        hero_photo("jensen-causeway-sunrise"),
        [], "KC can still find property here, including space that isn’t listed. Or see the "
        '<a href="/commercial-real-estate-stuart-fl/">Stuart listings</a> just to the south.',
        places, rules, faqs, ph="e.g. restaurant space on US-1, or selling a storefront downtown",
        side="riverside-park")
    return page("/commercial-real-estate-jensen-beach-fl/", "Commercial Real Estate in Jensen Beach, FL | Daniel Commercial",
                "Commercial real estate in Jensen Beach, FL: retail on US-1, downtown storefronts and waterfront "
                "property on the Indian River Lagoon. Help from KC Daniel, Daniel Commercial, Stuart.", body, jsonld=ld)


def area_port_st_lucie():
    rows = [x for x in LISTINGS if x["city"] == "Port Saint Lucie"]
    places = [
        ("St. Lucie West", "Office, medical and flex around St. Lucie West Boulevard and NW University Boulevard, "
         "next to I-95 and Clover Park, where the New York Mets hold spring training."),
        ("Tradition", "The newer planned community west of I-95, with new flex, office and retail along Tradition "
         "Parkway and SW Tom Mackie Boulevard."),
        ("US-1", "The older retail and office corridor on the east side of the city."),
        ("Port St. Lucie and Gatlin boulevards", "Shopping centers and service retail serving the neighborhoods in between."),
    ]
    rules = [
        ("City of Port St. Lucie", "Inside city limits, the city’s planning and zoning department handles zoning and site plans."),
        ("St. Lucie County", "Outside the city, St. Lucie County handles zoning and permits."),
        ("Records", "Ownership, sales and assessed values are public through the St. Lucie County Property Appraiser."),
    ]
    faqs = [
        ("Is Port St. Lucie the largest city on the Treasure Coast?", "Yes. It’s the largest city in St. Lucie County "
         "and on the Treasure Coast."),
        ("Where is new commercial space being built?", "Much of it is west of I-95, in Tradition and around St. Lucie "
         "West. One current Chapman listing in Tradition was built in 2025."),
        ("Does KC work in Port St. Lucie from Stuart?", "Yes. It’s a short drive up US-1 or I-95, and Chapman lists "
         "property in Port St. Lucie."),
    ]
    body, ld = _area_page(
        "/commercial-real-estate-port-st-lucie-fl/", "Port St. Lucie", "St. Lucie County, FL",
        "Areas · Port St. Lucie · St. Lucie County", "Commercial real estate in Port St. Lucie, FL",
        "The largest city on the Treasure Coast. Office and medical in St. Lucie West, new flex and retail in "
        "Tradition, and older retail along US-1.",
        hero_photo("veterans-park"),
        rows, "", places, rules, faqs, ph="e.g. 3,000 SF flex in Tradition, or office near St. Lucie West Blvd")
    return page("/commercial-real-estate-port-st-lucie-fl/",
                "Commercial Real Estate in Port St. Lucie, FL | Daniel Commercial",
                "Commercial real estate in Port St. Lucie, FL: office and medical in St. Lucie West, new flex and retail in "
                "Tradition, retail on US-1. Current Chapman listings and help from KC Daniel.", body, jsonld=ld)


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
    "tenant-representation/index.html": ("/tenant-representation/", tenant_rep, True),
    "landlord-leasing/index.html": ("/landlord-leasing/", landlord_leasing, True),
    "investment-sales/index.html": ("/investment-sales/", investment_sales, True),
    "owner-users/index.html": ("/owner-users/", owner_users, True),
    "market-report/index.html": ("/market-report/", market_report, True),
    "tools/cap-rate-calculator/index.html": ("/tools/cap-rate-calculator/", cap_rate_tool, True),
    "tools/lease-cost-calculator/index.html": ("/tools/lease-cost-calculator/", lease_cost_tool, True),
    "off-market/index.html": ("/off-market/", off_market, True),
    "commercial-real-estate-stuart-fl/index.html": ("/commercial-real-estate-stuart-fl/", area_stuart, True),
    "commercial-real-estate-palm-city-fl/index.html": ("/commercial-real-estate-palm-city-fl/", area_palm_city, True),
    "commercial-real-estate-jensen-beach-fl/index.html": ("/commercial-real-estate-jensen-beach-fl/", area_jensen_beach, True),
    "commercial-real-estate-port-st-lucie-fl/index.html": ("/commercial-real-estate-port-st-lucie-fl/", area_port_st_lucie, True),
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
- KC Daniel, Broker Associate, BK3435557; Florida Auctioneer, AU3602. 2010 Florida State Bid Calling Champion; second-generation auctioneer; board member, Florida Auctioneers Association; former Special Magistrate; J.D., Nova Southeastern University; taught law at Indian River State College.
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
    for f in ("site.css", "site.js", "tools.js"):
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
