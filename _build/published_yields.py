"""Published page yields from manufacturer cartridge or printer pages.

Checked 29 Dec 2026. A row is filled only when the cited page prints a count.
If the same HP shop page prints two different counts, the cell quotes both and
the calculator does not pick one.
"""

CHECKED = "2026-12-29"
CHECKED_H = "29 Dec 2026"

# (brand, sku, color, capacity) -> yield text shown in the table.
# color is matched case-insensitively. capacity is standard or high yield.
YIELDS = {
    ("hp", "67", "black", "standard"): "About 120 pages",
    ("hp", "67XL", "black", "high yield"): "About 240 pages",
    ("hp", "67", "tri-color", "standard"): "Shop page prints both ~110 and up to 100",
    ("hp", "67XL", "tri-color", "high yield"): "About 200 pages",
    ("hp", "64", "black", "standard"): "About 200 pages",
    ("hp", "64XL", "black", "high yield"): "About 600 pages",
    ("hp", "64", "tri-color", "standard"): "About 165 pages",
    ("hp", "64XL", "tri-color", "high yield"): "About 415 pages",
    ("hp", "63", "black", "standard"): "About 120 pages",
    ("hp", "63XL", "black", "high yield"): "Shop page prints both ~300 and up to 480",
    ("hp", "63", "tri-color", "standard"): "Shop page prints both ~110 and up to 100",
    ("canon", "PG-245", "black", "standard"): "180 pages",
    ("canon", "PG-245XL", "black", "high yield"): "300 pages",
    ("canon", "CL-246", "color", "standard"): "180 pages",
    ("canon", "CL-246XL", "color", "high yield"): "300 pages",
    ("canon", "PG-243", "black", "standard"): "100 pages",
    ("canon", "CL-244", "color", "standard"): "100 pages",
    ("epson", "702", "black", "standard"): "350 ISO pages",
    ("epson", "702", "cyan", "standard"): "300 ISO pages",
    ("epson", "702", "magenta", "standard"): "300 ISO pages",
    ("epson", "702", "yellow", "standard"): "300 ISO pages",
    ("epson", "702XL", "black", "high yield"): "1,100 ISO pages",
    ("epson", "702XL", "cyan", "high yield"): "950 ISO pages",
    ("epson", "702XL", "magenta", "high yield"): "950 ISO pages",
    ("epson", "702XL", "yellow", "high yield"): "950 ISO pages",
    ("brother", "LC401BK", "black", "standard"): "Up to 200 pages",
    ("brother", "LC401C", "cyan", "standard"): "Up to 200 pages",
    ("brother", "LC401M", "magenta", "standard"): "Up to 200 pages",
    ("brother", "LC401Y", "yellow", "standard"): "Up to 200 pages",
    ("brother", "LC401XLBK", "black", "high yield"): "Up to 500 pages",
    ("brother", "LC401XLC", "cyan", "high yield"): "Up to 500 pages",
    ("brother", "LC401XLM", "magenta", "high yield"): "Up to 500 pages",
    ("brother", "LC401XLY", "yellow", "high yield"): "Up to 500 pages",
}

SOURCES = {
    "hp-67": [
        ("HP 67 Black Original Ink Cartridge, 3YM56AN", "https://www.hp.com/us-en/shop/pdp/hp-67-black-original-ink-cartridge"),
        ("HP 67XL High Yield Black Original Ink Cartridge, 3YM57AN", "https://www.hp.com/us-en/shop/pdp/hp-67xl-high-yield-black-original-ink-cartridge"),
        ("HP 67 Tri-color Original Ink Cartridge, 3YM55AN", "https://www.hp.com/us-en/shop/pdp/hp-67-tri-color-original-ink-cartridge"),
        ("HP 67XL High Yield Tri-color Original Ink Cartridge, 3YM58AN", "https://www.hp.com/us-en/shop/pdp/hp-67xl-high-yield-tri-color-original-ink-cartridge"),
    ],
    "hp-64": [
        ("HP 64 Black Original Ink Cartridge, N9J90AN", "https://www.hp.com/us-en/shop/pdp/hp-64-black-original-ink-cartridge"),
        ("HP 64XL High Yield Black Original Ink Cartridge, N9J92AN", "https://www.hp.com/us-en/shop/pdp/hp-64xl-high-yield-black-original-ink-cartridge"),
        ("HP 64 Tri-color Original Ink Cartridge, N9J89AN", "https://www.hp.com/us-en/shop/pdp/hp-64-tri-color-original-ink-cartridge"),
        ("HP 64XL High Yield Tri-color Original Ink Cartridge, N9J91AN", "https://www.hp.com/us-en/shop/pdp/hp-64xl-high-yield-tri-color-original-ink-cartridge"),
    ],
    "hp-63": [
        ("HP 63 Black Original Ink Cartridge, F6U62AN", "https://www.hp.com/us-en/shop/pdp/hp-63-black-original-ink-cartridge"),
        ("HP 63XL High Yield Black Original Ink Cartridge, F6U64AN", "https://www.hp.com/us-en/shop/pdp/hp-63xl-high-yield-black-original-ink-cartridge"),
        ("HP 63 Tri-color Original Ink Cartridge, F6U61AN", "https://www.hp.com/us-en/shop/pdp/hp-63-tri-color-original-ink-cartridge"),
    ],
    "hp-305": [
        ("HP 305 Black Original Ink Cartridge, HP Store UK", "https://www.hp.com/gb-en/shop/products/supplies/hp-305-black-original-ink-cartridge-3ym61ae-ls1"),
        ("HP 305XL High Yield Black Original Ink Cartridge, HP Store UK", "https://www.hp.com/gb-en/shop/products/supplies/hp-305xl-high-yield-black-original-ink-cartridge-3ym62ae-ls1"),
        ("HP 305 Tri-color Original Ink Cartridge, HP Store UK", "https://www.hp.com/gb-en/shop/products/supplies/hp-305-tri-color-original-ink-cartridge-3ym60ae-ls1"),
        ("HP 305XL High Yield Tri-color Original Ink Cartridge, HP Store UK", "https://www.hp.com/gb-en/shop/products/supplies/hp-305xl-high-yield-tri-color-original-ink-cartridge-3ym63ae-ls1"),
    ],
    "canon-pg-245-cl-246": [
        ("Canon Support for PIXMA TS302a", "https://www.usa.canon.com/support/p/pixma-ts302a-wireless-inkjet-home-printer"),
        ("How Page Yields Are Measured, Canon U.S.A.", "https://www.usa.canon.com/printers/inkjet-page-yields/page-measure"),
    ],
    "epson-702": [
        ("Epson WorkForce Pro WF-3730", "https://epson.com/For-Home/Printers/Inkjet/WorkForce-Pro-WF-3730-All-in-One-Printer/p/C11CH04201"),
        ("Epson WorkForce Pro WF-3720", "https://epson.com/For-Work/Printers/Inkjet/WorkForce-Pro-WF-3720-All-in-One-Printer/p/C11CF24201"),
    ],
    "brother-lc401": [
        ("Brother Up to 1 Year of Ink in-box calculation", "https://help.brother-usa.com/app/answers/detail/a_id/182765/~/up-to-1-year-of-ink-in-box-calculation"),
        ("Brother MFC-J1010DW", "https://www.brother-usa.com/p/inkjet-printers/MFCJ1010DW"),
        ("Brother MFC-J1170DW", "https://www.brother-usa.com/p/inkjet-printers/MFCJ1170DW"),
    ],
}


def fill(brand, row):
    """Return a copy of row with yield_text filled when a published count exists."""
    out = dict(row)
    if out.get("yield_text"):
        sku = (out.get("sku") or "").replace(" ", "")
        if sku.startswith("702") or sku.startswith("LC401") or sku in ("PG-245", "PG-245XL", "CL-246", "CL-246XL", "PG-243", "CL-244"):
            out["yield_checked"] = CHECKED_H
        return out
    key = (
        brand,
        (out.get("sku") or "").replace(" ", ""),
        (out.get("color") or "").strip().lower(),
        (out.get("capacity") or "standard"),
    )
    text = YIELDS.get(key)
    if text:
        out["yield_text"] = text
        out["yield_checked"] = CHECKED_H
    return out


def numeric_pages(text):
    """Single integer yield, or None when the cell is blank or conflicted."""
    if not text or "both" in text.lower():
        return None
    digits = "".join(ch if ch.isdigit() else " " for ch in text.replace(",", ""))
    parts = [p for p in digits.split() if p]
    if len(parts) != 1:
        return None
    return int(parts[0])
