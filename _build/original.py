"""Original tools, curated cartridge notes, dataset, and coverage pages.

Facts here were checked 29 Dec 2026 against the manufacturer pages cited on
each page. No shelf price is stored. Where an HP shop page prints two yield
lines, both are quoted.
"""
import csv, json, os, re

import published_yields as PY

CHECKED = PY.CHECKED
CHECKED_H = PY.CHECKED_H

HP67_NOTE = (
    "HP's US shop pages, opened " + CHECKED_H + ", print about 120 pages for 67 black (3YM56AN) "
    "and about 240 for 67XL black (3YM57AN). The 67XL tri-color page (3YM58AN) prints about 200 pages. "
    "The 67 tri-color page (3YM55AN) prints both \"Page yield ~110 pages\" and \"Up to 100 pages.\" "
    "This site does not pick one of those two color figures. The footnotes say the test printer was the "
    "HP ENVY 6000 series, and that the average uses ISO/IEC 24711 or HP testing, with continuous printing."
)
HP64_NOTE = (
    "HP's US shop pages, opened " + CHECKED_H + ", print about 200 pages for 64 black (N9J90AN), "
    "about 600 for 64XL black (N9J92AN), about 165 for 64 tri-color (N9J89AN), and about 415 for "
    "64XL tri-color (N9J91AN). The shop price line on those pages reads $1.99 / month, which is an "
    "Instant Ink line, not a cartridge shelf price."
)
HP63_NOTE = (
    "HP's US shop pages, opened " + CHECKED_H + ", print about 120 pages for 63 black (F6U62AN). "
    "The 63 tri-color page (F6U61AN) prints both \"Page yield ~110 pages\" and \"Up to 100 pages.\" "
    "The 63XL black page (F6U64AN) prints both \"Page yield ~300 pages\" and \"Up to 480 pages.\" "
    "This site quotes both lines and does not choose between them. The 63XL tri-color shop address "
    "opened that day redirected to an ink listing and did not print a yield."
)
CANON245_NOTE = (
    "Canon's PIXMA TS302a support page, opened " + CHECKED_H + ", prints PG-245 / CL-246 standard "
    "at 180 black and 180 color pages, and XL at 300 and 300. The same cell prints PG-243 / CL-244 "
    "at 100 and 100. The cell does not itself say ISO. Canon's measurement page says the mixed-document "
    "yield is declared to ISO/IEC 24711."
)


def cartridge_extra(slug, E):
    notes = {
        "hp-67": (
            "<h2>Page yields HP prints for 67 and 67XL</h2><p>" + E(HP67_NOTE) + "</p>"
            "<p>HP 305 is the Europe, Middle East, and Africa number on the same DeskJet 2700 row, not another name for 67. "
            "See <a href=\"/cartridges/hp-305/\">HP 305 yields</a> and "
            "<a href=\"/guides/hp-cartridge-numbers-by-region/\">why HP numbers differ by country</a>.</p>"
            "<p>Genuine HP cartridges carry the HP chip. This site does not test remanufactured cartridges and does not say a clone will or will not print. "
            "HP Canada's ENVY 6055e page says only the original HP cartridges it lists can provide the results the printer was engineered to deliver. "
            "Read <a href=\"/guides/cartridge-rejected/\">why a printer may reject a cartridge</a>.</p>"
            "<p>To turn a yield into a cost, type the price you pay in the <a href=\"/tools/ink-cost/\">ink cost calculator</a>. "
            "For a subscription comparison, use the <a href=\"/tools/instant-ink-break-even/\">Instant Ink break-even tool</a>.</p>"
        ),
        "hp-64": (
            "<h2>Page yields HP prints for 64 and 64XL</h2><p>" + E(HP64_NOTE) + "</p>"
            "<p>The printer list on this page uses HP series names from the compatibility table, such as ENVY Photo 6200. "
            "Match the full model on the printer, then confirm the number on HP's page. "
            "<a href=\"/tools/ink-cost/\">Cost the yield</a> with the price on the box.</p>"
        ),
        "hp-63": (
            "<h2>Page yields HP prints for 63 and 63XL</h2><p>" + E(HP63_NOTE) + "</p>"
            "<p>Because two of those shop pages disagree with themselves, the calculator costs 63 black and leaves the conflicted rows blank.</p>"
        ),
        "canon-pg-245-cl-246": (
            "<h2>Page yields Canon prints for PG-245 and CL-246</h2><p>" + E(CANON245_NOTE) + "</p>"
            "<p>Canon's PG-245 shop compatibility list, as quoted on this site's earlier check, names iP2820, MG2420, MG2924, MG2920, MX492, MG3020, MG2525, TS3120, TS302, TS202, TR4520, and TS3320. "
            "The PIXMA MG3620 support page names PG-240 and CL-241, not PG-245. See <a href=\"/printers/canon/pixma-mg3620/\">PIXMA MG3620</a>.</p>"
            "<p>Canon says genuine Canon inks provide peak performance designed for compatible Canon printers. This site does not test remanufactured cartridges.</p>"
        ),
        "epson-702": (
            "<h2>Page yields Epson prints for 702 and 702XL</h2>"
            "<p>Epson's WorkForce Pro WF-3730 and WF-3720 pages, opened " + CHECKED_H + ", print replacement yields for 702 and 702XL. "
            "Standard 702 is black 350 and color 300. High-capacity 702XL is black 1,100 and color 950. "
            "The footnote says the counts are ISO/IEC 24711 tests in default mode, printing continuously, and that yields vary with the images, settings, temperature, and humidity. "
            "Epson prints one color number, not a separate count for cyan, magenta, and yellow. Both printer pages say the printer is designed for Epson cartridges only, not third-party cartridges or ink.</p>"
            "<p>Both printers were marked Discontinued on those Epson pages when opened. The yield lines were still printed.</p>"
        ),
        "brother-lc401": (
            "<h2>Page yields Brother prints for LC401</h2>"
            "<p>Brother's help answer on in-box ink, opened " + CHECKED_H + ", says replacement LC401BK, LC401C, LC401M, and LC401Y each yield up to 200 pages, and each LC401XL cartridge yields up to 500 pages, in accordance with ISO/IEC 24711. "
            "The same answer says the MFC-J1010DW and MFC-J1170DW ship with starter cartridges. "
            "Brother's MFC-J1010DW and MFC-J1170DW pages say to choose Brother Genuine LC401 or LC401XL replacement cartridges. Both printer pages were marked Discontinued when opened. "
            "The LC4014PKS pack page also names the MFC-J1800DW. That model does not have its own page here yet.</p>"
        ),
    }
    return notes.get(slug, "")


def _write_cost_data(root, printers, fams):
    path = os.path.join(root, "assets", "ink-cost-data.js")
    raw = open(path, encoding="utf-8").read()
    data = json.loads(raw[len("window.INK_COST="):].rstrip().rstrip(";"))
    # Keep the live calculator's existing yield set, then correct the HP 67 color conflict
    # and add families whose manufacturer pages printed a single count on 29 Dec 2026.
    hp67 = data["yields"].get("hp-67")
    if hp67:
        hp67["checked"] = CHECKED_H
        hp67["note"] = (
            "Rechecked 29 Dec 2026. HP still prints about 120 black pages for 67, about 240 for 67XL black, "
            "and about 200 for 67XL tri-color. The 67 tri-color shop page prints both ~110 and up to 100, "
            "so the standard color row is left out of the arithmetic."
        )
        std = hp67["sizes"].get("standard") or {}
        std.pop("color", None)
    data["yields"]["hp-64"] = {
        "kind": "cartridge", "color_model": "tri",
        "method": "HP approximate average, ISO/IEC 24711 or HP testing, continuous printing.",
        "checked": CHECKED_H,
        "note": "Counts from HP US shop pages opened 29 Dec 2026. The compatibility table does not print these yields.",
        "sizes": {
            "standard": {
                "label": "HP 64 standard",
                "black": {"sku": "64 Black", "pages": 200, "as_printed": "about 200 pages"},
                "color": {"sku": "64 Tri-color", "pages": 165, "as_printed": "about 165 pages"},
            },
            "xl": {
                "label": "HP 64XL",
                "black": {"sku": "64XL Black", "pages": 600, "as_printed": "about 600 pages"},
                "color": {"sku": "64XL Tri-color", "pages": 415, "as_printed": "about 415 pages"},
            },
        },
    }
    data["yields"]["hp-63"] = {
        "kind": "cartridge", "color_model": "tri",
        "method": "HP approximate average, as printed on the shop page.",
        "checked": CHECKED_H,
        "note": "Only 63 black has one count on the shop page opened 29 Dec 2026: about 120 pages. The 63 tri-color and 63XL black pages each print two different counts, so those rows are left out.",
        "sizes": {
            "standard": {
                "label": "HP 63 black only",
                "black": {"sku": "63 Black", "pages": 120, "as_printed": "about 120 pages"},
            }
        },
    }
    data["yields"]["epson-702"] = {
        "kind": "cartridge", "color_model": "cmy",
        "method": "ISO/IEC 24711 replacement yields, default mode, continuous printing.",
        "checked": CHECKED_H,
        "note": "Epson prints one color yield. The calculator repeats that color figure on cyan, magenta, and yellow.",
        "sizes": {
            "standard": {
                "label": "Epson 702 standard",
                "black": {"sku": "702 Black", "pages": 350, "as_printed": "350 ISO pages"},
                "cyan": {"sku": "702 Cyan", "pages": 300, "as_printed": "300 ISO pages"},
                "magenta": {"sku": "702 Magenta", "pages": 300, "as_printed": "300 ISO pages"},
                "yellow": {"sku": "702 Yellow", "pages": 300, "as_printed": "300 ISO pages"},
            },
            "xl": {
                "label": "Epson 702XL",
                "black": {"sku": "702XL Black", "pages": 1100, "as_printed": "1,100 ISO pages"},
                "cyan": {"sku": "702XL Cyan", "pages": 950, "as_printed": "950 ISO pages"},
                "magenta": {"sku": "702XL Magenta", "pages": 950, "as_printed": "950 ISO pages"},
                "yellow": {"sku": "702XL Yellow", "pages": 950, "as_printed": "950 ISO pages"},
            },
        },
    }
    data["yields"]["brother-lc401"] = {
        "kind": "cartridge", "color_model": "cmy",
        "method": "Approximate yields in accordance with ISO/IEC 24711.",
        "checked": CHECKED_H,
        "note": "Brother's help answer prints up to 200 pages for each standard LC401 cartridge and up to 500 for each LC401XL cartridge.",
        "sizes": {
            "standard": {
                "label": "Brother LC401 standard",
                "black": {"sku": "LC401BK", "pages": 200, "as_printed": "up to 200 pages"},
                "cyan": {"sku": "LC401C", "pages": 200, "as_printed": "up to 200 pages"},
                "magenta": {"sku": "LC401M", "pages": 200, "as_printed": "up to 200 pages"},
                "yellow": {"sku": "LC401Y", "pages": 200, "as_printed": "up to 200 pages"},
            },
            "xl": {
                "label": "Brother LC401XL",
                "black": {"sku": "LC401XLBK", "pages": 500, "as_printed": "up to 500 pages"},
                "cyan": {"sku": "LC401XLC", "pages": 500, "as_printed": "up to 500 pages"},
                "magenta": {"sku": "LC401XLM", "pages": 500, "as_printed": "up to 500 pages"},
                "yellow": {"sku": "LC401XLY", "pages": 500, "as_printed": "up to 500 pages"},
            },
        },
    }
    # Refresh family and printer lists from the current catalog so new models appear.
    families = []
    for slug, f in sorted(fams.items()):
        nice = f["brand"].upper() if f["brand"] != "hp" else "HP"
        # brand label
        label = {"hp": "HP", "canon": "Canon", "epson": "Epson", "brother": "Brother"}[f["brand"]]
        families.append({
            "id": slug,
            "name": label + " " + slug.split("-", 1)[1].upper(),
            "url": "/cartridges/" + slug + "/",
            "printers": ["/printers/" + b + "/" + sl + "/" for sl, _n, b in f["printers"]],
            "has_yield": slug in data["yields"],
        })
    printers_out = []
    for p in printers:
        fam_ids = []
        for g in p["groups"]:
            for r in g["supplies"]:
                if r["family"] not in fam_ids:
                    fam_ids.append(r["family"])
        printers_out.append({
            "id": p["brand"] + "/" + p["slug"],
            "name": p["name"],
            "url": "/printers/" + p["brand"] + "/" + p["slug"] + "/",
            "families": fam_ids,
        })
    data["families"] = families
    data["printers"] = printers_out
    open(path, "w", encoding="utf-8").write("window.INK_COST=" + json.dumps(data, ensure_ascii=False) + ";\n")


def write_dataset(root, printers):
    os.makedirs(os.path.join(root, "data"), exist_ok=True)
    csv_path = os.path.join(root, "data", "whichinkfits-supplies.csv")
    with open(csv_path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["brand", "printer", "printer_url", "sku", "color", "capacity", "yield_as_printed", "family", "source_url", "compatibility_checked", "yield_checked"])
        for p in printers:
            src = p["sources"][0][1] if p.get("sources") else ""
            for g in p["groups"]:
                for r in g["supplies"]:
                    w.writerow([
                        p["brand"], p["name"],
                        "https://whichinkfits.com/printers/" + p["brand"] + "/" + p["slug"] + "/",
                        r["sku"], r["color"], r["capacity"], r.get("yield_text") or "",
                        r["family"], src, "2026-11-16",
                        CHECKED if r.get("yield_checked") else "",
                    ])
    return csv_path


def pages(api, printers, fams):
    """Write tool, guide, dataset, and HP 305 pages. api is the build module."""
    E = api.E
    page = api.page
    write = api.write
    faq_html = api.faq_html
    faq_ld = api.faq_ld
    article_ld = api.article_ld
    sources_html = api.sources_html
    BRAND = api.BRAND

    def tool_page(path, title, desc, h1, inner, faqs, sources, crumb):
        body = (
            '<article class="prose wide"><h1>' + E(h1) + "</h1>"
            '<p class="sub">By ' + BRAND + " · Last verified " + CHECKED_H + "</p>"
            + inner
            + faq_html(faqs)
            + sources_html(sources, CHECKED_H)
            + '<p><a href="/tools/">All tools</a> · <a href="/guides/">Guides</a> · <a href="/cartridges/">Cartridges</a></p>'
            "</article>"
        )
        write(path, page(
            path, title, desc, body,
            [article_ld(h1, path, CHECKED), faq_ld(faqs)],
            [("/", "Home"), ("/tools/", "Tools"), (path, crumb)],
            lastmod=CHECKED,
        ))

    # Tools hub
    hub_faqs = [
        ("Which tool should I open?", "Use the ink cost calculator when you know the cartridge and the price you pay. Use the Instant Ink tool when you are comparing a subscription page price with cartridge prices. Use the yield ranking when you want the published page counts side by side."),
        ("Do the tools store a shop price?", "No. HP shop pages opened 29 Dec 2026 showed a $1.99 per month line beside the cartridge, which is not a shelf price. You type the price you pay."),
    ]
    hub_body = f'''<article class="prose"><h1>Ink tools</h1>
<p class="sub">By {BRAND} · Last verified {CHECKED_H}</p>
<div class="answer"><p>These tools use page yields the manufacturer prints. They do not invent a yield, and they do not keep a store price.</p></div>
<ul class="cards">
<li class="card"><h2><a href="/tools/ink-cost/">Ink cost per page</a></h2><p>Divide the price you pay by the published yield, for one setup or two.</p></li>
<li class="card"><h2><a href="/tools/instant-ink-break-even/">Instant Ink break-even</a></h2><p>Compare HP's monthly page plans with standard and XL cartridge prices you enter.</p></li>
<li class="card"><h2><a href="/tools/yield-ranking/">Published yield ranking</a></h2><p>Which listed printers use the higher published black yield, before any price is applied.</p></li>
</ul>
<p>The cartridge reject notes are a guide, not a calculator: <a href="/guides/cartridge-rejected/">why a printer may reject a cartridge</a>. The full supply table is on the <a href="/data/">dataset page</a>.</p>
{faq_html(hub_faqs)}
<p><a href="/">Home</a> · <a href="/methodology/">Sources and methods</a></p>
</article>'''
    write("/tools/", page(
        "/tools/", "Ink cost and yield tools",
        "Cost per page, Instant Ink break-even, and a ranking of published page yields.",
        hub_body, [article_ld("Ink tools", "/tools/", CHECKED), faq_ld(hub_faqs)],
        [("/", "Home"), ("/tools/", "Tools")], lastmod=CHECKED,
    ))

    cost_faqs = [
        ("Is HP 67XL worth it?", "Only if the price you pay for 67XL, divided by HP's approximate yield, is lower than the same division for standard 67. HP prints about 120 black pages for 67 and about 240 for 67XL. The 67 tri-color shop page prints both about 110 and up to 100, so that color row is left out of the arithmetic."),
        ("Why do I have to type the price?", "Cartridge prices go stale. On 29 Dec 2026 the HP US shop pages showed $1.99 per month beside the cartridge. That is an Instant Ink line, not the price of the cartridge in your hand."),
        ("Are these yields a promise of what my printer will do?", "No. The makers call the counts approximate. ISO tests use continuous printing. A printer that sits unused can spend extra ink on cleaning."),
    ]
    cost_inner = '''<div class="answer"><p>Pick a cartridge family or a printer. Type the price you pay and how many pages you print. The result is cost per page and a yearly consumables cost. Yields are approximate. This page does not store a shop price.</p></div>
<p>The calculator uses yields already quoted on this site, rechecked where noted on 29 Dec 2026. If a maker page did not print one clear count, the tool leaves that row blank.</p>
<link rel="stylesheet" href="/assets/ink-cost.css">
<form class="cost-form" id="ink-cost" novalidate>
<fieldset>
<legend>What to cost</legend>
<p class="choice"><label><input type="radio" name="pick" value="family" checked> Cartridge, toner, or bottle family</label>
<label><input type="radio" name="pick" value="printer"> Printer model</label></p>
<p id="family-wrap"><label for="family">Family</label>
<select id="family" name="family"></select></p>
<p id="printer-wrap" hidden><label for="printer">Printer</label>
<select id="printer" name="printer"></select></p>
<p id="family-from-printer" class="note" hidden></p>
<p id="catalog-links" class="note"></p>
</fieldset>
<div class="cost-sides">
<fieldset id="side-a">
<legend>Setup A</legend>
<p><label for="a-size">Size</label> <select id="a-size" name="a-size"></select></p>
<div id="a-prices" class="price-grid"></div>
<p><label for="a-printer-price">Printer price, if you want a break-even (optional)</label>
<input id="a-printer-price" name="a-printer-price" type="number" min="0" step="0.01" inputmode="decimal" placeholder="Leave blank to skip"></p>
</fieldset>
<fieldset id="side-b">
<legend>Setup B, for a comparison</legend>
<p><label><input type="checkbox" id="compare" name="compare" checked> Compare a second setup</label></p>
<div id="b-fields">
<p class="choice"><label><input type="radio" name="b-pick" value="same" checked> Same family, other size</label>
<label><input type="radio" name="b-pick" value="other"> Another family or printer</label></p>
<p id="b-family-wrap" hidden><label for="b-family">Family for setup B</label>
<select id="b-family" name="b-family"></select></p>
<p><label for="b-size">Size</label> <select id="b-size" name="b-size"></select></p>
<div id="b-prices" class="price-grid"></div>
<p><label for="b-printer-price">Printer price for setup B (optional)</label>
<input id="b-printer-price" name="b-printer-price" type="number" min="0" step="0.01" inputmode="decimal" placeholder="Leave blank to skip"></p>
</div>
</fieldset>
</div>
<fieldset>
<legend>How much you print</legend>
<p><label for="ppm">Pages per month</label>
<input id="ppm" name="ppm" type="number" min="1" step="1" inputmode="numeric" value="100"></p>
<p><label for="color-share">Share of those pages that use color ink (%)</label>
<input id="color-share" name="color-share" type="number" min="0" max="100" step="1" inputmode="numeric" value="20"></p>
<p><label><input type="checkbox" id="black-on-color" checked> Count black ink on color pages when black is a separate supply</label></p>
</fieldset>
<p class="cost-actions"><button class="btn" type="submit">Estimate cost</button>
<button class="btn" type="button" id="share-link">Copy shareable link</button></p>
<p id="cost-status" class="note" role="status"></p>
</form>
<section id="cost-results" class="cost-results" hidden aria-live="polite"></section>
<h2>How the arithmetic works</h2>
<p>Mono cost per page is the black supply price divided by the black yield. Color cost per page is the color supply price divided by the color yield. Where cyan, magenta, and yellow are separate cartridges, the color figure adds those three cartridge costs. Yearly cost uses pages per month times 12.</p>
<p>ISO/IEC 24711 is the inkjet method most of these footnotes name. Brother toner uses ISO/IEC 19752. HP says the 67 average uses ISO/IEC 24711 or HP testing. Either way, the count is approximate.</p>
<script src="/assets/ink-cost-data.js"></script>
<script src="/assets/ink-cost.js" defer></script>'''
    # page() already closes body scripts; extra scripts inside article are fine.
    tool_page(
        "/tools/ink-cost/",
        "Ink cost per page calculator",
        "Divide the cartridge price you pay by the page yield the manufacturer prints.",
        "Ink cost per page from the yield the maker prints",
        cost_inner, cost_faqs,
        PY.SOURCES["hp-67"] + PY.SOURCES["hp-64"] + [
            ("Canon Support for PIXMA TS302a", "https://www.usa.canon.com/support/p/pixma-ts302a-wireless-inkjet-home-printer"),
            ("Epson WorkForce Pro WF-3730", "https://epson.com/For-Home/Printers/Inkjet/WorkForce-Pro-WF-3730-All-in-One-Printer/p/C11CH04201"),
            ("Brother LC401 yield answer", "https://help.brother-usa.com/app/answers/detail/a_id/182765/~/up-to-1-year-of-ink-in-box-calculation"),
        ],
        "Ink cost",
    )

    be_faqs = [
        ("What Instant Ink prices does this tool use?", "HP's US Instant Ink plans page, opened 29 Dec 2026, listed monthly plans at $1.99 for 10 pages, $5.99 for 50, $8.49 for 100, $16.99 for 300, and $32.99 for 700. Yearly plans started at $20.99 for 120 pages. Pay As You Print listed $5.49 for a 20-page set and $19.99 for a 75-page set."),
        ("Does a color page cost more on Instant Ink?", "HP's plans page says every page costs the same, whether the page is color or black and white. The plan is a page count, not an ink amount."),
        ("What happens to the cartridges if I cancel?", "HP's Instant Ink terms, already quoted on the Instant Ink guide, say HP remotely disables the subscription cartridges after the plan ends. This tool does not change that rule."),
    ]
    be_inner = '''<div class="answer"><p>Enter how many pages you print in a month, the share that use color, and the cartridge prices you pay. The tool compares that cartridge cost with the HP Instant Ink monthly plan that covers those pages, using the plan prices HP printed on 29 Dec 2026.</p></div>
<form class="cost-form" id="break-even">
<p><label for="be-pages">Pages per month</label> <input id="be-pages" type="number" min="1" step="1" value="100"></p>
<p><label for="be-color">Share of pages that use color (%)</label> <input id="be-color" type="number" min="0" max="100" value="20"></p>
<p><label for="be-black-price">Black cartridge price</label> <input id="be-black-price" type="number" min="0" step="0.01"></p>
<p><label for="be-black-yield">Black cartridge yield, as printed</label> <input id="be-black-yield" type="number" min="1" step="1" value="120"></p>
<p><label for="be-color-price">Color cartridge price</label> <input id="be-color-price" type="number" min="0" step="0.01"></p>
<p><label for="be-color-yield">Color cartridge yield, as printed</label> <input id="be-color-yield" type="number" min="1" step="1" value="200"></p>
<p><label for="be-xl-black-price">XL black price (optional)</label> <input id="be-xl-black-price" type="number" min="0" step="0.01"></p>
<p><label for="be-xl-black-yield">XL black yield</label> <input id="be-xl-black-yield" type="number" min="1" step="1" value="240"></p>
<p><label for="be-xl-color-price">XL color price (optional)</label> <input id="be-xl-color-price" type="number" min="0" step="0.01"></p>
<p><label for="be-xl-color-yield">XL color yield</label> <input id="be-xl-color-yield" type="number" min="1" step="1" value="200"></p>
<p><button class="btn" type="submit">Compare with Instant Ink</button></p>
</form>
<section id="be-results" class="cost-results" hidden aria-live="polite"></section>
<h2>Plan prices used</h2>
<p>HP's US plans page, opened 29 Dec 2026: 10 pages $1.99 a month, 50 pages $5.99, 100 pages $8.49, 300 pages $16.99, 700 pages $32.99. The tool picks the smallest monthly plan that covers the pages you enter. It does not add overage packs. If you print more than 700 pages, it says the listed plans do not cover that month.</p>
<p>Default yields are HP 67 black at about 120 pages and 67XL black at about 240, and 67XL tri-color at about 200. Change the yield boxes if your cartridge page prints a different count. Do not enter a color yield for standard HP 67 tri-color unless you have chosen which of HP's two printed lines you are using.</p>
<p>Read the plan rules on the <a href="/guides/hp-instant-ink/">Instant Ink guide</a>.</p>
<script>
(function () {
  var plans = [[10, 1.99], [50, 5.99], [100, 8.49], [300, 16.99], [700, 32.99]];
  var form = document.getElementById("break-even");
  if (!form) return;
  function n(id) { var v = parseFloat(document.getElementById(id).value); return isFinite(v) ? v : NaN; }
  function money(v) { return "$" + v.toFixed(2); }
  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    var pages = n("be-pages"), share = n("be-color") / 100;
    var bp = n("be-black-price"), by = n("be-black-yield"), cp = n("be-color-price"), cy = n("be-color-yield");
    var box = document.getElementById("be-results");
    if (!(pages > 0) || !(by > 0) || !(cy > 0) || !(bp >= 0) || !(cp >= 0)) {
      box.hidden = false; box.textContent = "Enter pages, yields, and the two standard cartridge prices."; return;
    }
    var colorPages = pages * share, blackPages = pages;
    var std = (blackPages / by) * bp + (colorPages / cy) * cp;
    var plan = null;
    for (var i = 0; i < plans.length; i++) { if (pages <= plans[i][0]) { plan = plans[i]; break; } }
    var html = "<h2>Result</h2><p>Standard cartridges: " + money(std) + " a month at the prices and yields you entered.</p>";
    var xbp = n("be-xl-black-price"), xby = n("be-xl-black-yield"), xcp = n("be-xl-color-price"), xcy = n("be-xl-color-yield");
    if (xbp >= 0 && xcp >= 0 && xby > 0 && xcy > 0) {
      var xl = (blackPages / xby) * xbp + (colorPages / xcy) * xcp;
      html += "<p>XL cartridges: " + money(xl) + " a month.</p>";
    }
    if (!plan) html += "<p>Those pages are above the 700-page monthly plan HP listed. This tool does not price overage sets.</p>";
    else html += "<p>Instant Ink: the " + plan[0] + "-page monthly plan was " + money(plan[1]) + " on HP's plans page. HP counts a color page and a black page the same.</p>";
    html += "<p>This is arithmetic on the numbers you typed and the plan prices quoted above. It is not a prediction of your printer.</p>";
    box.hidden = false; box.innerHTML = html;
  });
})();
</script>'''
    tool_page(
        "/tools/instant-ink-break-even/",
        "Instant Ink vs cartridge break-even",
        "Compare HP Instant Ink monthly plan prices with the cartridge prices you pay.",
        "Instant Ink, standard cartridges, or XL: the monthly break-even",
        be_inner, be_faqs,
        [
            ("HP Instant Ink plans", "https://www.hp.com/us-en/subscriptions/instant-ink/plans.html"),
            ("HP Instant Ink", "https://instantink.hpconnected.com/us/en/l/v2"),
            ("HP 67 Black Original Ink Cartridge, 3YM56AN", "https://www.hp.com/us-en/shop/pdp/hp-67-black-original-ink-cartridge"),
        ],
        "Instant Ink break-even",
    )

    # Yield ranking from catalog rows that have a single numeric black yield.
    rows = []
    for p in printers:
        best = None
        for g in p["groups"]:
            for r in g["supplies"]:
                if (r.get("color") or "").lower() != "black":
                    continue
                pages_n = PY.numeric_pages(r.get("yield_text") or "")
                if pages_n is None:
                    continue
                if best is None or pages_n > best[0]:
                    best = (pages_n, r["sku"], r.get("yield_text"), r["family"])
        if best:
            rows.append((best[0], p, best))
    rows.sort(key=lambda x: (-x[0], x[1]["name"]))
    rank_rows = "".join(
        "<tr><td>" + E(p["name"]) + "</td><td>" + E(best[1]) + "</td><td>" + E(best[2]) + "</td><td><a href=\"/printers/" + p["brand"] + "/" + p["slug"] + "/\">Model page</a></td></tr>"
        for _n, p, best in rows[:40]
    )
    rank_faqs = [
        ("Is a higher page yield the cheapest ink?", "Not by itself. Cost per page is the price you pay divided by the yield. A high yield cartridge can still cost more per page if its price is high enough. This ranking shows published black yields only."),
        ("Why are some printers missing?", "A printer appears only when a manufacturer page quoted on this site prints one clear black yield. Conflicted HP shop lines are left out."),
    ]
    rank_inner = (
        '<div class="answer"><p>This list ranks printers already on this site by the highest single black page yield a manufacturer page prints for a supply that printer uses. It is not a price ranking.</p></div>'
        "<p>Showing up to 40 models with a clear published black yield, checked " + CHECKED_H + " where the yield was added in this update. Enter prices in the <a href=\"/tools/ink-cost/\">cost calculator</a> to turn a yield into a cost.</p>"
        '<div class="tablewrap"><table class="list"><thead><tr><th>Printer</th><th>Black supply</th><th>Published yield</th><th>Page</th></tr></thead><tbody>'
        + rank_rows + "</tbody></table></div>"
    )
    tool_page(
        "/tools/yield-ranking/",
        "Printers ranked by published black yield",
        "Printers on this site ranked by the black page yield the manufacturer prints.",
        "Which listed printers have the higher published black yield",
        rank_inner, rank_faqs,
        [
            ("HP 64XL High Yield Black Original Ink Cartridge, N9J92AN", "https://www.hp.com/us-en/shop/pdp/hp-64xl-high-yield-black-original-ink-cartridge"),
            ("Epson WorkForce Pro WF-3730", "https://epson.com/For-Home/Printers/Inkjet/WorkForce-Pro-WF-3730-All-in-One-Printer/p/C11CH04201"),
            ("Brother LC401 yield answer", "https://help.brother-usa.com/app/answers/detail/a_id/182765/~/up-to-1-year-of-ink-in-box-calculation"),
        ],
        "Yield ranking",
    )

    # HP 305 curated page
    region_models = []
    for p in printers:
        if p["brand"] != "hp":
            continue
        blob = " ".join(
            (r.get("text") or "")
            for g in p["groups"]
            for r in (g.get("regions") or [])
        )
        if re.search(r"\b305\b", blob):
            region_models.append(p)
    links = "".join(
        '<li><a href="/printers/hp/' + p["slug"] + '/">' + E(p["name"]) + "</a></li>"
        for p in region_models
    )
    faqs305 = [
        ("Is HP 305 the same cartridge as HP 67?", "No. On HP's DeskJet 2700 compatibility row, the North America column prints 67 and 67XL, and the Europe, Middle East, and Africa column prints 305 and 305XL. Buy the number for the region where the printer was sold."),
        ("What page yield does HP print for 305?", "HP Store UK, opened 29 Dec 2026, prints about 120 pages for 305 black, about 100 for 305 tri-color, about 300 for 305XL black, and about 300 for 305XL tri-color. The footnote names the ENVY 6000 series and ISO/IEC 24711 or HP testing."),
        ("Does this page list every 305 printer?", "No. It lists HP models already on this site whose extracted region column mentions 305. Confirm the number on HP's page for the printer in front of you."),
    ]
    body305 = f'''<article class="prose wide"><h1>HP 305 cartridges: UK yields, and why they are not HP 67</h1>
<p class="sub">By {BRAND} · Last verified {CHECKED_H}</p>
<div class="answer"><p><strong>HP 305 is a regional number.</strong> HP Store UK prints about 120 pages for 305 black and about 300 for 305XL black. The US column on the same HP row often prints 67 instead.</p></div>
<div class="tablewrap"><table class="list"><thead><tr><th>Cartridge</th><th>Part</th><th>Yield as printed</th><th>UK shop price on {CHECKED_H}</th></tr></thead><tbody>
<tr><td>HP 305 Black</td><td>3YM61AE</td><td>About 120 pages</td><td>£13.99</td></tr>
<tr><td>HP 305 Tri-color</td><td>3YM60AE</td><td>About 100 pages</td><td>£13.99</td></tr>
<tr><td>HP 305XL Black</td><td>3YM62AE</td><td>About 300 pages</td><td>£25.99</td></tr>
<tr><td>HP 305XL Tri-color</td><td>3YM63AE</td><td>About 300 pages</td><td>£23.99</td></tr>
</tbody></table></div>
<p>Those sterling prices are what the HP Store UK pages displayed on {CHECKED_H}. They are not US prices, and they can change. The yield footnote on each page says the test printer was the HP ENVY 6000 All-in-One series, and that the average is based on ISO/IEC 24711 or HP testing methodology and continuous printing.</p>
<p>305XL black at about 300 pages is not twice 305 black at about 120. On these UK pages the high-yield black jump is larger than the HP 67 black jump from about 120 to about 240. That comparison uses the printed yields only.</p>
<h2>Models on this site whose HP region column mentions 305</h2>
<p>{len(region_models)} model pages. Open the model and read the region table before you buy.</p>
<ul class="cols">{links}</ul>
{faq_html(faqs305)}
{sources_html(PY.SOURCES["hp-305"] + [("Which cartridges work with my HP printer?", "https://support.hp.com/us-en/document/ish_2405837-1980674-16")], CHECKED_H)}
<p><a href="/cartridges/hp-67/">HP 67</a> · <a href="/guides/hp-cartridge-numbers-by-region/">HP numbers by country</a> · <a href="/cartridges/">All cartridges</a></p>
</article>'''
    write("/cartridges/hp-305/", page(
        "/cartridges/hp-305/",
        "HP 305 cartridges: UK yields, not HP 67",
        "HP Store UK prints about 120 pages for 305 black and about 300 for 305XL. 305 is not HP 67.",
        body305,
        [article_ld("HP 305 cartridges", "/cartridges/hp-305/", CHECKED), faq_ld(faqs305)],
        [("/", "Home"), ("/cartridges/", "Cartridges"), ("/cartridges/hp-305/", "HP 305")],
        lastmod=CHECKED,
    ))

    rej_faqs = [
        ("Should I update printer firmware to make a cartridge work?", "Follow the printer maker's own support steps for a cartridge the printer does not recognize. This guide does not give firmware bypass steps."),
        ("Can a US cartridge be used in a printer sold in Europe?", "HP prints different cartridge numbers by region. A 67 cartridge is not the number HP lists for the Europe column that prints 305. Match the region column for the printer."),
        ("Are setup cartridges the same as replacement cartridges?", "Brother says the MFC-J1010DW and MFC-J1170DW ship with starter cartridges. Epson says part of the ink in the included cartridges is used for printer startup. A starter cartridge is not a second yield figure for the replacement pack."),
    ]
    rej_body = f'''<article class="prose"><h1>Why a printer may reject a cartridge</h1>
<p class="sub">By {BRAND} · Last verified {CHECKED_H}</p>
<div class="answer"><p><strong>Start with the number on the cartridge and the number the maker lists for that printer and region.</strong> A reject message is often a mismatch, a chip the printer does not accept, or a setup cartridge, not a reason to force a different number.</p></div>
<h2>HP</h2>
<p>HP's compatibility table prints one cartridge family for North America and a different family for other regions. A DeskJet 2755e row lists 67 and 67XL for North America and Asia Pacific, and 305 and 305XL for Europe, the Middle East, and Africa. A 305 cartridge is the wrong number for a US 2755e, even if the plastic looks similar.</p>
<p>HP Canada's ENVY 6055e ink page says only the original HP cartridges it lists can provide the results the printer was engineered to deliver. That page is about original HP supplies. It is not a set of steps for making another cartridge work.</p>
<p>HP Instant Ink cartridges are a separate supply. HP's terms say those cartridges work with the enrolled printer and that HP disables them after the plan ends. A subscription cartridge is not the retail 67 or 64 number on the compatibility table.</p>
<h2>Canon</h2>
<p>Canon's PIXMA MG3620 support page lists PG-240, PG-240XL, PG-240XXL, CL-241, and CL-241XL. Canon's PG-245 shop list names other PIXMA models. A PG-245 cartridge is not the number Canon prints for the MG3620. Canon's replacement article for the MG3620 says the printer cannot print unless both the color and black cartridges are installed, and that a used cartridge may not be able to notify you when it needs replacement.</p>
<p>Canon says genuine Canon inks provide peak performance designed for compatible Canon printers.</p>
<h2>Epson</h2>
<p>Epson's WF-3730 and WF-3720 pages say the printer is designed for use with Epson cartridges only, not third-party cartridges or ink. Epson's XP-4105 page, already quoted on this site, says other brands may not function properly even if they are described as compatible. Epson also says part of the ink from the included cartridges is used for printer startup.</p>
<h2>Brother</h2>
<p>Brother's TN760 page says Brother strongly recommends Brother Genuine toner and that non-genuine toner could cause damage the limited warranty may not cover. Brother's MFC-J1010DW page says to choose Brother Genuine LC401 or LC401XL replacement cartridges. The in-box yield answer says those models ship with starter cartridges.</p>
<h2>What to check, in order</h2>
<ol>
<li>Read the model name on the printer and open that model page.</li>
<li>Read the number on the cartridge, including XL or a region number such as 305.</li>
<li>If the printer was bought in another country, read the region column, not only the US column.</li>
<li>Confirm the number on the manufacturer page linked from the model page.</li>
<li>If the number matches and the printer still rejects the cartridge, use the maker's support page for that model. This site does not publish chip or firmware workarounds.</li>
</ol>
{faq_html(rej_faqs)}
{sources_html([
    ("Which cartridges work with my HP printer?", "https://support.hp.com/us-en/document/ish_2405837-1980674-16"),
    ("HP ENVY 6055e printer ink, HP Canada", "https://www.hp.com/ca-en/shop/offer.aspx?lang=en-CA&p=hp-envy-6055e-printer-ink-cartridges"),
    ("Canon Support for PIXMA MG3620", "https://www.usa.canon.com/support/p/pixma-mg3620"),
    ("Replace the ink cartridge in a PIXMA MG3620", "https://support.usa.canon.com/kb/s/article/ART162759"),
    ("Epson WorkForce Pro WF-3730", "https://epson.com/For-Home/Printers/Inkjet/WorkForce-Pro-WF-3730-All-in-One-Printer/p/C11CH04201"),
    ("Brother MFC-J1010DW", "https://www.brother-usa.com/p/inkjet-printers/MFCJ1010DW"),
    ("Brother TN760 high yield toner", "https://www.brother-usa.com/p/ink-toner/TN760"),
], CHECKED_H)}
<p><a href="/guides/">All guides</a> · <a href="/guides/hp-cartridge-numbers-by-region/">HP numbers by country</a> · <a href="/guides/hp-instant-ink/">HP Instant Ink</a></p>
</article>'''
    write("/guides/cartridge-rejected/", page(
        "/guides/cartridge-rejected/",
        "Why a printer may reject a cartridge",
        "Check the cartridge number, the region column, setup cartridges, and the maker's own supply notes.",
        rej_body,
        [article_ld("Why a printer may reject a cartridge", "/guides/cartridge-rejected/", CHECKED), faq_ld(rej_faqs)],
        [("/", "Home"), ("/guides/", "Guides"), ("/guides/cartridge-rejected/", "Cartridge rejected")],
        lastmod=CHECKED,
    ))

    data_faqs = [
        ("What is in the CSV?", "One row per printer and supply already listed on this site: brand, model, cartridge number, color, size, published yield when we have one, and the manufacturer source URL."),
        ("Can I treat a blank yield as zero?", "No. A blank yield means the manufacturer pages quoted here did not print one clear count."),
    ]
    data_body = f'''<article class="prose"><h1>Supply dataset</h1>
<p class="sub">By {BRAND} · Last verified {CHECKED_H}</p>
<div class="answer"><p>Download the compatibility rows this site already publishes, including the page yields filled in from manufacturer cartridge pages on {CHECKED_H}.</p></div>
<p><a href="/data/whichinkfits-supplies.csv">Download whichinkfits-supplies.csv</a></p>
<p>Compatibility rows were checked against manufacturer lists on 16 Nov 2026. Yield cells added or corrected on {CHECKED_H} carry that date in the yield_checked column. A conflicted HP shop line is stored as printed, not reduced to one number.</p>
{faq_html(data_faqs)}
<p><a href="/tools/">Tools</a> · <a href="/methodology/">Sources and methods</a></p>
</article>'''
    write("/data/", page(
        "/data/", "Printer supply dataset CSV",
        "Download the printer and cartridge rows on Which Ink Fits, with published yields where the maker prints one.",
        data_body,
        [article_ld("Supply dataset", "/data/", CHECKED), faq_ld(data_faqs)],
        [("/", "Home"), ("/data/", "Dataset")],
        lastmod=CHECKED,
    ))


def apply(api, printers, fams):
    _write_cost_data(api.ROOT, printers, fams)
    write_dataset(api.ROOT, printers)
    pages(api, printers, fams)
    for slug in ("hp-67", "hp-64", "hp-63", "canon-pg-245-cl-246", "epson-702", "brother-lc401"):
        fp = os.path.join(api.ROOT, "cartridges", slug, "index.html")
        if os.path.isfile(fp):
            html = open(fp, encoding="utf-8").read()
            html = html.replace("Last verified 16 Nov 2026", "Last verified " + CHECKED_H, 1)
            open(fp, "w", encoding="utf-8").write(html)
    index_path = os.path.join(api.ROOT, "assets", "search-index.js")
    raw = open(index_path, encoding="utf-8").read()
    rows = json.loads(raw[len("window.INK_INDEX="):].rstrip().rstrip(";"))
    extra = [
        {"n": "Ink cost calculator", "u": "/tools/ink-cost/", "t": "Tool", "k": "inkcostcalculatorcostperpage"},
        {"n": "Instant Ink break-even", "u": "/tools/instant-ink-break-even/", "t": "Tool", "k": "instantinkbreakeven"},
        {"n": "Published yield ranking", "u": "/tools/yield-ranking/", "t": "Tool", "k": "yieldrankingcheapest"},
        {"n": "HP 305 cartridges", "u": "/cartridges/hp-305/", "t": "Cartridge", "k": "hp305"},
        {"n": "Cartridge rejected", "u": "/guides/cartridge-rejected/", "t": "Guide", "k": "cartridgerejectedfirmwarechipregion"},
        {"n": "Supply dataset", "u": "/data/", "t": "Data", "k": "datasetcsvdownload"},
    ]
    rows.extend(extra)
    open(index_path, "w", encoding="utf-8").write("window.INK_INDEX=" + json.dumps(rows, ensure_ascii=False) + ";\n")
