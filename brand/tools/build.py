"""Build Daniel Commercial (Version D) document templates as .docx for upload to Google Docs."""
from docx import Document
from docx.shared import Pt, Inches, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

IMG = '/home/user/tpl/img/'
OUT = '/home/user/tpl/out/'
os.makedirs(OUT, exist_ok=True)
NAVY, DEEP, SKY, BLUE, GOLD, PALE, MUTED, LINE = '1B2540', '121A30', '8FB8EA', '2F66B3', 'F2B705', 'EEF2F7', '56607A', 'D5DCE8'
HEAD = 'Barlow Condensed'
BODY = 'Montserrat'
PHONE = '(772) 732-0206'
EMAIL = 'kc@danielcommercial.com'
WEB = 'DanielCommercial.com'
ADDR = '100 SW Albany Ave, Suite 300, Stuart, FL 34994'
LICENSE = ('Chapman Commercial Real Estate, Inc., licensed Florida real estate brokerage, CQ1067433. '
           'Daniel Commercial is a team at Chapman Commercial Real Estate. KC Daniel, Broker Associate, BK3435557.')


def rgb(h):
    return RGBColor.from_string(h)


def set_font(run, name, size=None, bold=None, color=None, caps=None, spacing=None, italic=None):
    run.font.name = name
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts'); rpr.insert(0, rf)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rf.set(qn(a), name)
    if size: run.font.size = Pt(size)
    if bold is not None: run.font.bold = bold
    if italic is not None: run.font.italic = italic
    if color: run.font.color.rgb = rgb(color)
    if caps: run.font.all_caps = True
    if spacing is not None:
        sp = OxmlElement('w:spacing'); sp.set(qn('w:val'), str(int(spacing * 20))); rpr.append(sp)
    return run


def shade(el, fill):
    """Shade a paragraph (pPr) or table cell (tcPr)."""
    if hasattr(el, '_tc'):
        pr = el._tc.get_or_add_tcPr()
    else:
        pr = el._p.get_or_add_pPr()
    s = OxmlElement('w:shd'); s.set(qn('w:val'), 'clear'); s.set(qn('w:color'), 'auto'); s.set(qn('w:fill'), fill)
    pr.append(s)


def border(par, side='top', color=GOLD, sz=18, space=4):
    pPr = par._p.get_or_add_pPr()
    b = pPr.find(qn('w:pBdr'))
    if b is None:
        b = OxmlElement('w:pBdr'); pPr.append(b)
    e = OxmlElement(f'w:{side}'); e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), str(sz)); e.set(qn('w:space'), str(space)); e.set(qn('w:color'), color)
    b.append(e)


def spacing(par, before=0, after=6, line=None):
    pf = par.paragraph_format
    pf.space_before = Pt(before); pf.space_after = Pt(after)
    if line: pf.line_spacing = line


class Doc:
    def __init__(self, header_strip=True, footer_label=''):
        self.d = Document()
        s = self.d.sections[0]
        s.page_width, s.page_height = Inches(8.5), Inches(11)
        s.left_margin = s.right_margin = Inches(0.75)
        s.top_margin = Inches(0.9); s.bottom_margin = Inches(0.8)
        s.header_distance = Inches(0.35); s.footer_distance = Inches(0.35)
        st = self.d.styles['Normal']
        st.font.name = BODY; st.font.size = Pt(10); st.font.color.rgb = rgb(DEEP)
        st.element.rPr.rFonts.set(qn('w:ascii'), BODY); st.element.rPr.rFonts.set(qn('w:hAnsi'), BODY)
        st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = 1.25
        for lvl, size, col in ((1, 26, NAVY), (2, 16, NAVY), (3, 12, BLUE)):
            h = self.d.styles[f'Heading {lvl}']
            h.font.name = HEAD if lvl < 3 else BODY
            rf = h.element.rPr.rFonts
            for a in list(rf.attrib):
                if 'Theme' in a: del rf.attrib[a]
            for a in ('w:ascii', 'w:hAnsi', 'w:cs'): rf.set(qn(a), h.font.name)
            h.font.size = Pt(size); h.font.bold = True; h.font.color.rgb = rgb(col); h.font.all_caps = True
            h.paragraph_format.space_before = Pt(18 if lvl == 1 else 12); h.paragraph_format.space_after = Pt(6)
            h.paragraph_format.keep_with_next = True
        self.sec = s
        self._header(header_strip)
        self._footer(footer_label)

    def _header(self, strip):
        hdr = self.sec.header
        p = hdr.paragraphs[0]
        if strip:
            p.add_run().add_picture(IMG + 'header-strip.png', width=Inches(7.0))
        else:
            t = hdr.add_table(1, 2, Inches(7.0))
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            c0, c1 = t.rows[0].cells
            c0.width = Inches(3.6); c1.width = Inches(3.4)
            c0.paragraphs[0].add_run().add_picture(IMG + 'letterhead-logo.png', width=Inches(3.1))
            for i, line in enumerate(['KC Daniel, J.D.', 'Broker Associate · Auctioneer', PHONE, EMAIL, ADDR]):
                q = c1.paragraphs[0] if i == 0 else c1.add_paragraph()
                q.alignment = WD_ALIGN_PARAGRAPH.RIGHT; spacing(q, 0, 0, 1.0)
                set_font(q.add_run(line), BODY, 8.5 if i else 9.5, bold=(i == 0), color=NAVY if i == 0 else MUTED)
            hdr._element.remove(p._p)

    def _footer(self, label):
        f = self.sec.footer
        p = f.paragraphs[0]
        border(p, 'top', GOLD, 18, 6); spacing(p, 0, 0, 1.1)
        set_font(p.add_run(LICENSE + '  '), BODY, 7, color=MUTED)
        if label:
            set_font(p.add_run(label + '  ·  '), BODY, 7, bold=True, color=NAVY)
        set_font(p.add_run('Page '), BODY, 7, bold=True, color=NAVY)
        r = p.add_run(); set_font(r, BODY, 7, bold=True, color=NAVY)
        for t, txt in (('begin', None), (None, 'PAGE'), ('end', None)):
            if t:
                fc = OxmlElement('w:fldChar'); fc.set(qn('w:fldCharType'), t); r._r.append(fc)
            else:
                it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = txt; r._r.append(it)

    # ---- content helpers
    def img(self, f, w=7.0, after=0):
        p = self._new_par(); spacing(p, 0, after, 1.0)
        p.add_run().add_picture(IMG + f, width=Inches(w))
        return p

    def band(self, f, w=None):
        from PIL import Image
        im = Image.open(IMG + f)
        h_in = 0.42
        p = self._new_par(); spacing(p, 6, 8, 1.0)
        p.add_run().add_picture(IMG + f, height=Inches(h_in))
        return p

    def band_text(self, text):
        """Editable band: gold-shaded paragraph (square end in Docs)."""
        p = self._new_par(); shade(p, GOLD); spacing(p, 6, 8, 1.0)
        p.paragraph_format.right_indent = Inches(3.2)
        set_font(p.add_run(' ' + text.upper() + ' '), HEAD, 14, bold=True, color=DEEP, spacing=0.8)
        return p

    def display(self, text, size=44, color=NAVY, after=4):
        p = self._new_par(); spacing(p, 4, after, 0.92)
        set_font(p.add_run(text.upper()), HEAD, size, bold=True, color=color)
        return p

    def kicker(self, text, color=BLUE, after=4):
        p = self._new_par(); spacing(p, 8, after, 1.0)
        set_font(p.add_run(text.upper()), BODY, 8, bold=True, color=color, spacing=1.6)
        return p

    def h1(self, t):
        h = self.d.add_heading(t, 1)
        if getattr(self, '_pb', False): h.paragraph_format.page_break_before = True; self._pb = False
        return h

    def h2(self, t):
        h = self.d.add_heading(t, 2)
        if getattr(self, '_pb', False): h.paragraph_format.page_break_before = True; self._pb = False
        return h

    def p(self, text='', size=10, color=DEEP, bold=False, italic=False, after=6, align=None):
        p = self._new_par(); spacing(p, 0, after)
        if align: p.alignment = align
        # simple **bold** support
        parts = text.split('**')
        for i, part in enumerate(parts):
            if part:
                set_font(p.add_run(part), BODY, size, bold=(bold or i % 2 == 1), color=color, italic=italic)
        return p

    def bullets(self, items, size=10):
        for it in items:
            p = self._new_par(style='List Bullet'); spacing(p, 0, 3)
            parts = it.split('**')
            for i, part in enumerate(parts):
                if part: set_font(p.add_run(part), BODY, size, bold=(i % 2 == 1))

    def price(self, text, label=None):
        if label: self.kicker(label, after=0)
        p = self._new_par(); spacing(p, 0, 4, 0.95)
        set_font(p.add_run(text), HEAD, 34, bold=True, color=NAVY)

    def table(self, header, rows, widths=None, num_cols=(), stripe=True, size=9, head=True):
        cols = len(header) if header else len(rows[0])
        t = self.d.add_table(rows=0, cols=cols)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        tblPr = t._tbl.tblPr
        bd = OxmlElement('w:tblBorders')
        for side in ('top', 'bottom', 'insideH'):
            e = OxmlElement(f'w:{side}'); e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), '4'); e.set(qn('w:color'), LINE); bd.append(e)
        for side in ('left', 'right', 'insideV'):
            e = OxmlElement(f'w:{side}'); e.set(qn('w:val'), 'nil'); bd.append(e)
        tblPr.append(bd)
        if header and head:
            cells = t.add_row().cells
            for i, h in enumerate(header):
                shade(cells[i], NAVY)
                q = cells[i].paragraphs[0]; spacing(q, 2, 2, 1.0)
                if i in num_cols: q.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                set_font(q.add_run(h.upper()), BODY, 7.5, bold=True, color='FFFFFF', spacing=0.8)
        for r_i, row in enumerate(rows):
            cells = t.add_row().cells
            for i, v in enumerate(row):
                if stripe and r_i % 2 == 1: shade(cells[i], PALE)
                q = cells[i].paragraphs[0]; spacing(q, 2, 2, 1.1)
                if i in num_cols: q.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                bold = False
                if isinstance(v, tuple): v, bold = v
                set_font(q.add_run(str(v)), BODY, size, bold=bold, color=DEEP)
        if widths:
            t.autofit = False
            lay = OxmlElement('w:tblLayout'); lay.set(qn('w:type'), 'fixed'); tblPr.append(lay)
            grid = t._tbl.tblGrid
            for i, gc in enumerate(grid.findall(qn('w:gridCol'))):
                gc.set(qn('w:w'), str(int(widths[i] * 1440)))
            for row in t.rows:
                for i, w in enumerate(widths):
                    row.cells[i].width = Inches(w)
        self._new_par().paragraph_format.space_after = Pt(2)
        return t

    def kv(self, pairs, widths=(2.3, 4.7)):
        return self.table(None, [((k, True), v) for k, v in pairs], widths=widths, head=False)

    def source(self, text='Source: [source, date]'):
        self.p(text, size=7.5, color=MUTED, italic=True, after=10)

    def note(self, text):
        p = self._new_par(); shade(p, PALE); spacing(p, 4, 8, 1.2)
        border(p, 'left', GOLD, 36, 8)
        set_font(p.add_run(text), BODY, 8.5, color=DEEP, italic=True)

    def pagebreak(self):
        self._pb = True

    def _new_par(self, *a, **k):
        p = self.d.add_paragraph(*a, **k)
        if getattr(self, '_pb', False):
            p.paragraph_format.page_break_before = True; self._pb = False
        return p

    def contact_block(self):
        self.kicker('Contact', after=2)
        p = self._new_par(); spacing(p, 0, 0, 1.1)
        set_font(p.add_run('KC DANIEL, J.D.'), HEAD, 18, bold=True, color=NAVY)
        self.p('Broker Associate · Auctioneer · 2010 Florida State Bid Calling Champion', size=9, color=MUTED, after=2)
        p = self._new_par(); spacing(p, 0, 2, 1.0)
        set_font(p.add_run(PHONE), HEAD, 22, bold=True, color=NAVY)
        self.p(f'{EMAIL} · {WEB}', size=9, after=2)
        self.p(ADDR, size=9, after=8)

    def save(self, name):
        self.d.save(OUT + name)
        return OUT + name


def cover(doc, photo, band_img, title, subtitle, meta_rows):
    doc.sec.different_first_page_header_footer = True
    fp = doc.sec.first_page_footer.paragraphs[0]
    border(fp, 'top', GOLD, 18, 6); set_font(fp.add_run(LICENSE), BODY, 7, color=MUTED)
    doc.img(photo, 7.0, after=0)
    doc.band(band_img)
    doc.display(title, 46)
    doc.p(subtitle, size=12, color=BLUE, bold=True, after=14)
    doc.table(None, meta_rows, widths=(2.2, 4.8), head=False, size=10)


# =================================================================== templates
def letterhead():
    d = Doc(header_strip=False, footer_label='')
    d.p('[Month Day, Year]', after=14)
    for l in ['[Recipient name]', '[Title]', '[Company or firm]', '[Street address]', '[City, FL ZIP]']:
        d.p(l, after=0)
    d.p('', after=8)
    d.p('**Re: [Property address or matter], [Parcel ID]**', after=10)
    d.p('Dear [Mr./Ms. Last name],', after=8)
    d.p('[Opening. One or two sentences on why you are writing and what you need from the reader.]')
    d.p('[Body. Lead with the facts and the numbers: acreage, square feet, price, dates. Keep each paragraph to one point.]')
    d.p('[Close. State the one next step, who does it and by when.]', after=14)
    d.p('Sincerely,', after=30)
    p = d.d.add_paragraph(); spacing(p, 0, 0, 1.0); set_font(p.add_run('KC DANIEL, J.D.'), HEAD, 16, bold=True, color=NAVY)
    d.p('Broker Associate, Daniel Commercial', size=9, after=0)
    d.p('Chapman Commercial Real Estate', size=9, color=BLUE, bold=True, after=0)
    d.p(f'{PHONE} · {EMAIL}', size=9, after=14)
    d.p('Enclosures: [list]', size=8.5, color=MUTED, after=0)
    d.p('cc: [name]', size=8.5, color=MUTED)
    return d.save('Daniel Commercial - Letterhead.docx')


def offering_memorandum():
    d = Doc(footer_label='Confidential offering memorandum')
    cover(d, 'cover-marina.jpg', 'band-om.png', '[Property name]', '[Street address], [City], Florida [ZIP] · [County] County',
          [(('Offering', True), '[Fee simple sale / Sale-leaseback / Ground lease]'), (('Asking price', True), '[$0,000,000] or Unpriced, call for offers'),
           (('Land', True), '[0.00] acres ([000,000] SF)'), (('Building', True), '[00,000] SF, built [year]'),
           (('Zoning / future land use', True), '[Zoning] / [FLU]'), (('Offers due', True), '[Day, Month DD, YYYY at 5:00 PM ET]')])
    d.contact_block()
    d.pagebreak()

    d.h1('Confidentiality and disclaimer')
    d.p('This Confidential Offering Memorandum ("Memorandum") was prepared by Daniel Commercial, a team at Chapman Commercial Real Estate, Inc. ("Broker"), for the sole purpose of providing information to prospective purchasers of [Property name] (the "Property"). It does not purport to be all-inclusive or to contain all the information a prospective purchaser may desire.')
    d.p('The information in this Memorandum was obtained from sources believed to be reliable, but neither the Owner nor Broker has verified it, and neither makes any representation or warranty, express or implied, as to its accuracy or completeness. Square footage, acreage, income, expenses, zoning and other figures are approximate. Projections are estimates only. Prospective purchasers must conduct their own independent investigation and due diligence and rely only on their own findings and their legal, tax and financial advisors.')
    d.p('By accepting this Memorandum, the recipient agrees to keep its contents confidential, not to copy or distribute it without the written consent of Broker, and not to contact the Owner, tenants or property staff directly. The Owner reserves the right to reject any or all offers and to end discussions at any time without notice. No contract exists until a purchase agreement is fully executed and delivered.')
    d.note('[Have Chapman confirm this disclaimer before first use.]')
    d.h2('Contents')
    for i, s in enumerate(['Executive summary', 'Property overview', 'Location', 'Financial analysis', 'Market and sale comparables', 'About Daniel Commercial', 'Offer instructions'], 1):
        d.p(f'{i:02d}   {s}', size=11, after=3)
    d.pagebreak()

    d.kicker('01')
    d.h1('Executive summary')
    d.p('[Two or three sentences. What it is, where it is, why it is for sale now and who should buy it: owner-user, investor, builder or developer.]')
    d.h2('Investment highlights')
    d.bullets(['**[Location].** [Frontage, traffic count, access, distance to I-95 / Turnpike / US-1]',
               '**[Income or upside].** [In-place NOI, below-market rents, lease-up, value-add]',
               '**[Entitlements].** [Zoning, approvals in hand, density or intensity allowed]',
               '**[Scarcity].** [Why few comparable sites or buildings exist in the submarket]',
               '**[Price].** [Price per SF or per acre against recent sales]'])
    d.h2('Offering summary')
    d.table(['Item', 'Detail'], [['Asking price', '[$0,000,000]'], ['Price per SF / per acre', '[$000]'], ['Net operating income', '[$000,000]'],
                                 ['Cap rate', '[0.00%]'], ['Occupancy', '[00%]'], ['Tenancy', '[Single / Multi], [WALT] years'], ['Ownership', '[Fee simple]']],
            widths=(2.6, 4.4))
    d.pagebreak()

    d.kicker('02')
    d.h1('Property overview')
    d.img('photo-docks.jpg', 7.0, after=4)
    d.source('Photo: [credit and date]')
    d.table(['Property detail', ''], [
        ['Address', '[Street], [City], FL [ZIP]'], ['Parcel ID(s)', '[00-00-00-000-000-00000-0]'], ['County', '[Martin / St. Lucie / Palm Beach]'],
        ['Land area', '[0.00] acres ([000,000] SF)'], ['Building area', '[00,000] SF gross · [00,000] SF rentable'], ['Year built / renovated', '[YYYY] / [YYYY]'],
        ['Construction', '[CBS / steel / tilt-wall]'], ['Clear height · doors', '[00] ft · [0] dock-high, [0] grade-level'], ['Parking', '[000] spaces ([0.0] per 1,000 SF)'],
        ['Zoning · future land use', '[Zoning] · [FLU]'], ['Utilities', 'Water: [provider] · Sewer: [provider] · Power: FPL'],
        ['Flood zone', '[X / AE] (FEMA panel [number], [date])'], ['Frontage · access', '[000] ft on [road] · [curb cuts, signals]'],
        ['Traffic count', '[00,000] AADT on [road] (FDOT [year])'], ['Taxes', '[$00,000] ([year])']], widths=(2.4, 4.6), head=True)
    d.source('Sources: [County] Property Appraiser, [County] zoning map, FEMA, FDOT. Verify before relying.')
    d.pagebreak()

    d.kicker('03')
    d.h1('Location')
    d.img('photo-inlet.jpg', 7.0, after=4)
    d.source('[Aerial with the parcel outlined in gold. Replace this sample.]')
    d.p('[Paragraph on the submarket: who is nearby, what has traded or been built recently, what is planned.]')
    d.h2('Demographics')
    d.table(['', '1 mile', '3 miles', '5 miles'], [['Population', '[0,000]', '[00,000]', '[000,000]'], ['Households', '[0,000]', '[00,000]', '[00,000]'],
                                                    ['Median household income', '[$00,000]', '[$00,000]', '[$00,000]'], ['Daytime employees', '[0,000]', '[00,000]', '[00,000]']],
            widths=(2.8, 1.4, 1.4, 1.4), num_cols=(1, 2, 3))
    d.source('Source: [provider, year]')
    d.h2('Nearby')
    d.bullets(['[Anchor or employer], [0.0] miles', '[Highway interchange], [0.0] miles', '[Hospital / airport / downtown], [0.0] miles'])
    d.pagebreak()

    d.kicker('04')
    d.h1('Financial analysis')
    d.h2('Rent roll')
    d.table(['Suite', 'Tenant', 'SF', 'Lease end', 'Rent / SF', 'Annual rent'],
            [['[100]', '[Tenant]', '[0,000]', '[MM/YYYY]', '[$00.00]', '[$000,000]'], ['[200]', '[Tenant]', '[0,000]', '[MM/YYYY]', '[$00.00]', '[$000,000]'],
             ['[300]', '[Vacant]', '[0,000]', '', '[$00.00] mkt', '[$0]'], [('Total', True), '', ('[00,000]', True), '', '', ('[$000,000]', True)]],
            widths=(0.7, 1.9, 0.9, 1.1, 1.1, 1.3), num_cols=(2, 4, 5))
    d.h2('Operating statement')
    d.table(['', 'In place', 'Pro forma'], [['Base rent', '[$000,000]', '[$000,000]'], ['Expense reimbursements', '[$00,000]', '[$00,000]'],
                                            ['Less vacancy and credit loss ([0]%)', '([$00,000])', '([$00,000])'], [('Effective gross income', True), ('[$000,000]', True), ('[$000,000]', True)],
                                            ['Real estate taxes', '[$00,000]', '[$00,000]'], ['Insurance', '[$00,000]', '[$00,000]'], ['Common area maintenance', '[$00,000]', '[$00,000]'],
                                            ['Management ([0]%)', '[$00,000]', '[$00,000]'], ['Reserves', '[$0,000]', '[$0,000]'], [('Total expenses', True), ('[$000,000]', True), ('[$000,000]', True)],
                                            [('Net operating income', True), ('[$000,000]', True), ('[$000,000]', True)]],
            widths=(3.6, 1.7, 1.7), num_cols=(1, 2))
    d.h2('Pricing')
    d.table(['Price', 'Cap rate (in place)', 'Cap rate (pro forma)', 'Price / SF'], [['[$0,000,000]', '[0.00%]', '[0.00%]', '[$000]']], widths=(1.75,) * 4, num_cols=(0, 1, 2, 3))
    d.note('For land or redevelopment, replace this page with Development potential: allowed density or intensity, approvals, utilities, site work and a simple residual land value.')
    d.pagebreak()

    d.kicker('05')
    d.h1('Market and sale comparables')
    d.p('[Short read on the submarket: vacancy, asking rents, recent trades, new supply.]')
    d.table(['#', 'Property', 'Sale date', 'Size', 'Price', '$/SF or $/ac', 'Cap'],
            [['1', '[Address, city]', '[MM/YY]', '[0,000 SF]', '[$0.0M]', '[$000]', '[0.0%]'], ['2', '[Address, city]', '[MM/YY]', '[0,000 SF]', '[$0.0M]', '[$000]', '[0.0%]'],
             ['3', '[Address, city]', '[MM/YY]', '[0,000 SF]', '[$0.0M]', '[$000]', '[0.0%]'], ['4', '[Address, city]', '[MM/YY]', '[0,000 SF]', '[$0.0M]', '[$000]', '[0.0%]'],
             [('S', True), ('Subject', True), '', '[0,000 SF]', ('[$0.0M]', True), ('[$000]', True), '[0.0%]']],
            widths=(0.35, 2.15, 0.8, 0.95, 0.9, 1.0, 0.65), num_cols=(3, 4, 5, 6), size=8.5)
    d.source('Sources: [County] Property Appraiser deed records, [CoStar / LoopNet / MLS], broker interviews. Verify before relying.')
    d.pagebreak()

    d.kicker('06')
    d.h1('About Daniel Commercial')
    d.p('Daniel Commercial is KC Daniel’s team at Chapman Commercial Real Estate in Stuart. Attorneys, trust officers, lenders and owners call KC when Treasure Coast commercial property has to sell, whether through a negotiated listing, a sealed-bid process or a live auction.')
    d.bullets(['2010 Florida State Bid Calling Champion and second-generation auctioneer', 'Juris Doctor', 'Broker Associate, Chapman Commercial Real Estate, Inc.',
               '[Years] years selling commercial land, buildings and businesses in Martin, St. Lucie and Palm Beach counties'])
    d.contact_block()
    d.pagebreak()

    d.kicker('07')
    d.h1('Offer instructions')
    d.kv([('Offers due', '[Day, Month DD, YYYY at 5:00 PM ET]'), ('Submit to', f'KC Daniel · {EMAIL}'), ('Format', 'Non-binding letter of intent (template available)'),
          ('Include', 'Price, earnest money, due diligence period, closing date, financing, buyer’s experience and proof of funds'),
          ('Tours', 'By appointment only through Broker. Do not contact tenants or staff.')])
    d.p('The Owner may accept, counter or reject any offer, and may sell the Property before the offer date.', size=9, color=MUTED)
    return d.save('Daniel Commercial - Offering Memorandum.docx')


def bov():
    d = Doc(footer_label='Broker opinion of value')
    cover(d, 'cover-office.jpg', 'band-bov.png', '[Property name]', '[Street address], [City], Florida · Prepared for [client name]',
          [(('Prepared for', True), '[Client], [firm]'), (('Purpose', True), '[Listing price / estate / trust / lender workout / dissolution]'),
           (('Effective date', True), '[Month DD, YYYY]'), (('Opinion of value', True), '[$0,000,000] to [$0,000,000]')])
    d.note('This is a broker opinion of value, not an appraisal. It may not be used as an appraisal or as the basis for a mortgage loan decision. See Assumptions and limiting conditions.')
    d.contact_block()
    d.pagebreak()

    d.p('', after=6)
    d.p('[Month DD, YYYY]', after=10)
    d.p('[Client name]\n[Firm]\n[Address]', after=10)
    d.p('**Re: Broker opinion of value, [Property address], [Parcel ID]**', after=8)
    d.p('Dear [Name],')
    d.p('As you asked, I have reviewed [the property] and the market around it. In my opinion, the most probable sale price in today’s market, with [00] to [00] days of competent marketing, is **[$0,000,000] to [$0,000,000]**, with a most likely price of **[$0,000,000]**.')
    d.p('The basis for that opinion follows. I would be glad to walk you through it.', after=14)
    d.p('Sincerely,', after=24)
    p = d.d.add_paragraph(); set_font(p.add_run('KC DANIEL, J.D.'), HEAD, 16, bold=True, color=NAVY); spacing(p, 0, 0)
    d.p('Broker Associate, Daniel Commercial · Chapman Commercial Real Estate', size=9)
    d.pagebreak()

    d.kicker('01'); d.h1('Value summary')
    d.table(['Low', 'Most likely', 'High'], [[('[$0,000,000]', True), ('[$0,000,000]', True), ('[$0,000,000]', True)], ['[$000] / SF', '[$000] / SF', '[$000] / SF']],
            widths=(2.33, 2.34, 2.33), num_cols=())
    d.h2('What drives the range')
    d.bullets(['**Up:** [what pushes value toward the high end]', '**Down:** [what pulls it toward the low end]', '**Unknowns:** [title, environmental, permits, leases not yet seen]'])
    d.h2('Recommended way to sell')
    d.table(['Method', 'Expected price', 'Time to close', 'Fits when'],
            [['Negotiated listing', '[$0.0M]', '[000] days', '[No deadline; owner wants top dollar]'], ['Sealed-bid / call for offers', '[$0.0M]', '[00] days', '[Several likely buyers; owner wants a date]'],
             ['Live or online auction', '[$0.0M]', '[00] days', '[Hard deadline: estate, lender, court, partnership exit]']],
            widths=(1.8, 1.2, 1.1, 2.9), size=8.5)
    d.p('**Recommendation:** [method], listed at [$0,000,000], because [reason].')
    d.pagebreak()

    d.kicker('02'); d.h1('Subject property')
    d.table(['Property detail', ''], [['Address', '[Street], [City], FL [ZIP]'], ['Parcel ID(s)', '[ID]'], ['Owner of record', '[Name / entity]'],
                                      ['Land', '[0.00] acres'], ['Building', '[00,000] SF, built [YYYY]'], ['Zoning · FLU', '[Zoning] · [FLU]'],
                                      ['Current use · occupancy', '[Use] · [00%]'], ['Condition', '[Good / Fair / Needs work: list]'], ['Assessed value', '[$0,000,000] ([year])'],
                                      ['Last sale', '[MM/YYYY], [$0,000,000], [deed type]']], widths=(2.4, 4.6))
    d.source('Sources: [County] Property Appraiser, site visit [date], owner documents.')
    d.kicker('03'); d.h1('Sale comparables')
    d.table(['#', 'Property', 'Sale date', 'Size', 'Price', '$/SF or $/ac', 'Notes'],
            [[str(i), '[Address, city]', '[MM/YY]', '[0,000 SF]', '[$0.0M]', '[$000]', '[arm’s length? condition]'] for i in range(1, 6)],
            widths=(0.35, 1.9, 0.75, 0.9, 0.85, 0.95, 1.3), num_cols=(3, 4, 5), size=8.5)
    d.source('Sources: deed records, [CoStar / MLS], confirmed with [buyer / seller / broker] where noted.')
    d.pagebreak()
    d.h2('Adjustment grid')
    d.table(['', 'Comp 1', 'Comp 2', 'Comp 3', 'Comp 4'],
            [['Unadjusted $/SF', '[$000]', '[$000]', '[$000]', '[$000]'], ['Market conditions (time)', '[+0%]', '[+0%]', '[+0%]', '[+0%]'],
             ['Location', '[0%]', '[0%]', '[0%]', '[0%]'], ['Size', '[0%]', '[0%]', '[0%]', '[0%]'], ['Condition / age', '[0%]', '[0%]', '[0%]', '[0%]'],
             ['Zoning / utility', '[0%]', '[0%]', '[0%]', '[0%]'], [('Adjusted $/SF', True), ('[$000]', True), ('[$000]', True), ('[$000]', True), ('[$000]', True)]],
            widths=(2.2, 1.2, 1.2, 1.2, 1.2), num_cols=(1, 2, 3, 4), size=8.5)
    d.h2('Lease comparables (income properties)')
    d.table(['Property', 'Tenant', 'SF', 'Start', 'Rent / SF', 'Type'],
            [['[Address]', '[Tenant]', '[0,000]', '[MM/YY]', '[$00.00]', '[NNN / gross]'] for _ in range(3)], widths=(1.9, 1.4, 0.8, 0.8, 1.0, 1.1), num_cols=(2, 4), size=8.5)
    d.h2('Income check')
    d.table(['NOI', 'Market cap rate range', 'Indicated value'], [['[$000,000]', '[0.0%] to [0.0%]', '[$0.0M] to [$0.0M]']], widths=(2.33, 2.34, 2.33))
    d.pagebreak()

    d.kicker('04'); d.h1('Assumptions and limiting conditions')
    d.bullets(['This broker opinion of value is not an appraisal and was not prepared by a state-certified appraiser. It is an opinion of the probable sale price, prepared to help the client decide how to market, price or hold the property.',
               'It relies on public records and information from the client and others, believed reliable but not verified. Title, survey, environmental condition, zoning compliance and building condition were not independently investigated.',
               'Values assume marketing of [00] to [00] days by a competent broker, a willing buyer and seller, and typical financing or cash terms.',
               'The opinion is as of the effective date. Market conditions change.',
               'It is for the named client and purpose only, and may not be relied on by any other party.'])
    d.note('[Have Chapman confirm this wording against Florida requirements for broker price opinions before first use.]')
    return d.save('Daniel Commercial - Broker Opinion of Value (CMA).docx')


def report():
    d = Doc(footer_label='Property report')
    d.band('band-report.png')
    d.display('[Subject: owner, parcel or portfolio]', 40)
    d.p('[Prepared for [name]] · [Month DD, YYYY] · DRAFT, INTERNAL ONLY', size=10, color=BLUE, bold=True, after=10)
    d.h2('Summary')
    d.bullets(['**Finding 1.** [The answer the reader asked for, in one line]', '**Finding 2.** [Most important fact or number]', '**Next step.** [Who does what by when]'])
    d.h2('Owner')
    d.kv([('Owner of record', '[Name / entity]'), ('Entity status', '[Active / Inactive] (Sunbiz [doc no.])'), ('Officers / managers', '[Names]'), ('Mailing address', '[Address]'),
          ('Phone / email', '[from skip trace, date]')])
    d.h2('Parcels')
    d.table(['Parcel ID', 'Address', 'Acres', 'Use / zoning', 'Assessed', 'Last sale'],
            [['[ID]', '[Address]', '[0.00]', '[Use] / [Zoning]', '[$000,000]', '[MM/YY, $000,000]'] for _ in range(4)],
            widths=(1.25, 1.6, 0.6, 1.2, 0.95, 1.4), num_cols=(2, 4), size=8.5)
    d.source('Source: [County] Property Appraiser, retrieved [date].')
    d.h2('Liens, litigation and permits')
    d.bullets(['[Case no., court, parties, status]', '[Recorded liens, amounts, dates]', '[Open permits or code cases]'])
    d.h2('Observations')
    d.p('[What this means for a listing, a buyer approach or a referral. Think like the buyer: owner-user, investor, flipper, builder or developer.]')
    d.h2('Sources')
    d.bullets(['[Source 1, URL, date]', '[Source 2, URL, date]'])
    return d.save('Daniel Commercial - Property Report.docx')


def flyer():
    d = Doc(footer_label='')
    d.sec.top_margin = Inches(0.85)
    d.img('flyer-top.jpg', 7.0, after=0)
    d.band('band-forsale.png')
    d.kicker('[0.00] acres · [Zoning] · [County] County', after=0)
    p = d.d.add_paragraph(); spacing(p, 0, 0, 0.95); set_font(p.add_run('[$0,000,000]'), HEAD, 44, bold=True, color=NAVY)
    d.p('[Street address], [City], Florida [ZIP]', size=11, bold=True, color=BLUE, after=8)
    t = d.d.add_table(1, 2); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c0, c1 = t.rows[0].cells; c0.width = Inches(4.0); c1.width = Inches(3.0)
    q = c0.paragraphs[0]; set_font(q.add_run('HIGHLIGHTS'), BODY, 8, bold=True, color=BLUE, spacing=1.6)
    for it in ['[Frontage and traffic count]', '[Zoning and what it allows]', '[Utilities available]', '[Nearby anchors or growth]', '[Terms: price, lease rate or auction date]']:
        r = c0.add_paragraph(style='List Bullet'); spacing(r, 0, 2); set_font(r.add_run(it), BODY, 9.5)
    shade(c1, NAVY)
    q = c1.paragraphs[0]; spacing(q, 6, 0, 1.0); set_font(q.add_run('  CALL KC'), BODY, 8, bold=True, color=SKY, spacing=1.6)
    q = c1.add_paragraph(); spacing(q, 0, 2, 1.0); set_font(q.add_run(' ' + PHONE), HEAD, 26, bold=True, color=GOLD)
    q = c1.add_paragraph(); spacing(q, 0, 2, 1.0); set_font(q.add_run('  KC Daniel, J.D.'), BODY, 9, bold=True, color='FFFFFF')
    q = c1.add_paragraph(); spacing(q, 0, 6, 1.0); set_font(q.add_run('  ' + EMAIL), BODY, 8, color='DDE6F4')
    q = c1.add_paragraph(); spacing(q, 0, 6, 1.0); q.add_run('  ').add_picture(IMG + 'daniel-commercial-logo-reversed.png', width=Inches(2.6)) if os.path.exists(IMG + 'daniel-commercial-logo-reversed.png') else None
    d.p('', after=2)
    d.p('Information is believed reliable but not guaranteed. Buyer to verify all figures.', size=7, color=MUTED)
    return d.save('Daniel Commercial - Listing Flyer.docx')


def loi():
    d = Doc(header_strip=False, footer_label='Non-binding letter of intent')
    d.band('band-loi.png')
    d.p('[Month DD, YYYY]', after=8)
    d.p('To: [Seller name], c/o KC Daniel, Daniel Commercial | Chapman Commercial Real Estate', after=4)
    d.p('**Re: [Property address], [Parcel ID] (the "Property")**', after=10)
    d.p('This letter sets out the main terms on which [Buyer] proposes to buy the Property. It is not binding except where stated below.')
    d.table(['Term', 'Proposal'], [['Buyer', '[Legal name of buying entity], and/or assigns'], ['Seller', '[Owner of record]'], ['Property', '[Address, parcel ID, approx. acres / SF]'],
                                   ['Purchase price', '[$0,000,000]'], ['Earnest money', '[$000,000] within [3] business days of the effective date, held by [escrow agent]; [additional deposit]'],
                                   ['Due diligence period', '[00] days from the effective date, with full refund if Buyer terminates'], ['Financing', '[All cash / Conventional, [00] days to commit]'],
                                   ['Closing', '[00] days after due diligence ends'], ['Title and survey', 'Seller provides title commitment; Buyer obtains survey at its cost'],
                                   ['Closing costs', 'Per [Martin / St. Lucie] County custom'], ['Brokerage', 'Seller pays Chapman Commercial Real Estate per separate agreement; [buyer broker, if any]'],
                                   ['Contract', 'Parties to sign a purchase agreement within [10] days of signing this letter'], ['Expiration', 'This letter expires if not signed by [date]']],
            widths=(1.9, 5.1), size=9)
    d.p('**Non-binding.** Except for confidentiality and this paragraph, this letter is not a contract and creates no obligation for either party. A binding agreement exists only when both parties sign a purchase agreement.', size=9)
    for who in ('Buyer', 'Seller'):
        d.p('', after=10)
        d.p(f'{who.upper()}: ______________________________     Name/title: ______________________     Date: __________', size=9)
    return d.save('Daniel Commercial - Letter of Intent.docx')


if __name__ == '__main__':
    for f in (letterhead, offering_memorandum, bov, report, flyer, loi):
        print(f())
