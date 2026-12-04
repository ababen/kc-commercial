#!/usr/bin/env python3
"""Build DanielCommercial.com into site/dist/.

Plain Python, no dependencies. Run:  python3 site/build.py
Brand: Version D "Coastal podium" (/brand/). Rules: plans/codex-buildout-plan.md.

- One template (`page`) carries the header, footer, forms script and metadata for every page.
- Content lives in the page functions below. Only verified facts go in; where content is missing,
  the block is left out or shows an honest empty state. No listings, testimonials, results or dates.
- Styles: assets/site.css. Behaviour: assets/site.js. Static files: static/ (copied to the site root).
"""
import html
import json
import pathlib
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
UPDATED = "December 4, 2026"

# Launch switch. True: robots.txt blocks all and every page is noindex. False: approved pages become
# indexable and are listed in the sitemap. Leave True until Alex gives the go-ahead (Phase 5).
NOINDEX = True
# Keep the "Draft · Do not advertise" banner on every page until Alex says to remove it.
DRAFT = True
# Absolute base URL for canonical, Open Graph and the sitemap. Change when DanielCommercial.com is live.
SITE_URL = "https://kc-commercial.vercel.app"

e = html.escape

NAV = [
    ("/sell/", "Sell"), ("/buy/", "Buy & Invest"), ("/lease/", "Lease"), ("/listings/", "Listings"), ("/auctions/", "Auctions"),
    ("/about/", "About KC"), ("/attorneys-lenders/", "For Attorneys & Lenders"), ("/contact/", "Contact"),
]

ORG = {
    "@context": "https://schema.org", "@type": "RealEstateAgent", "name": "Daniel Commercial",
    "url": SITE_URL + "/", "telephone": "+1-772-732-0206", "image": SITE_URL + "/kc-daniel.jpg",
    "address": {"@type": "PostalAddress", "streetAddress": STREET, "addressLocality": "Stuart",
                "addressRegion": "FL", "postalCode": "34994", "addressCountry": "US"},
    "parentOrganization": {"@type": "RealEstateAgent", "name": "Chapman Commercial Real Estate, Inc."},
    "employee": {"@type": "Person", "name": "KC Daniel", "jobTitle": "Broker Associate"},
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


def callout(title, text, button):
    return f"""<aside class="callout" aria-labelledby="callout-h"><div class="wrap">
  <div><h2 id="callout-h">{title}</h2><p>{text}</p></div>
  <div>{button}</div>
</div></aside>"""


PARTNER = callout("Attorneys, CPAs and lenders",
                  "Send KC the property and the deadline. Your client gets a written price range and one recommendation.",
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
  <label class="check" for="{p}-sms"><input type="checkbox" id="{p}-sms" name="sms_consent" value="yes"><span>Text me about this request. Optional, and not required to send this form. Msg &amp; data rates may apply. Reply STOP to opt out. <a href="/sms-terms/">SMS terms</a>.</span></label>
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


def contact_block(id_="price", title="Talk to KC", text="Attorneys, CPAs and lenders: send the property and the deadline.", form=None):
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


# Main photo of each listing as Chapman's LoopNet feed serves it (images1.loopnet.com/i2/<path>), shown at
# that address. A local file at static/listings/<loopnet id>.jpg wins over it; a broken image falls back to the panel.
LOOPNET_IMG = "https://images1.loopnet.com/i2/"
PHOTOS = {
    "17278331": "l729Dy6nqYVWTSa_w9DE6xucxDbEp1ToP2we8rWqwO4/115/office-property-for-lease-580-584-nw-university-blvd-port-saint-lucie-fl-34986.jpg",
    "29555557": "QRYDvr_jqzcAGCcBiO-bsmluRC6-xrh6BjvplR676RE/115/office-property-for-lease-759-sw-federal-hwy-stuart-fl-34994.jpg",
    "30366945": "gGOvIVdfyiGa1hwVgY9ZtI5lVx0_SfTN6U8SFMwJYQo/115/office-retail-property-for-lease-1605-nw-federal-hwy-stuart-fl-34994.jpg",
    "30850238": "SzZ4jORqJZB4yYHiW4aWtUpKMnRmd7TgQMzfwxPxwX8/115/industrial-property-for-sale-1150-bell-ave-fort-pierce-fl-34982.jpg",
    "30954785": "u3KbsO5Ti30Er6rUAH6YWa2HSPYx_cWq-QsY7tH8XQI/115/land-property-for-sale-755-w-midway-rd-fort-pierce-fl-34982.jpg",
    "34522178": "W1io6OESu4AW-DVZy0D6pTjztLxOW5BRAJxLIzDzPzI/115/industrial-property-for-lease-7766-sw-ellipse-way-stuart-fl-34997.jpg",
    "37220565": "SulDQ5CsK_eghlsdOV4lq9byoHw3zTpNnhlk6kn3vBE/115/office-property-for-lease-6550-6564-s-us-highway-1-port-saint-lucie-fl-34952.jpg",
    "39049854": "XWiHvepSU8OtK5-fCHreJ7cc68uZp3bT_zeH1OOreUg/115/specialty-property-for-sale-1001-s-kanner-hwy-stuart-fl-34994.jpg",
    "39049855": "sKjVXtYangNI_lo-qbtRSgcVusYkCd4PdOe6GcyXVq4/115/office-property-for-sale-3240-se-kanner-hwy-stuart-fl-34994.jpg",
    "40772926": "3aIoZEryKFc-ivXR_0M8WO72vb-0HelCPWZ8F1JfoHQ/115/flex-industrial-property-for-lease-205-coastal-ln-west-melbourne-fl-32904.png",
    "40803010": "1ND4V-q2zBY0Jdc_uXCJoSdUoX7C9A7Oh6AfqY2CpHg/115/flex-industrial-property-for-lease-3801-3815-oleander-ave-fort-pierce-fl-34982.png",
    "41364399": "m8AR2ypY6RyQE4-IKtue3jNV8rOSifvAjLJdBDGrbnQ/115/office-property-for-lease-11900-se-federal-hwy-hobe-sound-fl-33455.jpg",
    "41707784": "h84nC9NxzthWYx-ORn6iAe_TLypUL4Q-lWm08y55No0/115/industrial-property-for-lease-215-coastal-ln-west-melbourne-fl-32904.jpg",
    "41777421": "LiquqZ6m2h5KKn0c1yLw45nf5THx_piiRj6Z2QUnJvA/115/office-property-for-lease-610-628-se-central-pky-stuart-fl-34994.jpg",
    "4207720": "ja2cOI8b0gKlbbORDcRrpYtpXkeOfFZKsDT0P9p3jJ8/115/office-medical-property-for-lease-1111-se-federal-hwy-stuart-fl-34994.jpg",
    "42202805": "HCtIT2ImtD6udiEOYcat8VtD7RD5Rq97CcGLVLIYcPA/115/industrial-property-for-lease-857-sw-enterprise-way-stuart-fl-34997.jpg",
    "42204524": "r1QikYratlPu1wvhObRfhGjiLo6On_RVzlixk7EERdw/115/flex-property-for-lease-11950-sw-tom-mackie-blvd-port-saint-lucie-fl-34953.jpg",
    "42341191": "zDyhXjEZIKEAx3VmTSN28NT2_6-w06U9W_zf3JZzqY0/115/industrial-property-for-lease-1270-bell-ave-fort-pierce-fl-34982.jpg",
    "42529506": "I4FlXsLc0e0I5bMPPkbbHSFkFBRNpuJYaXWiJM8ydqY/115/office-property-for-lease-4816-se-railway-ave-stuart-fl-34997.png",
    "43027678": "94QUDmsPZ_QtN7Q3HJwiDWpHTs4BQpCOLbV0yUnvEL4/115/office-medical-property-for-sale-2602-2630-se-willoughby-blvd-stuart-fl-34994.png",
    "43284479": "K0FCXdOtgEwRYBAgTz9G3BnvzVg3fGXutNT_rVeUlIQ/115/flex-property-for-sale-1239-se-indian-st-stuart-fl-34997.jpg",
}


def listing_card(x, where="listings"):
    is_kc = x["agent"] == KC
    url = f'https://www.loopnet.com/Listing/{x["slug"]}/{x["id"]}/'
    photo_file = ROOT / "static" / "listings" / f'{x["id"]}.jpg'
    if photo_file.exists():
        ph = (f'<img src="/listings/{x["id"]}.jpg" alt="{e(x["street"])}, {e(x["city"])}" width="800" height="600" '
              'loading="lazy">')
    elif x["id"] in PHOTOS:
        ph = (f'<span class="lc-ph" aria-hidden="true">{e(x["kind"])}</span>'
              f'<img src="{LOOPNET_IMG}{PHOTOS[x["id"]]}" alt="{e(x["street"])}, {e(x["city"])}" width="800" '
              'height="600" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">')
    else:
        ph = f'<span class="lc-ph" aria-hidden="true">{e(x["kind"])}</span>'
    name = f'<p class="lc-name">{e(x["name"])}</p>' if x.get("name") else ""
    built = f' · Built {e(x["built"])}' if x["built"] else ""
    agent = ("KC Daniel, Broker Associate" if is_kc else e(x["agent"]))
    tag = '<span class="lc-tag">KC’s listing</span>' if is_kc else ""
    return f"""<li class="lc{' lc-kc' if is_kc else ''}" data-deal="{x['deal']}" data-kind="{e(x['kind'])}">
  <div class="lc-photo">{ph}{tag}</div>
  <div class="lc-body">
    <p class="lc-kind">{e(x['kind'])} for {x['deal']}</p>
    {name}<h3>{e(x['street'])}</h3>
    <p class="lc-city">{e(x['city'])}, FL {e(x['zip'])}</p>
    <p class="lc-price">{e(x['price'])}</p>
    <p class="lc-size">{e(x['size'])}{built}</p>
    <p class="lc-agent">Listing agent: {agent}<br>Listed by <a href="{CHAPMAN_URL}" rel="noopener">Chapman Commercial Real Estate</a></p>
    <p class="lc-links"><a href="{url}" rel="noopener" target="_blank" data-where="{where}">Full details on LoopNet</a></p>
  </div>
</li>"""


def listing_grid(rows, where="listings"):
    return '<ul class="lcards">' + "".join(listing_card(x, where) for x in rows) + "</ul>"


# ---------------------------------------------------------------- template
def page(path, title, description, body, partner=True, index=True, jsonld=None):
    cur = ' aria-current="page"'
    nav = "".join(f'<li><a href="{h}"{cur if h == path else ""}>{e(l)}</a></li>' for h, l in NAV)
    robots = '<meta name="robots" content="noindex, nofollow">\n' if (NOINDEX or not index) else ""
    draft = ('<div class="draft" role="note"><strong>Draft · Do not advertise.</strong> '
             'This site is a work in progress and is not approved for distribution.</div>\n') if DRAFT else ""
    org = dict(ORG, telephone="+1-" + PHONE.replace("(", "").replace(") ", "-"))
    ld = [org] + (jsonld or [])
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
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@700;800&family=Montserrat:wght@400;600;700&display=swap">
<link rel="stylesheet" href="/assets/site.css">
{ld_tags}<script defer src="/_vercel/insights/script.js"></script>
</head>
<body data-phone="{PHONE}" data-tel="{PHONE_TEL}">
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
        <li><a href="/auctions/">Auctions</a></li><li><a href="/distressed/">Lenders and receivers</a></li>
        <li><a href="/benefit-auctions/">Benefit auctions</a></li></ul></nav>
      <nav aria-label="About"><h2>Daniel Commercial</h2><ul>
        <li><a href="/about/">About KC</a></li><li><a href="/attorneys-lenders/">For Attorneys &amp; Lenders</a></li>
        <li><a href="/contact/">Contact</a></li><li><a href="/privacy/">Privacy</a></li><li><a href="/sms-terms/">SMS terms</a></li></ul></nav>
    </div>
    <div class="legal">
      <p>{LICENSE_HTML}</p>
      <p>Price ranges are broker opinions of value, not appraisals. KC Daniel holds a law degree; nothing on this site is legal or tax advice, and contacting KC does not create an attorney-client relationship.</p>
    </div>
  </div>
</footer>
<div class="mbar">{btn("Call KC", "tel:" + PHONE_TEL, "", "mobile-bar")}{btn("Get a price range", "/sell/#price", "line")}</div>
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

FOUR_LINES = [
    "We recommend the exit that fits your deadline, not the one that pays us best.",
    "If listing beats auction for you, we'll tell you, even when the auction pays us more.",
    "You see every offer, every term and every fee in writing before you decide.",
    "If the deal isn't right for you, we'll say so and walk away with you.",
]

TOWNS = ["Stuart", "Palm City", "Port Salerno", "Jensen Beach", "Hutchinson Island"]


def towns_block():
    t = "".join(f"<li>{e(x)}</li>" for x in TOWNS)
    return (f'<h2>Where KC works</h2><ul class="towns">{t}</ul>'
            '<p class="counties">Martin and St. Lucie counties first. Palm Beach, Broward and Miami-Dade when the '
            f'property calls for it. The office is on SW Albany Ave in downtown Stuart.</p>')


def home():
    body = hero(
        "Commercial real estate · Stuart, FL",
        "Attorneys and banks call KC.",
        "When Treasure Coast commercial property has to sell, they send their clients to KC Daniel. "
        "17+ years in, he can list it, or sell it on a date at auction.",
        btn("Get a written price range", "#price", "light") + btn("Call KC", "tel:" + PHONE_TEL, "line", "hero"),
        photo=(portrait(eager=True), " portrait"),
        extra='<p class="side">On your side of the table. Every time.</p>',
    )
    work = (
        '<h2>Property that comes with a problem</h2>'
        '<p class="lead muted" style="margin-top:18px">A deadline, an estate, a lender, a partner who wants out. '
        'These are the calls KC takes most.</p>'
        '<div class="quad">'
        '<div><h3>Property with a deadline</h3><p>Estates, lender-owned property and partner disputes. You get one '
        'recommendation, in writing, with the date it gets you to.</p></div>'
        '<div><h3>Land and development sites</h3><p>Acreage and development parcels in Martin and St. Lucie '
        'counties, sold to the builders and investors who use them.</p></div>'
        '<div><h3>Waterfront and marine</h3><p>Marinas, boatyards and waterfront commercial sites, from Stuart '
        'to Hutchinson Island.</p></div>'
        '<div><h3>Closing a business</h3><p>The building, the lease and the equipment handled together, with an '
        'auction for the contents.</p></div>'
        '</div>')
    calls = split(
        "Call KC about", "Any commercial property that has to be priced, sold, leased or bought.",
        defs([
            ('<a href="/sell/#price">What it’s worth</a>', "A price range in writing. A broker’s opinion of value, not an appraisal."),
            ('<a href="/sell/">Selling it</a>', "On the open market, or privately and under NDA where that fits."),
            ('<a href="/auctions/">Auctioning it</a>', "Sold on a date you pick, with terms published before the first bid."),
            ('<a href="/distressed/">Lenders and estates</a>', "REO, receivership, loan workouts, probate and trusts."),
            ('<a href="/lease/">Leasing it</a>', "Landlord and tenant representation."),
            ('<a href="/buy/">Buying</a>', "Including replacement property for a 1031 exchange."),
        ]))
    record = split("Earned at the auction podium and in the hearing room",
                   "A legal background means the terms get the same scrutiny as the price.",
                   defs([(e(k), e(v)) for k, v in RECORD]))
    how = split("How KC works for you", "", promises(FOUR_LINES))
    body += section(work) + section(calls, "pale") + section(record, "on-navy") + section(how) + section(towns_block(), "pale")
    kc = [x for x in LISTINGS if x["agent"] == KC]
    body += section(f'<div class="split"><div><h2>KC’s current listings</h2><p class="intro">Listed by KC through '
                    f'Chapman Commercial Real Estate. {len(LISTINGS)} Chapman listings in all are on the listings page.'
                    f'</p></div><div class="lc-more">{btn("See all listings", "/listings/")}</div></div>' + listing_grid(kc, "home"), "pale")
    body += contact_block()
    return page("/", "KC Daniel | Commercial Real Estate Broker & Auctioneer, Stuart FL | Daniel Commercial",
                "KC Daniel prices, sells, auctions and leases commercial property on the Treasure Coast. 2010 Florida "
                "State Bid Calling Champion, J.D., former Special Magistrate. Daniel Commercial at Chapman Commercial "
                "Real Estate, Stuart, FL.", body, partner=True)


def sell():
    body = hero(
        "Sell · Estates and trusts",
        "Selling commercial property in an estate or trust",
        "You’ve been handed a commercial building along with everything else in the estate. The heirs want a number, "
        "and you want it settled. KC gives you a price range and a recommendation in writing before you sign anything with him.",
        btn("Get a written price range", "#price", "light") + btn("Call KC", "tel:" + PHONE_TEL, "line", "hero"),
        photo=(picture("inlet-aerial", "Aerial view of a coastal inlet with boats and waterfront property", eager=True), ""),
    )
    exits = (
        '<h2>Four ways out</h2>'
        '<p class="lead muted" style="margin-top:18px">The same four apply when partners split or a lender sets a '
        'date. KC lays them side by side against your deadline.</p>'
        '<div class="quad">'
        '<div><h3>List it</h3><p>On the open market, or as a private sale handled discreetly and under NDA where '
        'appropriate.</p></div>'
        '<div><h3>Auction it</h3><p>Sold on a date you pick. The terms are published before the first bid, so the '
        'heirs see the same rules the buyers do.</p></div>'
        '<div><h3>Work it out</h3><p>When there’s a loan behind the property, a workout with the lender can come '
        'before any sale.</p></div>'
        '<div><h3>Lease it</h3><p>If the estate can hold the building, a tenant can carry it while the family '
        'decides.</p></div>'
        '</div>')
    one = split("One recommendation, in writing",
                "You’ll get one recommendation, with the date it gets you to. Then you decide.",
                promises(FOUR_LINES))
    qa = [
        ("Whose side are you on?", "Yours. If we represent you, our job is your best outcome on price, terms and "
         "timing, and we’ll put our recommendation in writing."),
        ("Is a price range an appraisal?", BPO + " If the estate needs a formal appraisal, the estate’s lawyer or CPA can "
         "order one from a licensed appraiser."),
        ("Can the sale stay private?", "Yes. Off-market and private sales are handled discreetly, under NDA where "
         "appropriate."),
        ("When does an auction make sense?", "When the property has to sell by a date, or when heirs or partners need "
         "a price everyone can see. If listing it works better for you, KC will say so."),
        ("Does my attorney stay involved?", "Yes. Your lawyer keeps the legal side. KC acts as the broker, and nothing he "
         "provides is legal or tax advice."),
    ]
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}
    body += section(exits) + section(one, "pale") + contact_block(
        title="Start with a price range", text="Send the address. KC’s office calls you back to talk it through.")
    body += section(split("Questions owners ask", "", faq(qa)))
    return page("/sell/", "Selling Commercial Property in an Estate or Trust, Stuart FL | Daniel Commercial",
                "Selling a commercial building in an estate, trust, partnership split or lender deadline on the Treasure "
                "Coast. List it, auction it, work it out or lease it. A written price range and one recommendation from KC Daniel.",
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
    body += section(f'<div class="split"><div><h2>Send your criteria</h2><p class="intro">KC reads every one '
                    f'and calls you about what fits. Or call {tel(where="criteria")}.</p></div><div>{form}</div></div>',
                    "pale", "criteria")
    return page("/buy/", "Buy Commercial Property & 1031 Replacement Property, Treasure Coast | Daniel Commercial",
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
    body += section(f'<div class="split"><div><h2>Ask about leasing</h2><p class="intro">Tell KC the space or what '
                    f'you need. Or call {tel(where="lease")}.</p></div><div>{form}</div></div>', "pale", "lease-form")
    return page("/lease/", "Commercial Space for Lease, Stuart & Martin County FL | Daniel Commercial",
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
        "Sold on a date you pick. The terms are published before the first bid, so every buyer reads the same rules.",
        btn("Talk to KC about an auction", "tel:" + PHONE_TEL, "light", "hero") + btn("Get a price range first", "/sell/#price", "line"),
    )
    fits = split("When an auction fits", "If listing it works better for you, KC will say so.", defs([
        ("An estate", "The heirs want it sold, and they want a price everyone can see."),
        ("A partnership split", "A set date and published terms take the argument out of the price."),
        ("A lender deadline", "The property has to be resolved by a date on the calendar."),
        ("A business closing", "The real estate is sold, and the equipment and contents go to auction with it."),
    ]))
    how = split("How it works", "From the first call to closing.", steps([
        ("Price range and recommendation", "KC prices the property and tells you in writing whether an auction or a "
         "listing fits your deadline."),
        ("Date and terms", "You pick the date. The terms of sale are agreed with you and published before marketing starts."),
        ("Marketing and previews", "Buyers see the property, the terms and the documents ahead of the sale."),
        ("Sale day", "KC calls the sale. The high bidder signs on the published terms and the sale moves to closing."),
    ]))
    who = split("Who calls the sale", "",
                '<p class="measure">KC Daniel is a second-generation auctioneer and the 2010 Florida State Bid Calling '
                'Champion. He sits on the board of the Florida Auctioneers Association.</p>'
                + btn("About KC", "/about/", "line"))
    upcoming = (f'<div class="split"><div><h2>Upcoming auctions</h2></div><div><div class="empty">'
                f'<h3 style="margin-bottom:10px">No auction is scheduled right now</h3>'
                f'<p>Leave your email and KC’s office will tell you when the next one is set.</p>{form}</div></div></div>')
    body += section(fits) + section(how, "on-navy") + section(who) + section(upcoming, "pale", "upcoming")
    return page("/auctions/", "Commercial Property Auction in Stuart, FL | KC Daniel, Daniel Commercial",
                "Sell commercial property at auction on a date you pick, with terms published before the first bid. "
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
        "KC Daniel leads Daniel Commercial, a team at Chapman Commercial Real Estate in Stuart. Owners, attorneys and "
        "lenders call him when a commercial property has to be priced, sold or leased.",
        btn("Call KC", "tel:" + PHONE_TEL, "light", "hero") + btn("Get a written price range", "/sell/#price", "line"),
        photo=(portrait(eager=True), " portrait"),
    )
    body += section(split("KC’s background", "", bio))
    body += section(split("The record", "", defs([(e(k), e(v)) for k, v in RECORD])), "on-navy")
    body += section(towns_block(), "pale")
    body += section(split("Licenses", "", f'<p class="measure">{LICENSE_HTML}</p>'
                          f'<p class="measure muted">Office: {e(ADDRESS)}.</p>'))
    person = {"@context": "https://schema.org", "@type": "Person", "name": "KC Daniel", "jobTitle": "Broker Associate",
              "worksFor": {"@type": "RealEstateAgent", "name": "Chapman Commercial Real Estate, Inc."},
              "alumniOf": "Nova Southeastern University", "telephone": "+1-772-732-0206",
              "award": "Florida State Bid Calling Champion, 2010"}
    return page("/about/", "About KC Daniel | Commercial Broker & Auctioneer, Stuart FL | Daniel Commercial",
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
        "When a client’s property has to sell by a date",
        "Send KC the property and the deadline. Your client gets a written price range and one recommendation: list "
        "it, auction it, work it out or lease it.",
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
        ("Your client gets it in writing", "A price range and one recommendation, with the date it gets them to."),
        ("The plan runs", "The property is listed, auctioned, worked out or leased, and you’re kept informed with "
         "your client’s consent."),
    ]))
    lunch = split("Lunch-and-learns", "",
                  '<p class="measure">KC can speak to your firm or bank team about selling commercial property in '
                  'estates, trusts and workouts. Call to set a date.</p>'
                  + btn("Call to book a lunch-and-learn", "tel:" + PHONE_TEL, "", "lunch-and-learn"))
    body += section(who) + section(process, "on-navy") + section(
        f'<div class="split"><div><h2>Refer a client</h2><p class="intro">The property and the '
        f'deadline are enough to start.</p></div><div>{referral_form()}</div></div>', "pale", "refer") + section(lunch)
    return page("/attorneys-lenders/", "For Attorneys, CPAs & Lenders | Commercial Property Referrals, Stuart FL | Daniel Commercial",
                "Estate and trust attorneys, CPAs, fiduciaries and lenders: send KC Daniel the property and the deadline. "
                "Your client gets a written price range and one recommendation.", body, partner=False)


def distressed():
    body = hero(
        "Lenders and receivers",
        "Lender-owned and receivership property",
        "You have a loan that isn’t performing and a date you need it resolved by. A sale, a workout and an auction "
        "each take a different amount of time. KC lays them side by side and puts his recommendation in writing.",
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
    return page("/distressed/", "REO, Receivership & Lender-Owned Commercial Property, Treasure Coast | Daniel Commercial",
                "For lenders, special servicers and receivers: REO, receivership sales and non-performing loan "
                "collateral on the Treasure Coast. A written recommendation from KC Daniel.", body)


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
            f'{UPDATED}. To ask about any of them, call {tel(where="listings")}.</p>')
    body += section(filt + f'<h2 id="sale-h">For sale</h2>' + listing_grid(sale), id_="sale")
    body += section(f'<h2>For lease</h2>' + listing_grid(lease) + note, "pale", "lease")
    body += callout("Don’t see the right one?", "Send KC what you need. He’ll call when something fits, "
                    "including property that isn’t on the market yet.", btn("Send your criteria", "/buy/#criteria", "light"))
    return page("/listings/", "Commercial Property for Sale & Lease, Stuart & Treasure Coast | Daniel Commercial",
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
    return page("/benefit-auctions/", "Benefit Auctioneer for Galas & Fundraisers, Treasure Coast | KC Daniel",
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


def privacy():
    prose = f"""<div class="prose">
<p class="muted">Last updated {UPDATED}.</p>
<p>This page explains what Daniel Commercial collects through this website and what happens to it. Daniel Commercial is a team at Chapman Commercial Real Estate, Inc.</p>
<h2>What the forms collect</h2>
<p>When you send a form, we receive what you type: your name, phone number, email address, the property address, your role (for example, owner or attorney), your message, and whether you asked to be texted. We also record which form you used, the page it was on and the time.</p>
<h2>Why</h2>
<p>To answer your request: to call or email you back, to prepare a price range if you asked for one, and to keep a record of the conversation.</p>
<h2>Where it goes</h2>
<p>Form submissions are stored in our customer relationship management system, GoHighLevel, which sends us a notification and keeps the record. We don’t sell your information.</p>
<h2>Text messages</h2>
<p>We text you only if you tick the box on a form. That box is optional, and you can send any form without it. See the <a href="/sms-terms/">SMS terms</a>. Reply STOP to any message to stop.</p>
<h2>Analytics</h2>
<p>We use Vercel Web Analytics to count page views and clicks, such as taps on the phone number. It does not use cookies and does not identify you.</p>
<h2>Asking us to delete your information</h2>
<p>Call {tel(where="privacy")} or write to Daniel Commercial, Chapman Commercial Real Estate, {e(ADDRESS)}, and we’ll delete what we hold about you, except where we must keep a record by law.</p>
</div>"""
    body = hero("Privacy", "Privacy", "What this website collects, why, and how to ask us to delete it.")
    body += section(prose)
    return page("/privacy/", "Privacy | Daniel Commercial", "How Daniel Commercial uses the information you send through this website.",
                body, partner=False)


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
<p>Mobile numbers and text consent are not shared with third parties for their marketing. See the <a href="/privacy/">privacy page</a>.</p>
</div>"""
    body = hero("SMS terms", "SMS terms", "The terms for text messages from Daniel Commercial.")
    body += section(prose)
    return page("/sms-terms/", "SMS Terms | Daniel Commercial", "Terms for text messages from Daniel Commercial updates.",
                body, partner=False)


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
}


AUCTION_PAGES = {"/auctions/", "/benefit-auctions/"}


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
    (DIST / "sitemap.txt").write_text("".join(SITE_URL + p + "\n" for p in listed))
    (DIST / "robots.txt").write_text("User-agent: *\nDisallow: /\n" if NOINDEX
                                     else "User-agent: *\nAllow: /\n\nSitemap: " + SITE_URL + "/sitemap.txt\n")
    print(f"Built {len(PAGES)} pages into {DIST}")


if __name__ == "__main__":
    main()
