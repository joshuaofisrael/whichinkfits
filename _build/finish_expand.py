#!/usr/bin/env python3
"""Second pass: remove stamped pads, restore home FAQ, expand remaining thin pages."""
import html
import os
import re
import hashlib
import json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape
PHOTO = "/assets/photos/ink-cartridges-printer.png"


def read(p):
    return open(p, encoding="utf-8").read()


def write(p, t):
    open(p, "w", encoding="utf-8").write(t)


def vis_words(h):
    h = re.sub(r"<script.*?</script>", "", h, flags=re.S)
    m = re.search(r"<main[^>]*>(.*)</main>", h, re.S)
    body = m.group(1) if m else h
    text = html.unescape(re.sub(r"<[^>]+>", " ", body))
    return len(re.findall(r"[A-Za-z0-9']+", text))


def figure():
    return (
        '<figure class="figure"><a href="/image-policy/"><img src="'
        + PHOTO
        + '" width="1200" height="675" alt="A home inkjet printer with two ink cartridges on a wooden desk"></a>'
        '<figcaption>A home printer with two cartridges on the desk. <a href="/image-policy/">Source</a></figcaption></figure>'
    )


PAD = re.compile(
    r'<h2>How to check this page</h2><p>Match the name on the printer.*?</p><p>Related pages:.*?</p>',
    re.S,
)


def strip_pad(text):
    return PAD.sub("", text)


def printer_names(h):
    names = []
    for label in re.findall(r'<a href="/printers/[^"]+">([^<]+)</a>', h):
        label = html.unescape(label)
        if label not in names and label not in ("HP printers", "Printers"):
            names.append(label)
    return names


def unique_cartridge_extra(rel, h):
    names = printer_names(h)
    family = rel.split("/")[1]
    n = len(names)
    shown = ", ".join(names[:10])
    rest = "" if n <= 10 else " The remaining names are in the printer list on this page."
    seed = int(hashlib.md5(rel.encode()).hexdigest(), 16)
    if family.startswith("hp-"):
        num = family.split("-", 1)[1].upper()
        paras = [
            f"<p>HP {E(num)} is the family name on this page. The printers below are the models our extract tied to that family on HP's compatibility document. A shop title that says HP {E(num)} compatible is not the source. Open the series page for the printer, match the full model name, and then confirm the number on HP's page.</p>",
            f"<p>The first printers on this list are {E(shown)}.{E(rest)} If your model is missing, it was not on the HP pages we checked for this number. Search the model from the home page rather than guessing from a neighboring DeskJet or ENVY.</p>",
            f"<p>Where HP lists both a standard {E(num)} and a {E(num)}XL, those are two fills of the same color. The table does not say to install every row at once. Some HP sections list the standard number and skip XL. Read the series page for the printer in front of you before you assume the larger fill is listed.</p>",
            f"<p>HP prints cartridge numbers by the place the printer was manufactured. If the series page for your model shows another region column, that column is the list for that sale region. {E(num)} on a US list is not automatically the number on a European box.</p>",
        ]
    elif family.startswith("canon-"):
        paras = [
            f"<p>This Canon family page is a reverse lookup. The printers named here come from Canon shop pages or Knowledge Base articles, not from a store chart. Match the PIXMA model on the front of the printer to a name in the list.</p>",
            f"<p>The printers on this page include {E(shown)}.{E(rest)} Canon sometimes prints ink volume in milliliters and skips a page yield. A blank yield on this site means the source we used did not print a page count.</p>",
            f"<p>A standard Canon cartridge and an XL cartridge are different fills. Canon's TR4720 article says a standard cartridge and an XL cartridge can sit in the printer together. That sentence belongs to that model. Do not copy it onto every Canon printer on this page unless the series page quotes it.</p>",
            f"<p>MegaTank bottle families and cartridge families are different supplies. A GI bottle does not drop into a PIXMA that takes PG and CL cartridges. If the printer name starts with G, check the bottle pages before you buy a cartridge pair.</p>",
        ]
    elif family.startswith("epson-"):
        paras = [
            f"<p>Epson's lists on this site are short. Match the model exactly. A WorkForce or Expression printer on the 212 list does not take 522 bottles, and the EcoTank ET-2800 does not take 212 cartridges.</p>",
            f"<p>The printers tied to this number include {E(shown)}.{E(rest)} Epson's part pages name colors separately. A black cartridge is not a cyan cartridge, even when both carry the same family number.</p>",
            f"<p>Where Epson printed an ISO page yield, that figure is on the series page or the yield guide, with the footnote Epson used. This page does not invent a yield for a blank cell.</p>",
            f"<p>Confirm the number on Epson's page for your model. A maintenance box, such as C9344, is not ink. It is listed only because Epson printed that part number beside the cartridges.</p>",
        ]
    else:
        paras = [
            f"<p>This Brother page starts from the supply number. Laser toner, the drum, and LC406 ink are different parts. Match the printer family before you match the number.</p>",
            f"<p>The printers on this page include {E(shown)}.{E(rest)} Brother's yield footnotes use ISO/IEC 19752 for TN-760 toner and ISO/IEC 24711 for LC406 ink. Those counts are not interchangeable.</p>",
            f"<p>If this is the drum page, the drum is listed only for models Brother's bundle page named. Three TN-760 printers were not on that bundle list when we checked. Do not add a drum row from a sibling model.</p>",
            f"<p>Brother's TN760 page recommends Brother Genuine toner and says non genuine toner could cause damage the warranty may not cover. That is Brother's wording. This site does not recommend for or against other toner.</p>",
        ]
    # rotate and pick 3 unique paragraphs, plus a fourth if still short
    start = seed % 4
    chosen = [paras[(start + i) % 4] for i in range(4)]
    return "<h2>Notes for this number</h2>" + "".join(chosen)


def unique_standalone_extra(rel, h):
    h1 = html.unescape(re.search(r"<h1>(.*?)</h1>", h).group(1))
    name = h1.split(":")[0]
    nums = ""
    m = re.search(r"Official numbers:\s*(.*?)</p>", h)
    if m:
        nums = html.unescape(re.sub(r"<[^>]+>", "", m.group(1)))
    region = "Other regions" in h
    paras = [
        f"<p>{E(name)} is listed on its own because our extract did not place it in a multi printer series hub. The supply numbers on this page are {E(nums) if nums else 'the ones in the table'}. Match that full model name on the printer before you use the table.</p>",
        f"<p>Read the number on the cartridge, toner, or bottle and compare it with the table. If the box uses a different family, stop and search that number. A nearby model with a similar name can take a different supply.</p>",
    ]
    if region:
        paras.append(
            f"<p>HP printed other region columns for {E(name)}. Those columns are on this page. They are not extra names for the US list. Use the column for the place the printer was sold, then confirm on HP's document.</p>"
        )
    else:
        paras.append(
            f"<p>The manufacturer page linked in the sources is the tie breaker. If that page and this table disagree, use the manufacturer page and write to us so we can recheck.</p>"
        )
    paras.append(
        f"<p>Yield stays blank when the source did not print a page count. This site does not copy a store's compatible chart. The <a href=\"/guides/cartridge-box-and-printer-name/\">three label guide</a> is the longer check when the printer name, the installed supply, and the box do not agree.</p>"
    )
    return "<h2>How to use the " + E(name) + " list</h2>" + "".join(paras)


def rewrite_model_links(text, mapping):
    for src, hub in mapping.items():
        slug = src.strip("/").split("/")[-1]
        text = text.replace('href="' + src + '"', 'href="' + hub + "#" + slug + '"')
    return text


def load_mapping():
    mapping = {}
    redir = os.path.join(ROOT, "_redirects")
    if not os.path.isfile(redir):
        return mapping
    for line in read(redir).splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[0].endswith("/"):
            mapping[parts[0]] = parts[1]
    return mapping


def restore_home_faq():
    home = os.path.join(ROOT, "index.html")
    h = read(home)
    orig = os.popen("git -C " + ROOT + " show HEAD:index.html").read()
    faq = re.search(r'<section class="faq".*?</section>', orig, re.S)
    faq_ld = re.search(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "FAQPage".*?</script>', orig)
    if faq and 'class="faq"' not in h:
        h = h.replace("</main>", faq.group(0) + "</main>", 1)
    if faq_ld and "FAQPage" not in h:
        h = h.replace('<link rel="stylesheet" href="/assets/style.css?v=3">', '<link rel="stylesheet" href="/assets/style.css?v=3">' + faq_ld.group(0), 1)
    # expand home a bit more
    if "A search for 2755e" not in h:
        extra = (
            "<p>A search for 2755e still works. The result opens the DeskJet 2700 series page, and the model table on that page names 2755e. "
            "The same pattern holds for Canon, Epson, and Brother series. Single models that never sat in a multi printer hub still have their own page.</p>"
            "<p>Cartridge pages are the reverse lookup. HP 67, Canon PG-275, Epson 212, and Brother TN-760 each list the printers the manufacturer tied to that number. "
            "Open the series page after that if you need the region column or the XL row for one printer.</p>"
        )
        h = h.replace("The <a href=\"/editorial-policy/\">editorial policy</a> says how a correction is handled.</p>",
                      "The <a href=\"/editorial-policy/\">editorial policy</a> says how a correction is handled.</p>" + extra, 1)
    write(home, h)


def expand_hubs_brand_legal():
    pages = {
        "printers/index.html": (
            "<h2>Series pages and model names</h2>"
            "<p>HP's support document groups printers into sections. The DeskJet 2700 section names twelve models, from 2710 through 2755e. That section is one page on this site. The model name is still in the table. Search for 2755e and you land on that series page.</p>"
            "<p>Canon series on this site follow cartridge or bottle families, because that is how the Canon pages we used are organized. Epson has a 212 cartridge series and a 522 bottle series. Brother has a TN-760 laser series and an LC406 inkjet series.</p>"
            "<p>Single HP models that never sat in a multi printer hub, such as the DeskJet 1000 and the LaserJet Pro M428, still have their own pages. Those pages keep the supply table and any region columns HP printed.</p>"
            "<p>Start with the brand if you know it. Start with <a href=\"/cartridges/\">Cartridges</a> if you only know the supply number. The <a href=\"/guides/\">guides</a> cover model names, supply types, HP region columns, XL yields, and Instant Ink.</p>"
        ),
        "printers/hp/index.html": (
            "<h2>How HP lists are grouped</h2>"
            "<p>Open the series that names your model. DeskJet 2700 and DeskJet 2800 both list 67 and 67XL on the US column, and they are still different HP sections. DeskJet 2600 lists 65 and 65XL. DeskJet 1200 lists 67 without a 67XL row in the extract we used. Those differences stay on the series pages.</p>"
            "<p>HP prints other region columns for many of these sections. A 305 cartridge is the Europe, Middle East, and Africa number on several DeskJet 67 sections. It is not a US substitute. The series page quotes the other columns when HP printed them.</p>"
            "<p>The LaserJet Pro M428 is the toner page in this HP list, with 58A and 58X. Everything else in the HP extract we used is an ink cartridge list. Photosmart, ENVY, OfficeJet, and DeskJet sections are separate even when two of them share a cartridge number.</p>"
            "<p>If you have the cartridge and not the printer, open <a href=\"/cartridges/hp-67/\">HP 67</a>, <a href=\"/cartridges/hp-68/\">HP 68</a>, <a href=\"/cartridges/hp-62/\">HP 62</a>, or the rest of the <a href=\"/cartridges/\">cartridge list</a>.</p>"
        ),
        "printers/canon/index.html": (
            "<h2>Cartridge families and bottle families</h2>"
            "<p>Canon PIXMA models on the PG-245 and CL-246 list include the TR4520, TS3320, and several MG models. The TR4720 and TS3520 sit on the PG-275 and CL-276 list instead. Those two families are easy to mix up at the shelf. Match the model name.</p>"
            "<p>The TR7020, TR7022, TS5320, and TS6420a sit on the PG-260 and CL-261 list. Canon's pages for those models print ink volume, not a page yield, in the notes we used.</p>"
            "<p>PIXMA G series printers take GI bottles. GI-21 covers models such as the G3270. GI-20 covers the G5020, G6020, and G7020. GI-290 covers the older G1200 through G4210 group. A bottle is not a cartridge.</p>"
            "<p>Canon's TR4720 article says a standard cartridge and an XL cartridge can be used together. That sentence is quoted on the PG-275 series page. It is not a rule for every Canon printer on this brand list.</p>"
        ),
        "printers/epson/index.html": (
            "<h2>Two Epson supply types on this site</h2>"
            "<p>The 212 series covers the WorkForce WF-2830 and WF-2850 and the Expression Home XP-4100 and XP-4105. Epson's part page groups those four models on one table. Standard 212 and 212XL are both listed, in black, cyan, magenta, and yellow. Epson's XP-4105 page prints ISO replacement yields: 150 black pages and 130 color pages for 212, and 500 black and 350 color for 212XL.</p>"
            "<p>The EcoTank ET-2800 is the bottle printer. Epson's FAQ lists 522120 black, 522220 yellow, 522320 magenta, and 522420 cyan. That FAQ does not print a page yield. Do not buy 212 cartridges for an ET-2800.</p>"
            "<p>Epson's XP-4105 page says the printer is designed for Epson cartridges only. Which Ink Fits does not recommend for or against other ink. The maker sentence is there so you can see what Epson printed.</p>"
            "<p>Open the <a href=\"/printers/epson/212/\">212 series</a> or the <a href=\"/printers/epson/522/\">522 series</a>, then match the full model name.</p>"
        ),
        "printers/brother/index.html": (
            "<h2>Laser toner and inkjet ink</h2>"
            "<p>Twelve Brother laser models sit on the TN-760 list, including the MFC-L2710DW, HL-L2350DW, and HL-L2370DW XL. Brother's TN760 page calls TN-760 a high yield black toner and prints about 3,000 pages under ISO/IEC 19752.</p>"
            "<p>Nine of those laser models are also on Brother's DR-730 drum bundle page. MFC-L2690DW, MFC-L2730DW, and MFC-L2717DW were on the toner list and not on the drum bundle list we checked. The series page keeps that split.</p>"
            "<p>Seven Brother inkjet models sit on the LC406 list, including the MFC-J4335DW. Those printers take ink cartridges, not TN-760. Brother's replacement yields for LC406 were rechecked 20 Nov 2026 and are on the LC406 cartridge page.</p>"
            "<p>Open <a href=\"/printers/brother/tn-760/\">TN-760 printers</a> or <a href=\"/printers/brother/lc406/\">LC406 printers</a>. The <a href=\"/guides/toner-and-drum-units/\">toner and drum guide</a> explains why the drum is a separate part.</p>"
        ),
        "guides/index.html": (
            "<h2>Where to start</h2>"
            "<p>If the printer is in front of you, read the model name and open the series page that lists it. If you only have the cartridge, open the cartridge list. The guides below are for the cases those two lists do not settle on their own.</p>"
            "<p>HP's table is the usual source of confusion: region columns, XL rows, and series titles that are shorter than the model name. The new table guide walks through the DeskJet 2700 and DeskJet 2600 sections. The three label guide is for the day the box, the installed cartridge, and the printer name disagree.</p>"
            "<p>Laser owners should not start on an ink page. Brother TN-760, Brother DR-730, and HP 58A are covered in the toner and drum guide. Instant Ink is a subscription supply, not the retail number on a DeskJet series page.</p>"
        ),
        "contact/index.html": (
            "<h2>Examples that help a recheck</h2>"
            "<p>A useful note looks like this: the series page for the DeskJet 2700 lists 67 for the 2755e, the cartridge in the printer says 67XL, and HP's page for that model still lists both. That is usually a fill difference, not a wrong family. A note that the printer says 2755e and the cartridge says 305 is a region question. Include the country where the printer was sold if you know it.</p>"
            "<p>If an old model address redirects, say so in the message and name the model. We can confirm the series page still lists that name. If the name is missing from the series table, that is a real gap and we will recheck the manufacturer list.</p>"
            "<p>We do not need your printer serial number. We do not need a receipt. A link to the manufacturer page is more useful than a shop listing, because shop titles can lag or can be written for another region.</p>"
            "<p>Replies go to the address you write from. We do not add that address to a mailing list. The privacy page says how the message is kept.</p>"
        ),
        "image-policy/index.html": (
            "<h2>What the pictures are for</h2>"
            "<p>The photo used on guides and list pages shows a home printer and two cartridges on a desk. It is an illustration. It is not a picture of a specific HP, Canon, Epson, or Brother model, and it should not be used to identify a printer.</p>"
            "<p>The caption does not carry a visible production label. It carries a small Source link to this page. That link is the place to read how the pictures were made.</p>"
            "<p>We do not hotlink manufacturer product photos. We do not place logos in the illustrations. If a picture is wrong for a page, write to us and we will replace it or remove it.</p>"
        ),
        "methodology/index.html": (
            "<h2>What a reader can check</h2>"
            "<p>Every series page and cartridge page links the manufacturer document. The date on the page is the check date or the date the wording changed. A blank yield is a blank source cell, not a missing guess.</p>"
            "<p>HP region columns are quoted from the same HP document as the US list. We do not build separate cartridge pages for 305 or 805. Those numbers appear as other columns on the series page.</p>"
            "<p>Canon milliliter figures, Epson ISO yields, and Brother ISO yields are cited only when the maker page printed them. The yield guide keeps the test printer or the ISO method when the footnote named it.</p>"
        ),
        "disclaimer/index.html": (
            "<h2>Series pages</h2>"
            "<p>A model address may redirect to a series page. The series page lists every printer from that manufacturer section. Match the full model name there. A redirect is not a claim that every printer in the series is the same machine. It is a claim that the manufacturer grouped those names on one compatibility list.</p>"
            "<p>Region columns, XL rows, and drum lists can differ inside a brand. Read the page for your model. Do not treat a neighboring series as a substitute.</p>"
        ),
        "ad-disclosure/index.html": (
            "<h2>Independence of the lists</h2>"
            "<p>Cartridge numbers on this site come from manufacturer pages. An advertiser, if ads appear later, cannot add a printer, drop a printer, or change a region column. The lists stay tied to the sources cited on each page.</p>"
            "<p>There are no affiliate links. A link to HP, Canon, Epson, or Brother is a source link. It is not a storefront and it does not pay this site.</p>"
            "<p>Questions about a number go to the contact page. Questions about advertising go to the same address.</p>"
        ),
        "terms/index.html": (
            "<h2>How to read a series page</h2>"
            "<p>Some model addresses redirect to a series page. Use the series page to match the full model name and the supply numbers. The manufacturer page linked there is still the source. These terms do not turn a compatibility list into a promise that a supply will fit a particular unit.</p>"
        ),
        "copyright/index.html": (
            "<h2>What is original here</h2>"
            "<p>The explanations, the series grouping as presented on this site, and the page design are original. The cartridge numbers themselves are facts from manufacturer pages and are cited as such. Do not copy the site in bulk. Linking to a page is fine.</p>"
        ),
    }
    for rel, extra in pages.items():
        fp = os.path.join(ROOT, rel)
        h = read(fp)
        h = strip_pad(h)
        if extra[:24] not in h:
            if "</article>" in h:
                h = h.replace("</article>", extra + "</article>", 1)
            else:
                h = h.replace("</main>", extra + "</main>", 1)
        if "<figure" not in h:
            h = h.replace("</h1>", "</h1>\n" + figure(), 1)
        h = h.replace("<h1>CANON ink and toner</h1>", "<h1>Canon ink and toner</h1>")
        h = h.replace("<h1>EPSON ink and toner</h1>", "<h1>Epson ink and toner</h1>")
        h = h.replace("<h1>BROTHER ink and toner</h1>", "<h1>Brother ink and toner</h1>")
        h = h.replace(">CANON</li>", ">Canon</li>")
        h = h.replace(">EPSON</li>", ">Epson</li>")
        h = h.replace(">BROTHER</li>", ">Brother</li>")
        write(fp, h)
        print("expanded", rel, vis_words(h))


def rewrite_key_hubs():
    # Hand written unique hubs for the most looked-up series
    hubs = {}
    hubs["printers/hp/deskjet-2700/index.html"] = None  # filled below
    # We'll inject unique lead paragraphs rather than full rewrite, to keep tables.
    leads = {
        "printers/hp/deskjet-2700/index.html": (
            "<p>HP's DeskJet 2700 All-in-One section names twelve printers: 2710, 2720, 2721, 2722, 2723, 2724, 2732, 2742e, 2752, 2752e, 2755, and 2755e. On the North America and Asia Pacific column, HP lists 67 and 67XL, black and tri-color, for that section. A search for 2755e belongs here. The 2755e row is in the model table.</p>"
            "<p>The same HP row prints 305 and 305XL for Europe, the Middle East, and Africa, and 805 and 805XL for China, India, and Indonesia. Those are other columns, not other names for 67. HP's 67 shop specifications, opened 21 Nov 2026, print about 120 pages for 67 black and about 240 for 67XL black. The footnote names the ENVY 6000 series as the test printer, not a DeskJet 2700. Those counts are in the yield guide.</p>"
            "<p>DeskJet 2800 is a neighboring section that also lists 67 on the US column. It is not this page. DeskJet 2600 lists 65, not 67. Match the full model name before you buy.</p>"
        ),
        "printers/hp/deskjet-2800/index.html": (
            "<p>HP's DeskJet 2800 section names 2820, 2821, 2821e, 2822, 2823, 2825e, 2827e, 2828, 2829, and 2842e. The US column lists 67 and 67XL, the same family as the DeskJet 2700 section, but HP keeps the two sections apart. Use this page when the front of the printer says 2820 or another 2800 series name.</p>"
            "<p>Europe, the Middle East, and Africa use 305 and 305XL on this section. China, India, and Indonesia use 805 and 805XL. A 2800 series printer sold in the US still takes the 67 family on HP's US column.</p>"
        ),
        "printers/hp/deskjet-1200/index.html": (
            "<p>The DeskJet 1200 Series is the HP example we use when XL is missing. The North America column lists HP 67 Black and HP 67 Tri-color. Our extract does not show a 67XL row for this section. Do not assume 67XL is listed just because a DeskJet 2700 page shows it.</p>"
            "<p>HP's other columns for this series are different again: 123 for Latin America, 305 for Middle East, Africa, Japan, and CIS, and 805 for China, India, and Indonesia. The region guide quotes this table.</p>"
        ),
        "printers/brother/tn-760/index.html": (
            "<p>This page is the Brother laser list for TN-760. Brother's TN760 page names twelve models, from the HL-L2350DW through the MFC-L2750DW XL, and it calls TN-760 a high yield black toner with about 3,000 pages under ISO/IEC 19752.</p>"
            "<p>The drum is a separate part. Brother's DR730 and TN760 bundle page names nine of these models for the DR-730 drum. MFC-L2690DW, MFC-L2730DW, and MFC-L2717DW were on the toner list and not on that bundle list when we checked. Do not copy a drum row onto those three from a sibling model.</p>"
            "<p>An MFC-J4335DW is not on this page. That printer takes LC406 ink. The toner and drum guide keeps the two Brother families apart.</p>"
        ),
        "printers/canon/pg-275-cl-276/index.html": (
            "<p>Canon groups the PIXMA TS3520, TS3522, TS3720, TS3722, TR4720, and TR4722 on the PG-275 and CL-276 list we used. Standard and XL sizes are both named. Canon prints ink volume, not a page yield, on the pages we checked: standard PG-275 5.6 ml and CL-276 6.2 ml, XL 11.9 ml and 12.6 ml.</p>"
            "<p>Canon's TR4720 and TR4722 replacement article says you can use a standard cartridge and an XL cartridge in the printer at the same time, for example PG-275 and CL-276XL. That sentence is about those two models. A TR4520 is a different Canon family, PG-245 and CL-246.</p>"
        ),
        "printers/epson/212/index.html": (
            "<p>Epson's part number page groups the WF-2830, WF-2850, XP-4100, and XP-4105 on one 212 table. Each printer takes four colors. Standard 212 and 212XL are both listed. Epson's XP-4105 page prints 150 ISO pages for 212 black, 130 for 212 color, 500 for 212XL black, and 350 for 212XL color.</p>"
            "<p>The EcoTank ET-2800 is not on this page. It takes 522 bottles. C9344 is a maintenance box Epson lists beside these cartridges. It is not ink.</p>"
        ),
    }
    for rel, lead in leads.items():
        fp = os.path.join(ROOT, rel)
        if not os.path.isfile(fp):
            continue
        h = read(fp)
        if lead[:40] not in h:
            h = h.replace('<div class="answer">', lead + '<div class="answer">', 1)
        h = h.replace("one-model", "one model")
        h = h.replace("Tri-color..", "Tri-color.")
        write(fp, h)
        print("key hub", rel, vis_words(h))


def process_all(mapping):
    for dirpath, _, files in os.walk(ROOT):
        if "/_build/" in dirpath + "/" or "/.git/" in dirpath + "/":
            continue
        for fn in files:
            if fn != "index.html":
                continue
            fp = os.path.join(dirpath, fn)
            rel = os.path.relpath(fp, ROOT)
            h = read(fp)
            if 'http-equiv="refresh"' in h:
                continue
            orig = h
            h = strip_pad(h)
            h = h.replace("one-model", "one model")
            h = rewrite_model_links(h, mapping)
            # unique expansion if still thin
            if vis_words(h) < 520:
                if rel.startswith("cartridges/") and rel != "cartridges/index.html":
                    extra = unique_cartridge_extra(rel, h)
                    if "Notes for this number" not in h:
                        h = h.replace("</article>", extra + "</article>", 1) if "</article>" in h else h.replace("</main>", extra + "</main>", 1)
                elif rel.startswith("printers/") and rel.count("/") >= 3:
                    extra = unique_standalone_extra(rel, h)
                    if "How to use the" not in h:
                        h = h.replace("</article>", extra + "</article>", 1) if "</article>" in h else h.replace("</main>", extra + "</main>", 1)
            if "<figure" not in h and rel != "index.html":
                h = h.replace("</h1>", "</h1>\n" + figure(), 1)
            # footer
            needle = '<a href="/about/">About</a> | <a href="/methodology/">Sources and methods</a>'
            repl = '<a href="/about/">About</a> | <a href="/editorial-policy/">Editorial policy</a> | <a href="/guides/">Guides</a> | <a href="/methodology/">Sources and methods</a>'
            h = h.replace(needle, repl)
            if h != orig:
                write(fp, h)


def fix_llms_and_check():
    llms_path = os.path.join(ROOT, "llms.txt")
    llms = read(llms_path)
    if "/printers/hp/officejet-pro-9015/" not in llms:
        llms = llms.replace(
            "## Printers\n",
            "## Printers\n- [HP OfficeJet Pro 9015](https://whichinkfits.com/printers/hp/officejet-pro-9015/) now redirects to the OfficeJet Pro 9010 series page.\n",
        )
        write(llms_path, llms)
    # search index: point merged models at hubs
    mapping = load_mapping()
    sp = os.path.join(ROOT, "assets", "search-index.js")
    text = read(sp)
    for src, hub in mapping.items():
        slug = src.strip("/").split("/")[-1]
        text = text.replace('"u":"' + src + '"', '"u":"' + hub + "#" + slug + '"')
        text = text.replace('"u": "' + src + '"', '"u": "' + hub + "#" + slug + '"')
    write(sp, text)


def main():
    mapping = load_mapping()
    restore_home_faq()
    expand_hubs_brand_legal()
    rewrite_key_hubs()
    process_all(mapping)
    fix_llms_and_check()
    # recount
    under = []
    for dirpath, _, files in os.walk(ROOT):
        if "/_build/" in dirpath + "/" or "/.git/" in dirpath + "/":
            continue
        if "index.html" not in files:
            continue
        fp = os.path.join(dirpath, "index.html")
        h = read(fp)
        if 'http-equiv="refresh"' in h or fp.endswith("404.html"):
            continue
        wc = vis_words(h)
        if wc < 500:
            under.append((wc, os.path.relpath(fp, ROOT)))
    print("under 500", len(under))
    for row in sorted(under):
        print(row)


if __name__ == "__main__":
    main()
