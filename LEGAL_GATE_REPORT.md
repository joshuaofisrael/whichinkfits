# Legal gate report — whichinkfits.com (2027-01)

Branch: `legal-gate-2027-01`. Draft PR only. **Do not merge. Do not deploy.** No claim of zero risk or legal compliance.

## Overlapping open PRs (do not merge this gate into them blindly)

| PR | Branch | Title | Overlap note |
| --- | --- | --- | --- |
| [#12](https://github.com/joshuaofisrael/whichinkfits/pull/12) | `cursor/dedupe-printer-families-e51f` | Fold identical printer models onto one series page | Content structure; rebase risk |
| [#13](https://github.com/joshuaofisrael/whichinkfits/pull/13) | `cursor/ga4-consent-mode-v2-5e7e` | Load GA4 on every visit with Consent Mode v2 | **Conflicts** with this gate: live/PR13 load gtag before Accept; this branch keeps gtag+beacon unloaded until Accept |
| [#14](https://github.com/joshuaofisrael/whichinkfits/pull/14) | `cursor/adsense-content-depth-c39a` | Expand content for AdSense quality | AdSense readiness; this gate keeps `LEGAL_HOLD_ADSENSE` |
| [#15](https://github.com/joshuaofisrael/whichinkfits/pull/15) | `cursor/ink-cost-calculator-a56a` | Add ink cost calculator | New tool surface; review for advice/guarantee wording |
| [#16](https://github.com/joshuaofisrael/whichinkfits/pull/16) | `cursor/deepen-ink-guide-773e` | Deepen cartridge yields / ink tools | Yield claims; live already shows newer yield dates than this repo |

## Live vs repo

Live `https://whichinkfits.com/` is **ahead of / different from** this repo on consent and some yields (e.g. DeskJet 2755e yields dated 29 Dec 2026 on live; repo catalog still 16 Nov 2026 with blank yields). Live loads `gtag/js` on every visit and keeps Cloudflare beacon always on; privacy/ad-disclosure on live say no ads. **Repo-side fix in this PR is the conservative gate; live-only behavior must be ported after approval** (do not treat PR #13 as the gate).

## Issue table

| domain | exact URL | observed issue | priority | current evidence | fix made | test results | unresolved / owner |
| --- | --- | --- | --- | --- | --- | --- | --- |
| whichinkfits.com | https://whichinkfits.com/ (live) | Nonessential GA4 + CF beacon load before consent | P0 | Live head includes async `gtag/js?id=G-HQK26SX9HN`; consent test live-US before_interaction trackCount=4 | Branch: Consent Mode defaults denied; GA4 + CF beacon load only after Accept; IDs kept | Local US/EEA-like: 0 track before Accept / after Reject; after Accept loads gtag+beacon. Live still leaks (expected until deploy) | Deploy approval: Joshua; do not ship PR #13 as-is |
| whichinkfits.com | / (branch) | CF beacon was always-on in prior launch build | P0 | Prior HTML had live `beacon.min.js` script | Beacon token kept in `cf-beacon-loader` `type=text/plain`; `consent.js` injects after Accept | Consent test local: no beacon until Accept | none for branch behavior |
| whichinkfits.com | /privacy/ , /ad-disclosure/ (repo before fix) | Privacy claimed AdSense tags present; ads.txt empty and `LEGAL_HOLD`/`if False` meant no adsbygoogle | P0 | Repo privacy text vs `if False` adsense block; empty ads.txt | Privacy/ad-disclosure aligned: no ad scripts while `LEGAL_HOLD_ADSENSE`; publisher id retained in config; ads.txt remains empty | `legal_pages_check.py` issues 0; `check.py --launch` issues 0 | Certified CMP if personalized ads later: Joshua |
| whichinkfits.com | sitewide | No GPC handling; no page_location query strip | P0 | Prior `consent.js` lacked GPC / page_location | GPC (`navigator.globalPrivacyControl`) forced to Reject (Accept ignored while GPC on); GA4 `page_location` = origin+path | local-GPC-injected: 0 track all phases; Accept kept denied | Sec-GPC header alone not readable by static JS (geo/header limitation noted) |
| whichinkfits.com | printer/cartridge pages | Fit language could read as a promise | P0 | Titles/answers “fits”; FAQ without explicit non-guarantee | Answer boxes + sources + footer: “Not a guarantee of fit”; manufacturer list + verified date; nominative trademark wording | Spot pages rebuilt; check/legal_gate 0 holds | Ongoing primary-source re-verification of all 826 models: Joshua / qualified eng |
| whichinkfits.com | brand marks | Need explicit nominative-only / no logos | P0 | Image policy said no OEM logos; about lacked LLC/nominative | About/disclaimer/image-policy/footer strengthened; no OEM logo files found | legal_pages_check: no oem-logo-file; image-policy ok | Trademark clearance with counsel: counsel |
| whichinkfits.com | /assets/photos/ink-cartridges-printer.png | AI photo needs manifest + clear label | P0 | Figcaptions already “AI-generated” | `license-manifest.csv` row; labels kept | Visual/policy check; a11y axe 0 violations on sample | Generator training-license paperwork not in repo: Joshua |
| whichinkfits.com | affiliate | Confirm no affiliate links | P0 | README claimed none; check.py scans amazon/tag | No affiliate URLs found; ad-disclosure restates none | check + legal_pages_check: no affiliate | no finding (adequate on branch) |
| whichinkfits.com | local-only / finder | Confirm in-browser claim matches reality | P0 | `site.js` filters `INK_INDEX` client-side; no server POST | Methodology + home FAQ state finder is in-browser static index, not live OEM DB | Code review of `assets/site.js`; no network on search input beyond page assets | no finding for false “local-only” claim (claim now accurate) |
| whichinkfits.com | `_build/hp_catalog.json` + `more.py` | Manufacturer list compilation rights | P0 | Structured extract of HP/Canon/Epson/Brother pages; citations present | Kept with source URLs + timestamps; no site-wide hold (would disable whole product); rights recorded | Manifest rows; pages cite sources | Written commercial rights: counsel |
| whichinkfits.com | WCAG | Need automated a11y sample | P1 | Brief requires axe/pa11y | axe-core on `/`, `/privacy/`, `/printers/hp/deskjet-2755e/`, `/ad-disclosure/`, `/disclaimer/` | 0 violations (automated only) | Manual AT/screenreader + full crawl: Joshua; no conformance claim |
| whichinkfits.com | legal page inventory | Need presence/disclosure check | P1 | Brief | `legal_pages_check.py` | issues 0 | no finding (pages present) |
| whichinkfits.com | EEA personalized ads | No Google-certified CMP | monitor | No Funding Choices / certified CMP | Ads held; privacy states CMP needed before personalized ads | N/A while ads held | certified CMP: Joshua |

## Tests actually run

| Test | Command / method | Result |
| --- | --- | --- |
| Build | `python3 _build/build.py --launch` | 223 sitemap URLs, 826 printers, 70 cartridges |
| QA | `python3 _build/check.py --launch` | files 1074 issues **0** |
| Legal hold gate | `python3 _build/legal_gate.py check --no-queue` | pages 1074 held **0** |
| Consent (branch + live) | `node _build/consent_test.mjs` | Branch US/EEA-like/GPC: **pass** (0 nonessential requests before Accept / after Reject; GPC stays denied). Live US/EEA-like: **fail** pre-consent tracking (live-only; not fixed until deploy) |
| Accessibility | `node _build/a11y_test.mjs` (axe-core) | Sample pages: **0** violations (not a WCAG conformance guarantee) |
| Legal pages | `python3 _build/legal_pages_check.py` | issues **0** |
| License manifest | `license-manifest.csv` | Present; OEM compilation rights **none found** |
| Link check (changed/sample) | Internal href/src existence | link_issues **0**; HP support HEAD timed out from this environment (source link remains as published) |

## Unverified / owners

- Counsel: trademark clearance; HP/Canon/Epson/Brother compilation republication rights; certified CMP before personalized EEA/UK/CH ads.
- Joshua: deploy approval; decide fate of overlapping PR #13 (conflicts); port live yield updates into repo catalog; re-verify manufacturer pages after 16 Nov 2026.
- Qualified engineer: full sitemap crawl beyond sample; manual keyboard/screenreader pass.

## Holds

See `_legal_hold/README.md`. `LEGAL_HOLD_ADSENSE=true`. Tracking gated until Accept.
