# pseudosec.

> Australian cyber security intelligence. Live, automated, no noise.

**[Live site →](https://boenwip.github.io/cyber-dashboard/)**

---

PseudoSec is a cyber security dashboard built for Australians — whether you're a security professional, an IT admin, a small business owner, or just someone who wants to know what's actually happening in the threat landscape without wading through tabloid tech journalism. It pulls from ACSC, CISA and a curated set of security news feeds, filters out the rubbish, shows each story once however many outlets cover it, and refreshes automatically throughout the day. No ads. No accounts. No tracking.

---

## Pages

| Page | What's on it |
|---|---|
| **Today** (home) | Today's top 5 stories, the ACSC alert when there is one, and Swoop the lookout. |
| **All stories** (`stories.html`) | Every story, newest first, grouped by day, with topic filters. |
| **This year** (`year.html`) | ASD's annual report in plain numbers: an estimate of reports since 1 July, the headline figures, breakdowns and what it says about AI. |
| **I've been scammed** (`help.html`) | What to do first, in order, and who to call. |
| **Already leaked?** (`leaked.html`) | Pick what was taken; see what it can be used for and what to do. |
| **Check a breach** (`breach.html`) | The Have I Been Pwned check and what to do if your email is in a breach. |
| **Essential Eight** (`essential-eight.html`) | ASD's eight baseline controls, in plain English, and what each one stops. |
| **Glossary** (`glossary.html`) | Cyber security words, searchable A to Z. |
| **OWASP Top 10s** (`owasp.html`) | The top risks for websites, APIs and AI apps. |
| **Exploited** (`exploited.html`) | The newest flaws attackers are using, from CISA's Known Exploited Vulnerabilities list, grouped by the day they were added, with a summary of what to do. |
| **Play** (`play.html`) | Spot the scam: one message a day. Tap the parts that look suspicious, decide if it's a scam, and see which giveaways you found. Streak and rank are kept in your browser. |
| **Stay safe** (`safe.html`) | Boxes that work on the spot: the scam steps and numbers, the crack-time checker, Essential Eight progress, what not to paste into AI. Each links to its full page. |
| **Learn** (`learn.html`) | The word of the day, a one-question quiz, the tip of the day, the top OWASP risks and practise picks. |
| **Practise** (`practise.html`) | Courses, free tools, safe places to practise, and Australian organisations, filtered by who it's for. |
| **Using AI safely** (`ai-guide.html`) | What not to share with AI tools, how to write your own prompt, and 47 prompts that work in any AI chat tool |
| **Sources and methods** (`sources.html`) | Where the data comes from, how stories are grouped and labelled, and what the site can't do (footer link) |

`dashboard.html`, `reference.html` and `resources.html` are retired: `redirect.js` sends them, and their old `#sections`, to the page that took over. `definitions.html` is a redirect stub to `glossary.html`.

---

## Features

**Layout** — The home page (`index.html`) shows today's top 5 stories as tiles: the lead in a big lemon tile, the rest in milk chocolate, each topic marked by a small coloured dot, the ACSC alert bar when there is an alert, and one line onward to exploited bugs, the puzzle and the year's count. Swoop the lookout perches on the lead; his mood follows the alert. The menu is Today, Play, Stay safe and Learn, with an orange Get help button on every page. On phones a tab bar at the bottom holds Today, Play, Stay safe, Learn and Help. Old `#topic` links on the home page redirect to the page that now holds that topic.

**Official ACSC alert** — The newest ACSC alert from the last 14 days, Critical or High first. ACSC items are the only ones with a threat level, taken from ACSC's own title ("CRITICAL ALERT: …"). cyber.gov.au times out from GitHub's servers, so the pipeline falls back to a Google News search of ACSC's alerts section; those items are labelled "ACSC" with no level rather than a guessed one.

**Cybercrime estimate** — Projects the yearly cybercrime-report rate from ASD's latest Annual Cyber Threat Report across the current financial year (rolls over each 1 July), with that report's headline statistics and top reported crime types for individuals and businesses. Every figure lives in `data/annual_report.json` — see [New annual report](#new-annual-report).

**Exploited flaws** — The 10 most recently added entries in the CISA Known Exploited Vulnerabilities catalog, with ransomware use and CISA's fix-by date. KEV has no severity score, so none is shown.

**One entry per story** — When different outlets report the same news, it's one story led by the most reputable outlet (official → ABC/Guardian/iTnews/Krebs/Troy Hunt → international trade press → Australian trade press), with the others listed under it. Follow-ups with a new development stay separate; one outlet's articles are never merged. Each refresh, Claude Sonnet 5.5 (low effort) is asked only which articles are the same news (JSON-schema output, validated, at most one article per outlet and a 3-day spread enforced in code; it writes no site text; ~$0.04 per call, skipped when nothing changed). Spend is tracked per month on the `data` branch and capped at US$4 (`GROUPING_BUDGET_USD`); past the cap, or without a key, a strict headline match is used.

**Scam to know** — The most recent Scamwatch item or scam headline.

**Tip / word of the day** — Deterministic daily rotations that change at Sydney midnight.

**News** — Stories from the last 7 days in the overview; every stored story in the explorer, filterable by tag (Cyber, AI & Tools, Scams, Compliance). Sources: ACSC, Scamwatch (via Google News), AU Cyber Security Magazine, Security Brief AU, iTnews, Troy Hunt, Krebs on Security, Risky Business, Dark Reading, 404 Media, plus site-scoped Google News searches (Guardian, ABC, BleepingComputer, The Register). News Corp, Nine, Seven West Media and clickbait farms are blocked by hostname.

**Tool updates** — Recent releases for Google Workspace, Chrome, Microsoft 365, Canva, Claude and AI tools, grouped by tool.

**Breach check** — Links to HaveIBeenPwned. (HIBP's email-search API needs a paid key sent from a server, so an in-page checker can't work on a static site.)

**Two themes** — Light and dark; follows the OS setting until you choose with the header toggle, then remembers your choice.

---

## Architecture

```
pseudosec/
├── index.html              # Today (home)
├── safe.html               # Stay safe hub
├── learn.html              # Learn hub, word and tip of the day
├── dashboard.html, reference.html, resources.html  # Retired: redirect via redirect.js
├── essential-eight.html    # ASD's Essential Eight
├── glossary.html           # Searchable glossary
├── owasp.html              # OWASP web, API and LLM Top 10s
├── practise.html           # Courses, tools, practice platforms, organisations
├── ai-guide.html           # Prompt library + AI safety
├── sources.html            # Sources & methodology
├── definitions.html        # Redirect stub -> glossary.html
├── shared.css/js           # Design system, theme, nav, esc()/safeUrl(), Sydney-time dates, daily rotations
├── learn.js                # Word and tip of the day, quiz, practise picks
├── hubs.css/js             # Stay safe and Learn boxes; ticks from the guide pages
├── owasp.css               # OWASP page styles
├── guide.css               # Plain-English guide pages (help, breach, Essential Eight)
├── guide.js                # Tick-off steps and progress rail (help, Essential Eight)
├── crack.js                # Password crack-time checker (breach); tested in tests/test_crack_js.py
├── redirect.js             # Retired pages -> their new homes, keeping #sections
├── definitions.css/js      # Glossary data + render (glossary.html)
├── definitions-page.js     # Glossary search, filter and A-Z
├── practise.js             # Practise: filter by who it's for
├── ai-guide.css/js         # Prompt library
├── sources.css             # Sources page styles
├── assets/
│   ├── pseudosec.png       # Logo
│   └── fonts/              # Self-hosted Geist, Geist Mono (woff2)
├── scripts/
│   ├── fetch_cyber_news.py # RSS aggregation, tool updates, CVEs, featured story
│   ├── stories.py          # Groups coverage of the same event (Claude Haiku, word-match fallback)
│   ├── check_annual_report.py # Detects a newly published ASD annual report
│   └── audit.py            # Site checks: links, CSP, contrast, data schema
├── tests/
│   ├── test_fetch.py       # Pipeline regression tests (pytest)
│   └── test_stories.py     # Story grouping tests
├── data/
│   ├── annual_report.json  # ASD annual report figures (hand-maintained, committed)
│   └── news/cve/tool_updates/briefing.json  # Generated at deploy time — not in main;
│                                            # snapshots live on the `data` branch
├── docs/                   # CHANGELOG, DECISIONS, REVIEW, this file
└── .github/workflows/
    ├── deploy.yml          # Tests → fetch → audit → publish to Pages → data snapshot
    ├── annual_report_watch.yml # Daily: opens an issue when a new ASD report is out
    └── ci.yml              # Tests + audit on pull requests
```

---

## Automation

`deploy.yml` builds and publishes the site with GitHub Actions — no server, no database, no API keys, and no bot commits on `main`. Each run:

1. runs the pipeline tests;
2. starts from the latest data snapshot on the **`data` branch**;
3. fetches the feeds (if a source returns nothing, the previous file is kept rather than blanking a panel);
4. runs the audit and publishes the site to GitHub Pages;
5. commits the new snapshot back to the `data` branch (a history of what was live).

It runs on every push to `main` (except docs-only changes), on demand, and on this schedule:

| Window (Sydney time, AEST or AEDT) | Schedule |
|---|---|
| Weekdays 8am–6:30pm | Every 30 minutes (planned; GitHub skips many runs, so expect a few a day) |
| Weekends | Every 8 hours |

GitHub runs schedules on a best-effort basis, so gaps can be longer. Actions are pinned to commit SHAs with least-privilege permissions. All dates in the data are ISO 8601 UTC; the browser shows them in Sydney time.

---

## New annual report

ASD publishes its Annual Cyber Threat Report each year (the 2025–26 edition came out in October 2026). `annual_report_watch.yml` checks daily and opens a GitHub issue with a checklist when the next one appears. To update:

1. Edit `data/annual_report.json` — title, FY, URL, yearly report count, interval, stats, `top_crimes` and `breakdowns`. Rewrite or remove the optional `ai` block (the report's AI theme) to match the new report. Every figure must come from the new report: if it drops a breakdown, remove that breakdown rather than keeping last year's numbers. It's the only place these figures live; the This year page renders from it.
2. Check glossary entries that quote the previous year (search for the old FY).
3. Run `python3 scripts/audit.py` (it validates the file) and look at the This year page.

---

## Running locally

```bash
pip install feedparser
python3 scripts/fetch_cyber_news.py   # generates data/*.json (git-ignored)
python3 -m http.server 8000
```

Open `http://localhost:8000/index.html`. To start from exactly what's live instead of fetching: `git fetch origin data && git checkout origin/data -- data && git restore --staged data`.

---

## Checks

```bash
pip install feedparser pytest
python3 -m pytest tests        # pipeline: blocklist, ACSC handling, tagging, sanitising, dates, KEV
python3 scripts/audit.py       # site: local links, CSP + inline-script hash, no third-party hosts, AA contrast, data schema
```

Both run on every pull request (`ci.yml`) and before every deploy (`deploy.yml`).

---

## Design

On the home page each topic owns one colour and only one shows at a time: gold `#f7d768` (This year), blue `#3d4fe0` (News), peach `#fb9a7e` (Scams), mint `#8fe6cc` (Exploited) and pink `#f5c4e3` (Learn). These colours say where you are, never how serious something is. The logo's `>` prompt and block cursor head every section, and changing topic spreads blocks of that cursor across the stage. Swoop, a small pixel magpie, stands above the open topic. Other pages each take one of these colours in their header: Reference pink, Resources mint, AI Guide blue, Sources gold.

Beneath the colour, pages are paper and ink. The logo's yellow becomes a pale butter tint (the estimate panel) and its orange a small accent (links, the financial-year ruler, focus rings).

| | Light | Dark |
|---|---|---|
| Background / panels | `#f3f3f0` / `#ffffff` | `#121314` / `#1b1c1f` |
| Text | `#1b1c1e` | `#ecece6` |
| Accent | `#b14718` (dot `#e4642c`) | `#f08a55` |
| Butter panel | `#fbf3c8` | `#2a2716` |
| Critical / High | `#a3231a` / `#8a5a0b` | `#f59a8f` / `#f3c46a` |

Fonts (self-hosted): Geist (everything) · Geist Mono (small data: dates, IDs). Severity is shown with diamond chips, not colour alone. No emoji icons, no tiny letter-spaced capitals, no hairline borders. All text tokens meet WCAG AA (4.5:1) on every surface in both themes — enforced by `audit.py`.

---

**Tech:** Python · feedparser · Claude API (story grouping only) · vanilla HTML/CSS/JS · GitHub Pages · GitHub Actions

*Started as a personal news aggregator. Got out of hand.*
