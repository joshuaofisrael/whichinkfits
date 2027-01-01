# Legal holds (reversible)

Holds for the 2027-01 legal gate. Prefer feature flags over deletion.

| Hold | Flag / mechanism | Effect |
| --- | --- | --- |
| AdSense scripts | `LEGAL_HOLD_ADSENSE = True` in `_build/build.py` | No `pagead2` / `adsbygoogle` script; `ads.txt` stays empty; publisher id `ca-pub-5681559774142917` kept in config |
| Tracking before consent | Consent Mode defaults denied + `assets/consent.js` | GA4 and Cloudflare beacon scripts are not fetched until Accept; GPC treated as Reject |

Do not deploy from this branch without owner approval. Do not clear holds by deleting IDs.
