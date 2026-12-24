"""Build the free 'Pakistan Hunt Planning Guide 2027-28' PDF into assets/downloads/.

Run: python3 tools/planning_guide.py [fontdir]
Needs TTF copies of Public Sans (Regular, SemiBold, Bold) and Libre Caslon Display in fontdir (default /tmp/fonts).
The PDF is committed, so this only needs re-running when the content changes.
"""
import os, sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
                                NextPageTemplate, PageBreak, Image, KeepTogether)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = sys.argv[1] if len(sys.argv) > 1 else "/tmp/fonts"
OUT = os.path.join(ROOT, "assets", "downloads", "hvs-pakistan-hunt-planning-guide-2027-28.pdf")
IMG = lambda n: os.path.join(ROOT, "assets", "img", n)

for name, f in [("Sans", "PublicSans-Regular"), ("Sans-Semi", "PublicSans-SemiBold"), ("Sans-Bold", "PublicSans-Bold"),
                ("Display", "LibreCaslonDisplay")]:
    pdfmetrics.registerFont(TTFont(name, os.path.join(FONTS, f + ".ttf")))

FIELD = colors.HexColor("#1B211E"); PANEL = colors.HexColor("#252E29"); INK = colors.HexColor("#F4F1EA")
MUTED = colors.HexColor("#B5BCB4"); BRASS = colors.HexColor("#C9A45C"); CRIMSON = colors.HexColor("#BD2030")
PAPER = colors.HexColor("#FBF9F4"); TEXT = colors.HexColor("#1B211E"); SOFT = colors.HexColor("#56605A")
RULE = colors.HexColor("#DDD6C7"); TINT = colors.HexColor("#F1ECE0")

W, H = A4
M = 18 * mm

st = {
    "h1": ParagraphStyle("h1", fontName="Display", fontSize=30, leading=34, textColor=TEXT, spaceAfter=4 * mm),
    "h2": ParagraphStyle("h2", fontName="Display", fontSize=17, leading=21, textColor=TEXT, spaceBefore=5 * mm, spaceAfter=2.5 * mm),
    "eyebrow": ParagraphStyle("eb", fontName="Sans-Bold", fontSize=8, leading=10, textColor=CRIMSON, spaceAfter=2 * mm),
    "body": ParagraphStyle("body", fontName="Sans", fontSize=9.6, leading=14.2, textColor=TEXT, spaceAfter=2.6 * mm),
    "lede": ParagraphStyle("lede", fontName="Sans", fontSize=11.5, leading=16.5, textColor=SOFT, spaceAfter=4 * mm),
    "bullet": ParagraphStyle("bul", fontName="Sans", fontSize=9.6, leading=14, textColor=TEXT, leftIndent=4.5 * mm,
                             bulletIndent=0, spaceAfter=1.4 * mm),
    "cell": ParagraphStyle("cell", fontName="Sans", fontSize=8.4, leading=11, textColor=TEXT),
    "cellb": ParagraphStyle("cellb", fontName="Sans-Semi", fontSize=8.4, leading=11, textColor=TEXT),
    "head": ParagraphStyle("head", fontName="Sans-Bold", fontSize=7.6, leading=10, textColor=INK),
    "note": ParagraphStyle("note", fontName="Sans", fontSize=8, leading=11, textColor=SOFT, spaceAfter=2 * mm),
    "box": ParagraphStyle("box", fontName="Sans", fontSize=9.6, leading=14, textColor=TEXT),
}


def P(t, s="body"):
    return Paragraph(t, st[s])


def bullets(items):
    return [Paragraph(i, st["bullet"], bulletText="•") for i in items]


def table(rows, widths, bold_first=True):
    data = [[Paragraph(c, st["head"]) for c in rows[0]]]
    for r in rows[1:]:
        data.append([Paragraph(c, st["cellb" if (i == 0 and bold_first) else "cell"]) for i, c in enumerate(r)])
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), FIELD), ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, TINT]),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, RULE),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def callout(text):
    t = Table([[Paragraph(text, st["box"])]], colWidths=[W - 2 * M])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), TINT), ("LINEBEFORE", (0, 0), (0, -1), 2.5, BRASS),
                           ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                           ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    return t


COVER_IMG = "gallery-06-1200.jpg"   # cover photo (cropped to fill the top of the page)
HUNTS_IMG = "gallery-10-800.jpg"    # photo on page 3


def cover_crop(name, ratio):
    """Centre-crop a photo to the cover box's ratio and fade its bottom into the page colour (baked in: no banding)."""
    from PIL import Image as PI
    im = PI.open(IMG(name)).convert("RGB")
    w, h = im.size
    if w / h > ratio:
        nw = int(h * ratio); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:
        nh = int(w / ratio); im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    w, h = im.size; fade = int(h * 0.28)
    im.paste(PI.new("RGB", (w, fade), (0x1B, 0x21, 0x1E)), (0, h - fade), PI.linear_gradient("L").resize((w, fade)))
    out = "/tmp/hvs-cover-en.jpg"; im.save(out, quality=92)
    return out


def cover(c, doc):
    c.saveState()
    c.setFillColor(FIELD); c.rect(0, 0, W, H, fill=1, stroke=0)
    ih = H * 0.56
    c.drawImage(cover_crop(COVER_IMG, W / ih), 0, H - ih, width=W, height=ih, mask=None)
    c.setFillColor(FIELD); c.rect(0, 0, W, H - ih, fill=1, stroke=0)
    y = H - ih - 20 * mm
    c.setFillColor(BRASS); c.setFont("Sans-Bold", 9); c.drawString(M, y, "FREE GUIDE  ·  SEASON 2027–28")
    c.setFillColor(INK); c.setFont("Display", 40)
    c.drawString(M, y - 17 * mm, "Pakistan Hunt")
    c.drawString(M, y - 32 * mm, "Planning Guide")
    c.setFont("Sans", 12.5); c.setFillColor(MUTED)
    lines = ["Species, seasons, prices, permits, firearms, travel and booking:",
             "everything you need to plan a mountain hunt in Pakistan."]
    for i, l in enumerate(lines):
        c.drawString(M, y - 45 * mm - i * 6 * mm, l)
    c.setStrokeColor(BRASS); c.setLineWidth(0.8); c.line(M, 30 * mm, W - M, 30 * mm)
    c.setFillColor(INK); c.setFont("Sans-Bold", 11); c.drawString(M, 22 * mm, "HUNT VENTURE SAFARIS")
    c.setFont("Sans", 9); c.setFillColor(MUTED)
    c.drawString(M, 16.5 * mm, "Hunting experts in Pakistan since 1996  ·  Gilgit, Gilgit-Baltistan  ·  Licence ID-2087")
    c.drawRightString(W - M, 22 * mm, "huntventuresafaris.com")
    c.restoreState()


def inner(c, doc):
    c.saveState()
    c.setFillColor(PAPER); c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(FIELD); c.rect(0, H - 11 * mm, W, 11 * mm, fill=1, stroke=0)
    c.setFillColor(INK); c.setFont("Sans-Bold", 7.5); c.drawString(M, H - 7 * mm, "HUNT VENTURE SAFARIS")
    c.setFillColor(MUTED); c.setFont("Sans", 7.5); c.drawRightString(W - M, H - 7 * mm, "Pakistan Hunt Planning Guide 2027–28")
    c.setStrokeColor(RULE); c.setLineWidth(0.5); c.line(M, 14 * mm, W - M, 14 * mm)
    c.setFillColor(SOFT); c.setFont("Sans", 7.5)
    c.drawString(M, 9.5 * mm, "huntventuresafaris.com  ·  WhatsApp +92 311 166 7829  ·  huntventuresafaris@gmail.com")
    c.drawRightString(W - M, 9.5 * mm, str(doc.page))
    c.restoreState()


def build():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=M, rightMargin=M, topMargin=20 * mm, bottomMargin=20 * mm,
                          title="Pakistan Hunt Planning Guide 2027–28", author="Hunt Venture Safaris (Pvt) Limited",
                          subject="Trophy hunting in Pakistan: species, seasons, prices, permits, firearms, travel and booking",
                          keywords="hunting in Pakistan, markhor, ibex, blue sheep, urial, hunt planning")
    fr = Frame(M, 20 * mm, W - 2 * M, H - 40 * mm, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate("cover", frames=[Frame(0, 0, W, H)], onPage=cover),
                          PageTemplate("inner", frames=[fr], onPage=inner)])
    CW = W - 2 * M
    s = [NextPageTemplate("inner"), PageBreak()]

    # 1. Welcome
    s += [P("WELCOME", "eyebrow"), P("Planning a hunt in Pakistan", "h1"),
          P("Pakistan offers some of the most sought-after mountain hunts in the world: three markhor, Himalayan ibex, blue sheep, "
            "Sindh ibex and urial, all in community-run hunting areas with government trophy permits. This guide sets out how a hunt "
            "works, from choosing a species to taking your trophy home.", "lede"),
          P("Hunt Venture Safaris (Pvt) Limited is a family company based in Gilgit, Gilgit-Baltistan. We have guided hunts in "
            "the Karakoram, Himalaya and Hindu Kush since 1996, under government tour operator licence ID-2087, registered with the "
            "SECP and the Department of Tourist Services in 2019. Our Managing Director, Naeem Ud Din, is a professional hunter who "
            "leads our hunts in the field."),
          P("In this guide", "h2")]
    s += bullets(["<b>1.</b> The hunts: seven species and where they live", "<b>2.</b> Seasons and the best time to go",
                  "<b>3.</b> Prices, and what a hunt costs", "<b>4.</b> Markhor permit auctions",
                  "<b>5.</b> Permits, CITES and trophy export", "<b>6.</b> Bringing your rifle",
                  "<b>7.</b> Travel, fitness and kit", "<b>8.</b> Booking terms and your planning timeline"])
    s += [Spacer(1, 4 * mm),
          callout("<b>Is hunting legal in Pakistan?</b> Yes. Foreign hunters can legally hunt in Pakistan with a government trophy "
                  "permit, bought at an official auction or allocation, and a licensed Pakistani outfitter. Permits are limited to a "
                  "fixed quota of mature males each season, and around 80% of each markhor permit fee goes to the local community.")]

    # 2. Hunts
    s += [PageBreak(), P("1. THE HUNTS", "eyebrow"), P("Seven hunts in four regions", "h1"),
          table([["Hunt", "Region and area", "Best time", "Length"],
                 ["Astore markhor", "Gilgit-Baltistan: Nagar, Skardu, Astore, Gilgit, Bunji, Kargah", "Mid Nov – mid Feb", "20 days (15 hunting)"],
                 ["Kashmir markhor", "Khyber Pakhtunkhwa: Toshi Shasha and Gehrait, Lower Chitral", "Dec – Feb", "About 12 days"],
                 ["Himalayan ibex", "Gilgit-Baltistan: Upper Hunza", "Mid Nov – mid Feb", "10–12 days"],
                 ["Blue sheep", "Gilgit-Baltistan: Shimshal Valley, Hunza", "Nov, Mar and Apr", "15–16 days"],
                 ["Sindh ibex + Blanford urial", "Sindh – Balochistan: Dureji", "Dec – Jan", "9 days (5 hunting)"],
                 ["Sulaiman markhor", "Balochistan: Torghar and the Sulaiman Range", "Dec – Feb", "About 10 days"],
                 ["Punjab urial", "Punjab: Kala Bagh, Jhelum, Padri", "Dec – Mar", "Up to 5 hunting days"]],
                [36 * mm, 76 * mm, 30 * mm, CW - 142 * mm]),
          Spacer(1, 3 * mm),
          P("The northern hunts", "h2"),
          P("<b>Markhor</b> is Pakistan's national animal and the prize of any hunt here. The flare-horned <b>Astore markhor</b> is hunted "
            "in Gilgit-Baltistan and the <b>Kashmir markhor</b> in Chitral; both live on steep cliffs and come lower in winter. "
            "<b>Himalayan ibex</b> is the classic high-mountain hunt, with long, sweeping horns, at 2,500–4,700 m in Hunza. "
            "<b>Blue sheep</b> are hunted in the remote Shimshal Valley, reached by a two-day trek."),
          P("The southern hunts", "h2"),
          P("The dry hills of the south are lower and milder. The <b>Sulaiman markhor</b> of Balochistan carries straight, corkscrew "
            "horns. Dureji, on the Sindh–Balochistan border, offers <b>Sindh ibex</b> and <b>Blanford urial</b> in one trip, and "
            "<b>Punjab urial</b> is hunted in the Salt Range."),
          Spacer(1, 2 * mm),
          Image(IMG(HUNTS_IMG), width=CW, height=CW * 0.42, kind="proportional")]

    # 3. Seasons
    s += [PageBreak(), P("2. SEASONS", "eyebrow"), P("When to go", "h1"),
          P("Hunting in Pakistan is a winter affair. Snow pushes the mountain game lower, males are in the rut and the days are clear. "
            "Season dates are set by official notification each year and may change.", "lede"),
          table([["Hunt", "Legal period 2027–28", "Recommended", "Altitude"],
                 ["Astore markhor", "15 Oct – 30 Apr", "Mid Nov – mid Feb", "2,500–4,700 m"],
                 ["Kashmir markhor", "Per KP notification", "Dec – Feb", "1,500–3,500 m"],
                 ["Himalayan ibex", "1 Nov – 26 Apr", "Mid Nov – mid Feb", "2,500–4,700 m"],
                 ["Blue sheep", "1 Nov – 30 Apr", "Nov, Mar and Apr", "3,200–4,500 m"],
                 ["Sindh ibex + Blanford urial", "1 Nov – 30 Apr", "Dec – Jan", "Low hills"],
                 ["Sulaiman markhor", "Per Balochistan notification", "Dec – Feb", "Low to mid hills"],
                 ["Punjab urial", "On request", "Dec – Mar", "Low hills"]],
                [44 * mm, 46 * mm, 40 * mm, CW - 130 * mm]),
          P("Weather", "h2"),
          P("In Gilgit-Baltistan, winter days can be sunny and crisp, but nights in camp drop well below freezing and snow can close "
            "roads and cancel the mountain flight. In the south, December and January bring mild days and cool nights. Build a "
            "spare day or two into your plans either side of the hunt."),
          P("How far ahead to book", "h2"),
          P("Markhor and blue sheep permits are few and committed early, often a year ahead. Ibex and southern hunts have more "
            "flexibility, but the best dates in December and January go first. Tell us your species and preferred month as early as you can.")]

    # 4. Prices
    s += [PageBreak(), P("3. PRICES", "eyebrow"), P("What a hunt costs", "h1"),
          P("Our 2027–28 rates per hunter. Every price includes the trophy permit for one animal.", "lede"),
          table([["Hunt", "Price per hunter"],
                 ["Himalayan ibex", "from US$26,800"],
                 ["Blue sheep", "from US$57,400"],
                 ["Sindh ibex + Blanford urial (combination)", "from US$61,000"],
                 ["Sindh ibex only / Blanford urial only", "from US$42,000 / US$49,000"],
                 ["Astore, Kashmir and Sulaiman markhor", "On request, after the government permit auction"],
                 ["Punjab urial", "On request"],
                 ["Non-hunting companion", "US$5,000"]],
                [95 * mm, CW - 95 * mm]),
          P("Included", "h2")]
    s += bullets(["Trophy permit for one animal and the provincial shooting licence",
                  "Licensed mountain guide and professional hunter, shikar guide, cook and support staff",
                  "Hotels and hunting camps, full board, with tents and camping equipment",
                  "Airport transfers and all transport in Pakistan; return Islamabad–Gilgit flights (4x4 if cancelled)",
                  "Firearm import and export documents, visa support letter",
                  "Trophy skinning, salting and packing"])
    s += [P("Not included", "h2")]
    s += bullets(["International flights and excess baggage", "Trophy export shipment, customs and your home-country import",
                  "Travel, medical and rescue insurance", "Gratuities and personal expenses"])
    s += [Spacer(1, 2 * mm),
          P("Why prices differ so much: the trophy permit is most of the cost. A Himalayan ibex permit sells for around US$11,500–13,200 "
            "at auction, while a markhor permit sells for US$260,000 or more. Lower prices you see elsewhere usually leave out the "
            "permit, the licence, or the flights; ask any outfitter for a full list of inclusions.", "note")]

    # 5. Auctions
    s += [PageBreak(), P("4. MARKHOR PERMIT AUCTIONS", "eyebrow"), P("How markhor permits are sold", "h1"),
          P("Each province sells a handful of markhor permits by open auction in early autumn. Licensed outfitters bid, and the winning "
            "bid sets most of the hunt price. That is why we quote markhor hunts once the season's permit is secured.", "lede"),
          P("Astore markhor, Gilgit-Baltistan", "h2"),
          table([["Season", "Permits", "Base price", "Winning bids"],
                 ["2026–27", "3", "US$200,000", "$356,000 · $301,000 · $294,000"],
                 ["2025–26", "4", "US$200,000", "$370,000 · $286,000 · $270,000 · $240,000"],
                 ["2024–25", "4", "US$150,000", "$161,000 (top bid)"]],
                [26 * mm, 22 * mm, 30 * mm, CW - 78 * mm]),
          P("Kashmir markhor, Khyber Pakhtunkhwa, 2026–27", "h2"),
          table([["Conservancy", "Winning bid"],
                 ["Toshi-II, Chitral", "US$335,600"], ["Toshi-I, Chitral", "US$320,600"],
                 ["Kigah Khwar, Kohistan", "US$295,600"], ["Gahirat Gol, Chitral", "US$260,000"]],
                [70 * mm, CW - 70 * mm]),
          P("Sulaiman markhor, Balochistan", "h2"),
          P("Balochistan issues around four licences a year. A 2023–24 permit sold for a record US$245,000."),
          P("Sources: reporting in Dawn, 2023–2026. Full links are on our website, in the guide Astore markhor hunting cost.", "note"),
          Spacer(1, 2 * mm),
          callout("<b>Our outlook for 2027–28:</b> we expect most Astore and Kashmir markhor permits to sell between US$250,000 and "
                  "US$350,000. If you tell us before the autumn auction which markhor you want, we can bid for the right conservancy "
                  "on your behalf. Join our auction list at huntventuresafaris.com to get the results first.")]

    # 6. Permits, CITES, export, firearms
    s += [PageBreak(), P("5. PERMITS AND EXPORT", "eyebrow"), P("Permits, CITES and your trophy", "h1"),
          P("We buy the trophy permit, pay the provincial shooting licence and complete the permit formalities in Pakistan. We only "
            "buy exportable permits for foreign hunters, so your trophy can leave Pakistan legally."),
          P("Most of our species are listed under CITES. Pakistan issues the export document; your own country may require an import "
            "permit before the trophy arrives, and the rules differ from country to country. Start your import permit early: it can "
            "take months.", "body"),
          P("Trophy timeline", "h2")]
    s += bullets(["In the field: skinning, salting and packing are included.",
                  "After the hunt: export paperwork, inspection and shipment are arranged through a licensed agent; shipment and "
                  "customs are paid separately.",
                  "At home: clearance by your own wildlife and customs authorities, using your import permit where required."])
    s += [Spacer(1, 5 * mm), P("6. YOUR RIFLE", "eyebrow"), P("Bringing your rifle to Pakistan", "h2"),
          P("You can bring your own hunting rifle. Firearm import and export documents are included in every package, and we arrange "
            "them with the authorities before you travel. We need, well in advance:")]
    s += bullets(["a copy of your passport", "make, model, calibre and serial number of each rifle",
                  "the type and quantity of ammunition", "your arrival and departure flights"])
    s += [P("You are responsible for your own country's export rules, your airline's firearm policy and any transit country's rules. "
            "Prefer not to travel with a rifle? Ask us about using one in Pakistan.")]

    # 7. Travel, fitness, kit
    s += [PageBreak(), P("7. TRAVEL AND KIT", "eyebrow"), P("Getting there and getting ready", "h1"),
          table([["Hunt", "Start and finish", "Getting to the hunting area"],
                 ["Astore markhor, ibex, blue sheep", "Islamabad", "Flight to Gilgit (about an hour), or the Karakoram Highway by 4x4"],
                 ["Kashmir markhor", "Islamabad", "Flight to Chitral, or by road through the Lowari Tunnel"],
                 ["Sulaiman markhor", "Islamabad", "Flight to Quetta, then by road with community game guards"],
                 ["Sindh ibex + Blanford urial", "Karachi", "By road to the Dureji camp"]],
                [48 * mm, 30 * mm, CW - 78 * mm]),
          P("Practical travel advice", "h2")]
    s += bullets(["Book changeable international tickets and allow a spare day before your flight home.",
                  "Pakistan visa assistance is included; most visitors apply online at visa.nadra.gov.pk.",
                  "Baggage up to 50 kg or two duffle bags; soft duffles travel better on small mountain flights.",
                  "Take insurance that covers hunting at altitude up to 4,700 m, evacuation and cancellation."])
    s += [P("Fitness", "h2"),
          P("Mountain hunts are on foot over steep scree and rock. You do not need to be a climber, but you should be able to walk "
            "uphill for several hours a day. Train with hill walks carrying a light pack for two to three months before you come. "
            "Our guides set the pace and plan each stalk around you."),
          P("Kit checklist", "h2")]
    kit = [["Clothing", "Base and mid layers, insulated jacket, wind and waterproof shell, warm hat and gloves, gaiters"],
           ["Boots", "Broken-in mountain boots with ankle support and stiff soles"],
           ["Optics", "Binoculars, rangefinder, spotting scope if you have one"],
           ["Rifle", "Your hunting rifle, zeroed, with a solid sling and soft case for the mountain"],
           ["Personal", "Sunglasses, sunscreen, headlamp, personal medication, water bottle, small day pack"]]
    s += [table([["Item", "What to bring"]] + kit, [30 * mm, CW - 30 * mm])]

    # 8. Booking
    s += [PageBreak(), P("8. BOOKING", "eyebrow"), P("Booking terms", "h1")]
    terms = [["Deposit", "A 50% deposit confirms your hunt and secures your dates."],
             ["Balance", "The remaining 50% is due 20 days before the hunt starts."],
             ["If you cancel", "The deposit is non-refundable."],
             ["If the permit is not issued", "If the government does not issue the permit or cancels the hunt, your payment is carried over to the next season."],
             ["If you do not take a trophy", "If bad weather or the lack of a good-sized trophy stops you, you can stay on or come back within a month to try again. If you still do not take a trophy, you choose: a refund, or your hunt booked for next season."]]
    s += [table([["Term", ""]] + terms, [45 * mm, CW - 45 * mm]), P("Your planning timeline", "h2")]
    s += [table([["When", "What happens"],
                 ["12–9 months before", "Choose your species and month; ask for a quote. For markhor, tell us before the autumn auction."],
                 ["After the auction", "We confirm the permit and the full price; you pay the 50% deposit."],
                 ["6–3 months before", "Send rifle and passport details; apply for any home-country CITES import permit; book flights."],
                 ["2 months before", "Apply for your Pakistan visa with our support letter; take out insurance."],
                 ["20 days before", "Pay the balance."],
                 ["Arrival", "We meet you at the airport and look after everything from there."]],
                [38 * mm, CW - 38 * mm]),
          Spacer(1, 6 * mm),
          callout("<b>Ready to plan your hunt?</b><br/>WhatsApp, 24/7: +92 311 166 7829 &nbsp;·&nbsp; Phone: +92 300 989 3205<br/>"
                  "Email: huntventuresafaris@gmail.com &nbsp;·&nbsp; Web: huntventuresafaris.com/plan-your-hunt/<br/>"
                  "Office: Hotel Riveria, River View Road, Chinar Bagh, Gilgit 15100, Gilgit-Baltistan, Pakistan (open 24 hours)"),
          Spacer(1, 4 * mm),
          P("Prices, seasons and permit figures were correct at the time of writing (December 2026) and may change. Season dates follow "
            "official government notifications. This guide is general information, not legal advice on firearm or wildlife import rules "
            "in your country.", "note")]
    doc.build(s)
    print("Wrote", OUT, os.path.getsize(OUT) // 1024, "KB")


if __name__ == "__main__":
    build()
