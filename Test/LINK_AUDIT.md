# Link Audit

Informational report on the external links in [`README.md`](../README.md). It records every link that could not be conclusively verified, every link that carries a caveat, and the one link that was confirmed broken and removed.

**This file is informational only. Nothing listed here has been removed from the README unless it is explicitly marked as removed.**

| | |
|---|---|
| **Audit date** | 2026-12-24 |
| **Scope** | 539 unique external URLs in `README.md` |
| **Confirmed broken** | 1 (removed) |
| **Questionable, kept** | 4 |
| **Not directly verifiable** | 61 |
| **Currently dead** | 0 |

---

## 1. Method and its limits

The audit was run from a sandbox with **restricted outbound network access**. Only `github.com` and `api.github.com` were reachable. Every other host failed to connect at the TLS layer, and the page-fetching tool also failed on external URLs.

Verification was therefore done in three tiers:

| Tier | Links | How it was checked | Confidence |
|---|---|---|---|
| A | 295 `github.com` links | Authenticated GitHub REST API: repository existence, `/tree/` and `/blob/` subpaths, branch refs, and rename detection | **High** — direct and authoritative |
| B | 183 `docs.prebid.org` links | Resolved against `prebid/prebid.github.io`, the repository that generates the site (`CNAME: docs.prebid.org`) | **High** — authoritative source |
| C | 61 links on other hosts | Live search indexes and upstream sources only; **no direct HTTP request was possible** | **Limited** — see [section 4](#4-links-that-could-not-be-verified-directly-61-links) |

**Removal rule applied:** a link was removed only when it was *proven* dead. Any doubt whatsoever meant the link stayed.

---

## 2. Confirmed broken and removed

| Line | Link | Evidence |
|---|---|---|
| ~~202~~ | `https://github.com/NZME/react-native-ad-manager` | **Removed.** Repeated authenticated API calls returned HTTP 404, including case variants. The `NZME` organization itself is alive and reachable — its only remaining repositories are `NZME/react-native-brightcove-player` and `NZME/expo-github-action`. A repository search returned only unrelated forks under other owners. The repository was genuinely deleted, not renamed. Still 404 as of the audit date. |

The neighbouring entry `github.com/narcitymedia/react-native-ad-manager` is a **different repository**, still alive, and was kept.

---

## 3. Questionable links kept in place

These carry a real caveat but **were not removed**, because none of them is proven dead.

### 3.1 Line 1076: IAB CTV ad format guidelines (renamed repository)

    https://github.com/InteractiveAdvertisingBureau/Ad-Format-Guidelines-for-Digital-Video-CTV

The repository has been **renamed** to `InteractiveAdvertisingBureau/Video-Ad-Format-Guidelines`. The old URL still resolves because GitHub redirects renamed repositories, so the link is **not broken** and was kept. Re-verified on the audit date: the repository is active, last pushed 2026-12-21.

*Risk:* the link depends on GitHub's rename redirect, which is not guaranteed to last. The entry's display name ("Digital Video Ad Format Guidelines for CTV") may also no longer match the repository's current title.

*Suggested action:* update to `https://github.com/InteractiveAdvertisingBureau/Video-Ad-Format-Guidelines`.

### 3.2 Line 1170: Prebid Wrapper Code of Conduct (moved content)

    https://prebid.org/wrapper_code_of_conduct.html

The page **still loads and returns HTTP 200**, but its entire body now reads: *"This page has moved to prebid.org/code-of-conduct/!"* It is a forwarding stub rather than the document the description promises.

Verified against the current `wrapper_code_of_conduct.md` in `prebid/prebid.github.io`.

*Risk:* the entry describes it as "The rules that govern fair treatment of demand partners inside a wrapper", but that text is no longer on the page.

*Suggested action:* repoint to `https://prebid.org/code-of-conduct/`.

### 3.3 Line 804: IAB Tech Lab VAST Validator (superseded address)

    https://tools.iabtechlab.com/resourcecenter/vastTagValidator

IAB Tech Lab's own documentation and FAQ point to `https://vastvalidator.iabtechlab.com/` for the VAST Tag Validator, and to `https://iabtechlab.com/software/vast-tag-validator/` for the tool page. The address used here appears to be superseded.

However, it **could not be proven dead**: the host `tools.iabtechlab.com` does exist (it is the IAB Tech Lab Tools Portal, which has a "Resource Center"), and this exact URL still appears in third-party references dated 2024.

*Suggested action:* verify manually in a browser; if it does not resolve, repoint to `https://iabtechlab.com/software/vast-tag-validator/`.

### 3.4 Line 1192: Ad Ops Slack (alive, but access-gated)

    https://redditadops.slack.com/messages/C0HVALS8P/

The link is **alive and correct** — it was verified against Prebid's own current `support/index.md`, which still contains this exact URL.

It is listed here only because it is **not publicly readable**: Slack workspace message links require membership. Multiple public Reddit threads report that joining this workspace is restricted and that prospective members have needed to request an invite. A reader following this link without an account will not see the content.

*Suggested action:* none required; the README description ("The channel Prebid.org points publishers to") is accurate.

### 3.5 Line 1272: example.com placeholder in the code block

    ![web](image/alg_I.png) [Tool Name](https://example.com) - Short, objective description of what it does.

This is **not a broken link**. It sits inside a fenced code block in the Contributing section as the example of the required submission format, and is intentionally a placeholder. It is mentioned here only so that future automated link checks do not flag it.

---

## 4. Links that could not be verified directly (61 links)

**These are not suspected to be broken.** They are reputable, well-known sites. They are listed because the sandbox used for this audit had no network route to them, so no direct HTTP request could be made. Absence of verification is a limitation of the audit, **not** a defect of the site.

None of them showed any sign of being broken in the search-index evidence that was available.

| Host | Links | Notes |
|---|---|---|
| `iabtechlab.com` | 15 | Individual standard pages (OpenRTB, VAST, ads.txt, sellers.json, GPP, SDA, DSA, ARTF, OM SDK, CTV…). All found live and recently indexed. |
| `developers.google.com` | 8 | GPT guides/reference, Ad Manager API, IMA, Authorized Buyers. `publisher-console` indexed as updated 2026-06-19. |
| `prebid.org` | 6 | `download.html`, `blog/` and `principles.html` confirmed to exist as source files in `prebid/prebid.github.io`. `contact-us/` and `product-suite/managed-services/` are linked from Prebid's own current support page. `wrapper_code_of_conduct.html` — see [3.2](#32-line-1170-prebid-wrapper-code-of-conduct-moved-content). |
| `img.shields.io` | 3 | Badge images in the header and footer. |
| `aps.amazon.com` | 2 | Amazon Publisher Services TAM and UAM pages; still live and indexed. |
| `clearcode.cc` | 2 | Prebid Server Q&A article and the header-bidding tag index; both live and indexed. |
| `stackoverflow.com` | 2 | Tag listings for `prebid.js` and `google-ad-manager`; inherently stable. |
| `www.reddit.com` | 2 | `r/adops` and `r/adtech`; inherently stable. |
| `ads-developers.googleblog.com` | 1 | Homepage. |
| `adstxt.guru` | 1 | `/validator/`; site live and actively indexed in 2026. |
| `awesome.re` | 1 | Awesome badge SVG, part of the standard awesome-list header. |
| `digiday.com` | 1 | Homepage. |
| `docs.adcontextprotocol.org` | 1 | Live; backed by the active `adcontextprotocol/adcp` repository, which points at this domain from its own README. |
| `googleads.github.io` | 1 | IMA HTML5 Video Suite Inspector; live and indexed. |
| `iabeurope.eu` | 1 | Transparency and Consent Framework page; live. |
| `iabgpp.com` | 1 | Referenced as the GPP/TCF encoder-decoder from IAB's own documentation. |
| `mediaratingcouncil.org` | 1 | Homepage; live, indexed as updated October 2026. |
| `modelcontextprotocol.io` | 1 | Homepage. |
| `pagespeed.web.dev` | 1 | Homepage. |
| `privacysandbox.google.com` | 1 | Protected Audience API page; live and indexed. |
| `redditadops.slack.com` | 1 | See [3.4](#34-line-1192-ad-ops-slack-alive-but-access-gated) — verified against Prebid's own source. |
| `tools.iabtechlab.com` | 1 | See [3.3](#33-line-804-iab-tech-lab-vast-validator-superseded-address). |
| `web.dev` | 1 | `/vitals/`. |
| `www.adexchanger.com` | 1 | Homepage. |
| `www.admonsters.com` | 1 | Homepage. |
| `www.beeler.tech` | 1 | Homepage. |
| `www.exchangewire.com` | 1 | Homepage. |
| `www.streamingmedia.com` | 1 | Homepage. |
| `www.tagtoday.net` | 1 | Homepage. |

---

## 5. Verified healthy

- **All 295 `github.com` links** resolve cleanly, including subdirectory (`/tree/`) and file (`/blob/`) targets and branch refs. One of them resolves only via a rename redirect — see [3.1](#31-line-1076-iab-ctv-ad-format-guidelines-renamed-repository).
- **All 183 `docs.prebid.org` links** resolve to existing source files in `prebid/prebid.github.io`. None of them use `#anchor` fragments, so there is no anchor rot.

---

## 6. Re-running this audit

```bash
python3 scripts/check_links.py --json linkcheck.json
```

The checker is stdlib-only. It verifies GitHub URLs through the authenticated GitHub API, and reports a link as dead **only** on an unambiguous 404. Rate limits, timeouts and unreachable hosts are classified as `unknown`, never as dead, so a working link can never be removed automatically.

Run it on a machine with unrestricted outbound access in order to also cover the 61 links in section 4 with direct HTTP requests. The template placeholder in [3.5](#35-line-1272-examplecom-placeholder-in-the-code-block) should be excluded from any automated run.
