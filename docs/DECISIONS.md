# pseudosec. — Decision Log

Tracks every meaningful design, structural, and technical decision made on this project.
Format: decision → why. Newest first within each session.

---

## Session: 2027-01-01 — Lookout

### Lookout, Fairywren and Atkinson
**Decision:** the home page is a street of pixels with Swoop on the powerline; the whole site uses the Fairywren colours and Atkinson Hyperlegible Next.
**Why:** the owner found the ink-and-blue cards too much like an AI template, and picked this from three layouts, three palettes and three fonts (`mockups/looks.html`). Atkinson is drawn so lookalike letters stay apart, which suits a site about spotting fake links.

### One heading size under the lead story
**Decision:** every heading below the lead shares one size and two columns.
**Why:** mixed sizes and staggered columns read as misaligned.

### Say what to update, not what was exploited
**Decision:** the home page lists products in everyday words with the path to the update button.
**Why:** a bare list of product names was true but told a visitor nothing they could do.

---

## Session: 2026-11-30 — Live doors

### Hubs do the job, not just point to it
**Decision:** Stay safe and Learn are grids where each box works on its own (steps, numbers, the crack checker, a quiz) and links on to the full page.
**Why:** at 1440p the old doors left most of the screen empty and the pages felt generic. The owner compared three mockups (Live doors, Console, Editorial) and chose Live doors.

### The column fills the space beside the rail
**Decision:** `.with-rail` is `1fr` plus the rail, not a 50rem column pushed apart from it; paragraphs keep a 72ch limit.
**Why:** `space-between` lined the rail up with the header but left a 300–700px empty band in the middle on wide screens.

### Today's quiz asks yesterday's word
**Decision:** Learn's quiz question uses the previous day's word, with two other glossary terms as wrong answers.
**Why:** the word of the day sits in the next box, so asking it would give the answer away.

---

## Session: 2026-11-24 — AI Guide and Sources restyle

### Prompts fold away
**Decision:** a prompt card shows the title and Copy; the prompt text opens on request.
**Why:** 47 long prompts made the library a wall of monospace. Copying doesn't need the text open, and the title is enough to choose.

### Both pages use the guide layout
**Decision:** the same masthead, reading column, cards and rail as the other Stay safe pages, built from This year's shell.
**Why:** they were the last pages with the old full-width topic colours, and keeping one layout means one set of styles to maintain.

---

## Session: 2026-11-24 — Colours

### Lemon and milk chocolate
**Decision:** keep the lemon (`#ffe14d`), soften the chocolate to `#5c3a2c`, warm the page, and make dark mode cocoa rather than grey.
**Why:** the owner tried seven palettes on the real pages and wanted to stay with lemon and chocolate. Navy, terminal green, sky, forest and teal were rejected; banana was close but the owner preferred lemon. Text on the chocolate stays above 9:1.

### No orange block after page titles
**Decision:** the masthead `h1::after` cursor is gone. The orange stays on the Get help button, links and the active menu item.
**Why:** next to a big heading it looked like a stray line, not part of the design.

---

## Session: 2026-11-24 — Hubs, menu and redirects

### Pages inside a group light up their group
**Decision:** On Check a breach, "Stay safe" shows as the current menu item (`aria-current="true"`); on the hub itself it's `aria-current="page"`. On phones, I've been scammed lights up Help, not Stay safe.
**Why:** The reader should always see where they are in four words, and Help is the tab that page belongs to.

### The menu is written into each page
**Decision:** The generator writes the menu, tab bar and current item into the HTML. The script that worked out the current item, and the More menu, are gone.
**Why:** It works without JavaScript and is one less thing to go wrong; with four items there's nothing for a More menu to hold.

### One redirect script for retired pages
**Decision:** `redirect.js` holds one map for all three retired pages, with a `<noscript>` refresh as the fallback.
**Why:** A meta refresh can't read `#sections`, and old links like `dashboard.html#cve` are out there.

## Session: 2026-11-24 — Practise

### One list, filtered by who's asking
**Decision:** Practise is one column of links in four sections, with a "Show me things for" filter (everyone, just me, my business, a career in cyber). Sections with nothing left hide.
**Why:** The links serve very different readers. A member of the public shouldn't wade through Hack The Box to find Scamwatch, and a would-be analyst shouldn't wade the other way. Filtering keeps one page instead of three.

## Session: 2026-11-24 — Crack-time checker, deadline bars, glossary quiz

### The crack-time checker assumes the worst case, and says so
**Decision:** 10 billion guesses a second (one graphics card against a quickly-hashed leak). Common passwords, and common words with numbers or swapped letters (P@ssw0rd1, Sydney2024!) count as near-instant. Passphrases count whole words from a 50,000-word list.
**Why:** A breach page should not reassure people about a weak password. Scoring by characters made "magpie toaster rainbow" look unbreakable; by words it's about an hour, and four words about nine years, which matches ASD's four-random-words advice. No library: zxcvbn is around 800 KB for a page toy.

### Ask for a made-up password
**Decision:** The box is plain text, not a password field, and the copy says "Don't type a real one." Nothing is sent or stored.
**Why:** Seeing what you type is the point of the toy, and teaching people to type real passwords into websites is the opposite of the lesson.

### Glossary examples fold away
**Decision:** Examples hide behind "Show an example".
**Why:** The owner found pages busy; most readers want the meaning, and the example is one tap away.

## Session: 2026-11-24 — Wide screens and side rails

### Scale up, and use the side for quick actions
**Decision:** From 1800px wide the page zooms (1.2×, then 1.4× from 2300px). Rail pages get a sticky side rail with the page's quick actions.
**Why:** At 1440p two-thirds of the screen was empty stone. Scaling keeps the one comfortable reading column; the rail turns the leftover space into something useful that stays in view.

### Interactive, but only when the reader acts
**Decision:** Ticks, the progress ring, the meter and Swoop's moves happen in answer to a click. The only motion without a click is the estimate's digit roll and the bars growing in once. All of it is off under reduced motion.
**Why:** The owner wants the site to feel more interactive; the rule set for Swoop (never on a loop) keeps that from becoming busy.

### Ticks stay on the device
**Decision:** Checklist and self-check ticks go to `localStorage` under `csi-track-help` and `csi-track-e8`. Nothing is sent anywhere.
**Why:** No accounts or servers on a static site, and no one's scam or security status should leave their device.

## Session: 2026-11-24 — Reference split

### Three pages, no tabs
**Decision:** Essential Eight, Glossary and OWASP each get a page. The three OWASP lists share one page, stacked, with jump links.
**Why:** One job per page. The OWASP lists are read by the same (more technical) reader and are short enough to scroll; tabs hid two-thirds of the page from search and from people who didn't notice them.

### Reference stays as a signpost for now
**Decision:** `reference.html` becomes a list of the three pages and redirects old `#tab` links, rather than a bare redirect.
**Why:** The menu still says "Reference" until the new menu lands in step 6; a bare redirect would send that menu item to only one of the three.

## Session: 2026-11-24 — Resources split: help and breach pages

### Help leads with the bank, not with reporting
**Decision:** I've been scammed opens with "call your bank now" and the hotline in lemon, before the steps. Reporting is step 4.
**Why:** Money can sometimes be stopped if the bank hears fast; reporting helps others but rarely gets money back. A stressed reader needs the time-critical action first.

### A shared guide style
**Decision:** Both pages use `guide.css`: one column, the urgent thing in lemon, numbered steps, tap-to-call buttons at least 44px tall. Essential Eight will use it too.
**Why:** The steps are a real sequence, so numbers carry meaning; and one style for every plain-English guide keeps them consistent.

### Lifeline and 000 are on the help page
**Decision:** The contact list includes Lifeline (13 11 14) and 000.
**Why:** Scams cause real distress, and some involve threats. The page is for someone at a bad moment.

---

## Session: 2026-11-23 — This year page

### One column through the report
**Decision:** The page reads top to bottom: estimate, headline figures, most reported crimes, breakdowns, AI, link to the report. Only the estimate is coloured; the rest is quiet surface cards and bars.
**Why:** The owner asked for less busy pages. The report is one story, so it reads as one column, at a width that keeps lines under about 70 characters.

### The estimate updates, but quietly
**Decision:** The count is recalculated every 6 seconds with no animation and no screen-reader announcement.
**Why:** It's a projection, and the number changing is the point. Motion or announcements every few seconds would distract.

---

## Session: 2026-11-23 — Site map, and the All stories page

### A new site map, before new colours
**Decision:** The site splits into one-job pages grouped as Today, Play, Stay safe and Learn (`docs/site-map.md`). Reference and Resources split into Essential Eight, Glossary, OWASP, I've been scammed, Check a breach and Practise. A Get help button sits on every page. Colours are picked after the splits.
**Why:** The owner found some pages too busy and still didn't like the colours. Less on each page makes colours easier to judge, and a reader who has just been scammed shouldn't have to hunt for help.

### All stories is rows, not tiles
**Decision:** One column of rows grouped by day, full summaries, filters beside it. No reader pane.
**Why:** Sixty-plus tiles would be a wall; rows stay calm and scannable. Every story opens on its source anyway, so the dashboard's list-and-detail reader only repeated the summary.

### Headline helpers moved to shared.js
**Decision:** `sourceName`, `headline` and `hasSummary` moved from `dashboard.js` to `shared.js`.
**Why:** The dashboard and All stories both need them; one copy.

---

## Session: 2026-11-23 — Redesign step 4: Exploited page

### Flaws grouped by the day they were added
**Decision:** The list is grouped under "Added Friday 20 November" headings, newest first, beside a lemon summary with the 7-day count and what to do.
**Why:** The date a flaw joined the list is the one fact that tells a reader how new the danger is; KEV has no severity score to sort by.

### Only the latest day is chocolate
**Decision:** The latest day's flaws are chocolate tiles; older ones sit on the plain surface.
**Why:** Nine chocolate tiles at once made a heavy wall of colour, which the owner has found punishing before. One coloured group gives the page a lead, as the home page does.

---

## Session: 2026-11-23 — Redesign step 3: Play page

### Every part of the message can be tapped
**Decision:** Each piece of the message body is a toggle, not just the giveaways. After the answer, the giveaways are numbered to match the explanation; found ones are lemon, missed ones get an orange dashed underline. Scam puzzles say "You spotted X of N"; legit puzzles show the trust signals without a score.
**Why:** If only the giveaways were tappable, the puzzle would give itself away. The score rewards looking closely without changing the streak, which still counts only the scam-or-legit answer.

### Swoop lives in swoop.js and swoop.css
**Decision:** His frames, drawing and moves moved out of `landing.js` and `landing.css`; each page places his perch itself. The page heading (`.masthead`) moved to `shared.css` for the same reason.
**Why:** Home and Play both use him; one copy avoids two drifting apart.

### The old Scams tab stays for now
**Decision:** `dashboard.html` keeps its Scams tab and its copy of the puzzle code until the dashboard is retired; nothing links to it any more.
**Why:** Removing it means reworking the dashboard's tab bar, which later steps replace anyway.

---

## Session: 2026-11-23 — Lemon and chocolate

### Lemon leads, chocolate partners, orange accents
**Decision:** The home page's lead tile is lemon, the other tiles and buttons chocolate, the accent the logo's orange, on warm grey. Topic colours shrink to a dot.
**Why:** The pastel tiles let coral take over whenever a scam led, and drifted from the logo's banana. Banana with black read like a bank, so banana got a coloured partner. The owner picked this mix in a live colour playground on the real page.

### Swoop flips in dark mode
**Decision:** Swoop's feathers come from CSS (`--swoop-k`, `--swoop-w`); dark mode swaps them to a light body with dark patches.
**Why:** His black body vanished on the dark page; the one-pixel outline wasn't enough.

---

## Session: 2026-11-23 — Redesign step 2: home page

### Tiles, the Clearer palette and Geist
**Decision:** The home page uses pastel topic tiles on a cool concrete base (#E6E8E5), and the whole site uses Geist and Geist Mono.
**Why:** The owner compared three directions (Briefing, Tiles, Signal), four palettes and four fonts on the real page and chose these. The warm stone base made the pastels look muddy, and a full-colour panel felt punishing. Bricolage Grotesque was tried and rejected.

### One job per page; the home page is today's news
**Decision:** `index.html` shows the top 5 stories of the last week (most outlets first, the briefing's featured story on top), the ACSC alert when there is one, and one line onward. Everything else moves to its own page.
**Why:** The owner's rule, from their lecturer: don't overload a page. The reader is the public on a phone for a couple of minutes.

### The old dashboard stays at dashboard.html for now
**Decision:** The tabbed dashboard moved to `dashboard.html`. Play, Exploited, This year and All stories link into it until steps 3 to 6 replace each part. Old `index.html#topic` links redirect there.
**Why:** Each step ships on its own without losing any content in between.

### Tab bar replaces the phone menu button
**Decision:** Under 820px a bottom tab bar (Today, Play, Exploited, This year, More) replaces the header's menu button; More opens the full menu above the bar.
**Why:** The main sections are one thumb tap away on a phone.

---

## Session: 2026-11-23 — Quick fixes

### "AU Cyber" tag renamed "Cyber"
**Decision:** The general cyber tag and its filter are now called "Cyber".
**Why:** The tag fired on any cyber story, so a Florida fraud indictment was labelled AU Cyber. Requiring an Australian signal instead would have dropped most international stories from the feed altogether, because an article with no tag isn't kept.

### Reference corrections flagged by the integrity agent
**Decision:** OWASP A01 and A02 now quote OWASP's 2025 data (every application tested had some form of the weakness), and the glossary says Zero Trust is a 2030 target for federal agencies, not a mandate in force.
**Why:** Flagged in 16 consecutive integrity reports. The old 94% and 90% figures were 2021-era numbers.

---

## Session: 2026-11-23 — CI hardening

### Workflows install a hash-locked requirements.txt
**Decision:** All three workflows run `pip install --require-hashes -r requirements.txt`, which pins feedparser, anthropic, pytest and every dependency of theirs to exact versions and file hashes.
**Why:** `pip install feedparser anthropic pytest` took whatever was newest, in a job holding the API key and a token that can push. A bad release of any package, or of anything they depend on, would have run there. It also means an SDK major version can't land unannounced and break the grouping call.

### Deploy: the push token reaches only the push step
**Decision:** Permissions are set per job (build: `contents: write`; deploy: `pages: write`, `id-token: write`). Checkout no longer stores the token in git config. The snapshot step gets it through `GH_TOKEN` and pushes with it.
**Why:** Before, every step in the build job, including package installs and the feed fetch with the API key, could read a token that pushes to `main` and `data`.

### Fixer: code-execution risk documented, not removed
**Decision:** The fixer can still write a test and run pytest with the API key in its environment. The risk is written up at the top of `deploy_watch.yml`.
**Why:** Removing it means changing how claude-code-action passes the key, which can't be tested without a failing deploy. The exposure is bounded: there's no write token or git credentials in the job, the prompt treats feed text as data, and the key has a US$5/month spend limit.

---

## Session: 2026-11-23 — Grouping guard

### AI groups must share a name
**Decision:** `validate_groups()` drops any member of an AI group that shares no name (a capitalised word or number such as Coles, Optimizely or 178 in its headline or first sentence) with another member. It applies to fresh and cached AI groups.
**Why:** Prompt wording alone hasn't stopped the model merging unrelated stories: N-able's 33 flaws with an ACS policy piece, and JPMorgan with a Norwegian energy breach. Replaying the check over all 129 past groups dropped about 18 wrong merges and split about 8 real pairs that share only lowercase words (ACSC's "Risks of AI misalignment" and ACM's write-up of it). A split shows a story twice, while a wrong merge shows a false "2 sources" and can become Today's Story, so the trade is worth it. Requiring two shared words instead split real pairs that share one name (both Coles stories), and one shared word of any kind let "test" join ACS to Krebs's "A/B Test" story.

---

## Session: 2026-11-23 — Feed intake fix

### Google News allowlist — check the publisher's site, not headline words
**Decision:** `is_approved_gnews()` approves a Google News item by the hostname in its `<source url>`, checked against `APPROVED_DOMAINS` and `BLOCKED_DOMAINS`. Items with no source must end in a publisher name that exactly matches an approved domain or its first label.
**Why:** The old check looked for an approved domain's first word among the headline's last three words. That rejected "- The Guardian", "- The Register" and, once Google relabelled ACSC as "cyber.gov", every ACSC fallback alert, while approving any headline ending in "abc" or "wired". The integrity agent read the empty feeds as dead or blocked for 29 snapshots.

### Trusted feeds skip the keyword filter
**Decision:** A feed marked `"trusted": True` keeps posts that match no tag keyword and tags them Cyber. Only Troy Hunt is marked.
**Why:** Every Troy Hunt post is security news, but "Weekly Update 531: Optimizely" carries no keyword, so 7 of 8 posts were dropped.

### Google News searches — `when:30d`, not the year
**Decision:** The Scamwatch and tool-update searches use Google's `when:30d` operator instead of "2026" in the query.
**Why:** The year would have gone stale on 1 January. Without a recency limit the Scamwatch search returned evergreen pages from 2015–2024, all older than the 14-day window, so real Scamwatch alerts never showed.

### Alert bar — "found", and say when the feed failed
**Decision:** The bar says "No ACSC alerts found in the last two weeks", or "ACSC alerts are unavailable right now" when news.json fails to load.
**Why:** The fallback search can miss alerts, so "no alerts" claimed more than we know.

---

## Session: 2026-11-03 — New home page

### Home page — one colour at a time
**Decision:** The bento grid is replaced by a stage showing one topic, with a colour per topic and only one on screen at once. The look comes from the logo: the `>` prompt, the block cursor, Host Grotesk and thin rules. Nothing loops except the logo's cursor. Colour marks the topic, never severity; severity stays with the diamond chips and markers.
**Why:** The owner wants colour and fun while staying professional and clearly about tech and cyber. A grid with decoration on top had no single idea. Galleries such as Recent and Visual Journal favour one idea, one colour moment and confident type. A first version with full-strength colours, very large heavy type and thick black borders was "a little bit too aggressive", so colours were softened and type made smaller and lighter. A full-height stage left too much empty colour on a 1440p monitor and pushed the news out of sight, so the stage is now only as tall as it needs, content sits in a central column up to 1640px wide, and the latest news comes straight after it with tool updates as a narrow sidebar.
**Rejected along the way, none published:** a violet dot field (not credible); clouds; a sun behind a grassy hill with grain, glass cards and tilting panels ("vomity"); a magpie in a hi-vis vest ("looks like a tennis ball"); synthesised sound.

### Home page — report figures and Essential Eight stay in view
**Decision:** The report's headline figures sit with the estimate on the opening screen, and the most reported crime types, the AI summary and the Essential Eight sit beside the news.
**Why:** The owner looked for them and thought they were gone: behind a scroll or a tab, they may as well be. They are the site's most valuable content for most readers.

### Inner pages — one colour per page, thin rules instead of cards
**Decision:** Reference (pink), Resources (mint), AI Guide (blue) and Sources (gold) each take one colour from the home page's palette, in the header and page title only. Below that it's paper and ink, with rows divided by thin rules. Tokens such as `--accent` now resolve to the text colour, so no second accent competes with the page's colour. Severity markers keep their own colours.
**Why:** The site should read as one thing. Cards on inner pages would have kept the template feel the home page dropped, and on a large monitor two-column rows use the width better than long lines of text.

### Home page — five topics, with alerts and tool updates under News
**Decision:** The switch has five topics. ACSC alerts and tool updates are filters under News, and the old `#alerts` and `#tools` links still land there. The latest ACSC item stays visible on a line at the top of every topic.
**Why:** Seven colours would bring back the noise, and five labels is about what fits across a phone.

---

## Session: 2026-11-03 — Report breakdown

### Annual report — only the current report's figures
**Decision:** The 2024–25 crime-type percentages are gone. The most reported types appear in words, and the bars show what the 2025–26 report publishes: techniques seen in incidents, cybercrime reports by state, and incidents by sector. This replaces the crime chart decision below.
**Why:** The owner expects the panel to match the current report, and a year-old chart beside this year's figures reads as out of date even with a label. The new bars count different things, so the note under them says which source each one uses.

---

## Session: 2026-10-27 — ASD Annual Cyber Threat Report 2025–26

### Annual report — 2025–26 figures; crime chart stays on 2024–25
**Decision:** `data/annual_report.json` now carries the 2025–26 figures, taken from the report PDF and factsheets. The individual average ($33,000) is labelled "steady" because ASD says "consistent with last year" and treats changes under 5% as no change. AUPDNS shows "up from 334M" because ASD gives no percentage change. The crime-type chart keeps the 2024–25 percentages, with `crime_types_fy`/`crime_types_url` so the dashboard shows the year they come from.
**Why:** The 2025–26 report names identity, online shopping and online banking fraud as the top types for individuals but publishes no percentages, and has no business breakdown. Mixing years without a label would misstate what the bars show; dropping the chart would lose the only per-type data ASD has published.

### Annual report — AI summary, with no AI attack count
**Decision:** A fourth This year item summarises what the report says about AI (scams and deepfakes, faster exploitation, victim profiling, AI agents), from an optional `ai` block in `annual_report.json`. It shows only figures from the sections where ASD discusses AI (phishing in 39% of incidents, CVEs ↑30%) and says plainly that the report gives no count of AI-enabled attacks.
**Why:** AI is the report's headline theme, but ASD describes it as speeding up and scaling existing threats rather than measuring it. Presenting any figure as "AI attacks" would overstate the source.

### Watcher — check ASD's new publication URL
**Decision:** `check_annual_report.py` tries `/publication/annual-cyber-threat-report-YYYY-YY` before the old reports-and-statistics URL, and matches either slug on the listing page.
**Why:** ASD moved the 2025–26 report to the new path; issue #4 only came from the Google News fallback, and its link was a Google News redirect.

---

## Session: 2026-10-08 — deploy outage and fixer

### Grouping — Sonnet 5 at low effort, 3-day spread limit, follow-up rules
**Decision:** Story grouping moves from Haiku 4.5 to Sonnet 5 at `effort: low` (first real call: $0.037, 7.5k in / 2.2k out tokens, about $3.30/month). The owner raised the cap from $3 to $4/month to keep thinking on, leaving headroom under the API key's $5/month Console limit for the fixer. Code now drops any group member published more than 3 days after the group's earliest member. The prompt says government reactions (reviews, stocktakes, orders) are follow-ups, and that articles days apart are usually different developments. It also says to group the same disclosure under different wording. Changing the model forces a fresh grouping.
**Why:** Content Integrity reports: Haiku folded a Home Affairs stocktake (6 days later) into the OpenAI/Medicare breach story, paired the NetScaler alert with a 4-day-later follow-up, and left the original disclosure split across outlets.

### Tagging — breach/hack wording, AI needs a security angle, no bare "regulation"
**Decision:** Keywords match regular endings (-s, -es, -ed, -d, -ing). AU Cyber adds breach, hack, hacker, intrusion, infiltrate, unauthorised access, credentials, cyberattack and similar terms. An article tagged only AI & Tools must also mention a security angle (risk, misuse, attack, safety, incident...), otherwise it's dropped. Compliance no longer matches bare "regulation"/"regulatory"; it adds specific obligations (mandatory/incident reporting, APRA, CPS 234, SOCI, IRAP, commissioners).
**Why:** Content Integrity reports: breach stories tagged AI only, AI business filler (product launches, "agentic AI at work") in the feed, and an espionage story tagged Compliance for "AI regulation". Checked against the live snapshot: 3 filler stories drop out and no security story loses a tag.

### Reference — Essentials series, maturity target wording, frontier/open-weight AI terms
**Decision:** The Essential Eight tab and glossary note ASD's evolution into the Essentials series, which is still current for now. The "Maturity Level 2 minimum for all organisations" claim is replaced with ASD's position: organisations pick a target level based on threat, and non-corporate Commonwealth entities must reach ML2. Glossary adds Essentials Series, Frontier AI and Open-Weight Model. E8 links point to the new `cyber.gov.au/essential-eight` URL.
**Why:** Owner request. The ML2 claim was flagged by three Content Integrity reports. Wording was checked against ASD's own pages (the Essential Eight consultation of 2 Sep 2026 and the frontier AI update of 30 Apr 2026). The 12/24-month retirement timeline appears only in secondary sources, so the site doesn't state it.

### Sanitiser — decoded tag-shaped text becomes angle quotes
**Decision:** After decoding entities, `strip_html()` turns tag-shaped text (`<source>`) into `‹source›`. The audit's "no markup" check is unchanged.
**Why:** Claude Code release notes contained `&lt;source&gt;`, which decoded to `<source>`, failed the audit and blocked every deploy for ~33h. Fixing the sanitiser rather than loosening the audit keeps the audit as a safety net.

### Deploy watch — failure issue plus a fixer agent
**Decision:** `deploy_watch.yml` opens one `deploy-failure` issue when a deploy fails and closes it on the next success. On the first failure of a streak, Claude (claude-code-action, Sonnet) reproduces the failure against the failed run's data (uploaded by `deploy.yml` on failure) and proposes a fix as a PR. It can't push: the agent job is read-only with no git credentials, and a separate job opens the PR. It must not edit data or weaken the audit. Repo setting "Allow GitHub Actions to create pull requests" is on for this.
**Why:** Owner asked for a fixer. The daily Content Integrity Agent found the outage's cause but only 32h later, and it is report-only. Feed text is untrusted, so the agent gets minimal tools and permissions, and the owner always reviews the PR.

---

## Session: 2026-09-25 (later) — owner feedback on phone layout and grouping

### Grouping — same news from different outlets only; best reputation leads
**Decision:** The model is told to group only different outlets reporting the same news (the same development); follow-ups with something new stay separate. Code enforces at most one article per outlet per group. The lead is the most reputable outlet (official first), not the longest summary. Grouping spend is tracked per month and capped at US$3 in code; past the cap it falls back to word matching.
**Why:** Owner: "Don't blend stories just because they look the same… pick the one with the best reputation." A live group had merged two articles from one outlet, including a follow-up, under the ACSC alert. Traffic data isn't available from the feeds, so reputation is the signal. Owner set the $3/month limit.

### Layout — centred logo; lighter, reordered phone layout; tap-through explorer
**Decision:** Logo centred in the header (nav or menu button left, theme toggle right). On phones: word of the day as a slim line at the top, then alert, news, estimate, exploited/scam as a pair, crime types, tip, tool updates last; tighter panels, no cue lines, 5 news items. The explorer shows the list, then the item full-width with a back button.
**Why:** Owner feedback: news was too far down on phones, and the mobile version should be lighter and structured differently.

---

## Session: 2026-09-25 — redesign and story grouping

### Dashboard — bento overview + split-view explorer
**Decision:** The dashboard is a grid of panels; each opens an explorer (list left, detail right) at its topic, with tabs across topics, deep links (`#news` etc.) and a View Transitions animation (skipped under reduced motion). Replaces the tracker/feed/sidebar layout.
**Why:** Owner picked this combination from three prototypes after rejecting the first three visual directions. It shows everything at a glance and gives each item a full view without leaving the page.

### Visual style — soft, modern, not "AI-built"
**Decision:** Host Grotesk + Spline Sans Mono, soft grey paper, white panels, ink active states, the logo's colours reduced to a butter tint and an orange accent. Removed emoji icons (28 on Resources), "↗" arrows, tiny letter-spaced capitals, hairline borders, accent rails and orange-tinted active pills. Light and dark themes with a header toggle.
**Why:** Owner feedback that the site looked like many other Claude-built sites; references were Corekit, Podium and Metic. The removed patterns are the common tells of AI-generated design.

### News — one entry per story (AI grouping)
**Decision:** `scripts/stories.py` asks Claude Haiku 4.5, once per changed run, which articles report the same event; the answer is schema-validated and only groups — no generated text reaches the site. Cached on the `data` branch; falls back to a strict headline match that never pairs same-outlet items.
**Why:** The Medicare/OpenAI incident appeared six times. Word-matching experiments either missed duplicates or merged unrelated stories (Salesbleed with an AI-chatbot campaign); a language model separates "same event" from "same topic". Owner approved the cost (~$0.004 per call, a few dollars a month at most) on the existing API key, billed separately from any Claude subscription. The Sources page discloses it.

### Pipeline — ACSC unreachable from GitHub
**Decision:** Direct ACSC feeds get one 20s attempt; on failure a Google News search of ACSC's alerts section is used, with no threat level (Google drops the prefix). The celebrity title filter no longer blocks "actor".
**Why:** GitHub runs showed cyber.gov.au timing out every time, so no ACSC item had ever reached the live site; "threat actor" headlines (including an ACSC advisory) were being dropped. Restoring severities from GitHub would need a relay outside GitHub — not built.

---

## Session: 2026-09-25 — AI Guide made tool-agnostic

### AI Guide — general prompts only
**Decision:** Removed the tool selector, per-tool privacy cards and safety badge, and the Zoom/Word/Excel/Canva prompts (their useful ideas became general prompts: first draft, find patterns in data, plan a flyer/post; the Zoom summary merged into minutes). Per-tool privacy detail is replaced by one plan-based note in "What not to share". Added a five-step "Writing your own prompt" card.
**Why:** Owner decision: the page should offer generally useful prompts for any LLM. Only 4 of 49 prompts were tool-specific, so the filter barely changed anything.

### AI Guide — prompts rewritten against a review
**Decision:** Scam checks give a Likely scam / Unclear / Likely genuine verdict and never "safe", ask for sender and link addresses, and use verified Australian contacts (ReportCyber, Scamwatch, IDCARE 1800 595 160, ACSC hotline 1300 292 371) with an instruction not to supply other phone numbers. Prompts that produce facts (status update, business case, self-assessment, minutes, notifications) must use only the user's input and mark gaps [NEEDS INPUT]. The log-analysis prompt tells users to replace IPs/hostnames/usernames first. The breach notification lists the NDB statement contents. The CVE prompt must not guess about unknown CVEs. Shared lines live in constants in ai-guide.js.
**Why:** The old wording could falsely reassure people about scams, invite AI-invented phone numbers, produce made-up facts, and contradicted the page's own "don't paste system details" rule.


### Pipeline — official ACSC items always included; threat levels only from ACSC
**Decision:** ACSC alert/advisory feeds are flagged `official`, always kept and tagged AU Cyber. Their threat level comes from the ACSC title prefix ("CRITICAL ALERT:" → Critical). All other articles get no threat level. Keyword matching uses whole-word regexes.
**Why:** The keyword gate was dropping real ACSC alerts (e.g. "HIGH ALERT: Risks of AI misalignment…" matched no keyword) while keyword-guessed severity put red Critical badges on product launches ("SpiderSilk Hunts External Threats…"). A security site can't show guessed severity.

### Pipeline — blocklist matches hostnames
**Decision:** `is_blocked()` parses the hostname and matches the domain or its subdomains.
**Why:** Substring matching made the blocked `news.com.au` match `itnews.com.au`, so every iTnews article was silently dropped for weeks.

### Pipeline — no invented CVE severity; KEV fields passed through
**Decision:** Removed `severity` (previously "CRITICAL if ransomware else HIGH"). The panel shows ransomware use and CISA's fix-by date instead.
**Why:** KEV has no severity score; the label was fabricated.

### Pipeline — AI briefing removed
**Decision:** Deleted `generate_briefing()` and the `ANTHROPIC_API_KEY` dependency. `briefing.json` now holds only the featured story.
**Why:** Its output hadn't been shown anywhere since 2026-08-18, but it still called the API on every run.

### Data — ISO 8601 UTC dates; plain-text summaries
**Decision:** All stored dates are ISO UTC and formatted in the browser with `Australia/Sydney`. Feed text is stored as plain text (tags stripped, entities decoded once) and escaped on render via `esc()`/`safeUrl()`.
**Why:** The fixed +10 offset was an hour wrong during AEDT. The old strip-then-decode order could turn `&lt;img onerror…` into live markup after truncation.

### Dashboard — tracker follows the current financial year
**Decision:** The FY start is computed from today's date; labels are generated. Stats corrected against the ASD report PDF: individual average is $33,000 (↑8%) — $36,633 is the overall average. The crime chart shows top-3 types for individuals and businesses as separate bars.
**Why:** The tracker was still counting from 1 July 2025 in September 2026 (about 104k "FY 2025–26" reports, above the annual total). The old stacked bar mixed ransomware-share-of-incidents with report shares and added an "Other" slice to figures that overlap.

### Dashboard — threat intel panel → sidebar links; weather widget removed
**Decision:** The toggle that hid the whole dashboard to show four links is gone; the links sit permanently in the sidebar. The geolocation weather widget is removed from every page.
**Why:** A permission prompt on page load contradicts "no tracking" and has nothing to do with the site.

### Resources — breach checker replaced with a link to HIBP
**Why:** HIBP's email API requires a paid key sent server-side (returns 401 with no CORS header), so the in-page checker could never succeed.

### Security — strict CSP, self-hosted fonts, no third-party assets
**Decision:** `script-src 'self'` plus the hash of the one `<head>` theme snippet (no `'unsafe-inline'`); fonts self-hosted; tool icons are CSS monograms. Duplicate `frame-src` (which still allowed cyberattackmap.net) removed.
**Why:** Three of the six Simple Icons URLs had started returning 404, and the Google Fonts/jsDelivr import chain blocked rendering and sent visitor IPs to third parties.

### Tooling — tests and a real audit in CI
**Decision:** `tests/test_fetch.py` (pytest) and a rewritten `scripts/audit.py` run in `ci.yml` and before every scheduled fetch.
**Why:** The old audit checked for strings (147/147 passed while all the above were broken) and enforced a false "no backticks" rule.

### Owner decisions (2026-09-25)
- **Audience: anyone.** Removed the RTO/VET, EdTech and Education tags, the ASQA/ITECA feed, VET domains from the Google News allowlist, and the unused `audience`/`relevance` fields. Topic tags are now AU Cyber, AI & Tools, Scams, Compliance.
- **Domain: none for now.** Canonical, OG and sitemap URLs use `https://boenwip.github.io/cyber-dashboard/`. If a domain is added later: `CNAME` file + DNS, then update those URLs.
- **Annual report figures: update when ASD publishes.** All figures moved to `data/annual_report.json` (the dashboard renders from it; audit validates it). `annual_report_watch.yml` checks daily for the next report and opens one issue with the update checklist.

### Deploy from Actions; data snapshots on a `data` branch
**Decision:** Pages now deploys from `deploy.yml` (source: GitHub Actions) instead of the `main` branch. Generated data files are no longer committed to `main`; each run seeds from the `data` branch, fetches, publishes, and commits the snapshot back to `data` (normal commits, no force-push). `save_json()` keeps the previous file when a fetch returns nothing.
**Why:** Owner approved. Keeps `main` history to real changes (it was ~25 bot commits a weekday), makes every deploy tested and audited, and gives the Content Integrity Agent — whose web access is blocked — a git-readable record of what was live.

---

## Session: 2026-08-18

### Homepage — AI briefing moved from header popup to inline section
**Decision:** Removed the "Briefing" header button and the fixed-position `.briefing-popup`/`.briefing-backdrop` modal entirely. The full plain-English briefing paragraph now renders as a `<section class="briefing-section">` in the page flow, directly after the tracker and before the news feed — hidden by default, shown only once `briefing.json` loads successfully.
**Why:** `TODO.md`'s homepage UX brief ranks "Today's briefing — the 'so what'" as the #2 priority, right after the live tracker. It was previously the least visible thing on the page — a small button among three others in the header, requiring a click to reveal a modal. Promoting it to always-visible content matches its stated priority; removing the popup also declutters the header by one button.

### Homepage — Word of the Day demoted to an ambient footer element
**Decision:** Moved the `.wotd-strip` block from directly under the header (page position #1) to just above the footer (last, position #5), and added a `.wotd-strip--ambient` modifier in `dashboard.css` (index.html only) that drops its background tint and mutes the label/term colour to `var(--text-4)`.
**Why:** The brief explicitly ranks Word of the Day #4 — "ambient, educational, low pressure" — but it was rendering as the first, most visually prominent thing on the page (full-width, accent-coloured, its own background block), ahead of the tracker itself. Repositioning and muting it matches the stated hierarchy without removing the feature. Scoped to index.html only — Word of the Day still leads on Reference/Resources/AI Guide/Sources, where there's no competing hero content to rank it against.

### Tracker — Stats list changed from 5 stacked rows to a 2-column tile grid
**Decision:** `.tracker-stats` now wraps the five FY24-25 stats in a `.ts-grid` (2 columns, 3 rows) instead of a single-column flex list. Each `.ts-item` stacks its value above its label instead of the two sitting side-by-side across the full column width.
**Why:** User feedback: the hero column's 5 full-width rows made it the tallest of the three tracker columns, and since `.tracker-body` uses `align-items: stretch`, that height got imposed on the story column too — producing a large dead gap between the "Today's Story" card and the `count-voice` quote pinned to the bottom. Cutting the stat list from 5 rows to 3 shrinks the stretch target directly, which closes the gap in the story column as a side effect — same fix, two symptoms. All five stats stay fully visible; nothing was removed.

### Tracker — CVE column height fixed at 300px instead of scaling with viewport
**Decision:** `.tracker-col--cve`'s `max-height` changed from `clamp(260px, 42vh, 420px)` to a flat `300px`.
**Why:** The grid-tile change above fixed the gap on this session's test displays, but the user's own MacBook still showed it. Root cause: on a tall enough viewport, `42vh` hits the 420px ceiling, making the CVE column (which usually holds only ~3 short entries) the tallest of the three tracker columns instead of the hero column — so `align-items: stretch` recreated the same gap from a different source. Verified by direct measurement: at a ~1300px-tall test viewport, the CVE column pre-fix computed to 420px vs 300px post-fix, confirming the height no longer depends on screen size. This sandbox's display physically caps around 980px tall, so the original bug couldn't be reproduced here by resizing — it was only caught because the user checked on a taller real display and reported it back.

### Tracker — Hero column tightened further (counter 52px→46px, tighter stat/button spacing)
**Decision:** Reduced `.count-num` from 52px to 46px, and trimmed several margins/paddings in `.tracker-stats`/`.ts-grid`/`.ts-link` (roughly 42px total height saved).
**Why:** Even after the CVE fix, the hero column's own content (counter + 2×2 stat grid + button) was still ~177px taller than the story column's content, so `align-items: stretch` still left a visible (now constant, not resolution-dependent) gap. User asked to close more of it. All content remains fully visible — this was spacing/type-scale tightening, not removal.

### Homepage — "Today's Briefing" section removed; "Today's Story" now algorithmic, not AI
**Decision:** Removed the `.briefing-section` entirely (added earlier this session). `generate_featured_article()` (an AI call that picked "the most significant story") replaced with `select_trending_article()` in `scripts/fetch_cyber_news.py` — a non-AI function that clusters recent articles by shared significant title words (≥50% overlap of meaningful words, stopwords excluded) and picks whichever cluster spans the most distinct sources, falling back to the single most recent article on a quiet news day. `renderFeaturedStory()` in `dashboard.js` now shows the article's own RSS summary (truncated to 140 chars) instead of an AI pull-quote, plus a "Covered by N sources" note when N > 1. `generate_briefing()`/`briefing.json`'s `briefing` field are left running server-side (unused by the UI now) rather than removed, in case they're wanted elsewhere later.
**Why:** User flagged that "Today's Story" and "Today's Briefing" were reading as redundant — confirmed with today's actual data: the briefing's opening sentence was a near-paraphrase of the featured pull-quote, because both were independent, uncoordinated AI calls each picking "the most significant story" from the same article pool with no awareness of each other. Rather than coordinating the two AI calls, the user preferred removing the duplication at the root: pick the story algorithmically by real cross-source coverage instead of AI opinion, and drop the second element entirely. Also fixed in passing: `strip_html()` wasn't decoding `&apos;`, which showed up literally in the first real-data test of this feature.
**Note:** `deduplicate()`'s existing substring-based title matching (used to collapse near-identical titles for the feed itself) is deliberately too strict to catch same-story-different-outlet cases — different publishers rarely phrase headlines identically. `select_trending_article()` uses its own looser, separate word-overlap clustering rather than loosening `deduplicate()`, to avoid any risk of the feed itself starting to incorrectly merge genuinely different articles.

---

## Session: 2026-05-20 (continued)

### Reference page — tab default
**Decision:** OWASP Web is the default active tab on reference.html (not Glossary).
**Why:** OWASP is the primary new content. Users arriving from the nav link will see the richest new material first. Glossary is familiar — it's always there if you click the tab.

### Reference page — tab structure
**Decision:** Five tabs: OWASP Web | OWASP API | OWASP LLM | Essential Eight | Glossary. Glossary tab reuses all existing definitions JS/CSS. Hash-based tab navigation (`reference.html#e8` etc.).
**Why:** Consolidates all reference/educational content in one destination. Definitions page kept as-is initially (backward compat); superseded the same day (commit `3e33bf8`, 2026-05-20) — `definitions.html` is now a meta-refresh redirect to `reference.html#glossary` since Reference fully replaced it. Nav updated to point to Reference everywhere.

### AI Guide — situation categories
**Decision:** Five situation categories replace the old activity-based ones: Staying Safe | Everyday Work | Writing & Comms | Understanding Something | Your Day-to-Day.
**Why:** People approach AI with a situation in mind ("I need to write an email"), not an activity type. Situation-first matches mental model.

### AI Guide — prompt tone and audience
**Decision:** All prompts written for "I wouldn't even know how to do that" — complete beginners. No assumed competence. Security prompts target top everyday threats (phishing, scam calls, password advice, suspicious links, public Wi-Fi). Life prompts cover genuine day-to-day needs (prioritise your day, draft a complaint, handle a hard conversation).
**Why:** The site is for everyone. Prompts that assume competence don't help the people who need them most.

### Light mode — surface and border tokens
**Decision:** Light theme surfaces more differentiated: `--surface: #fdfbf6` (near-white warm), `--surface2: #e6e2d8` (clearly recessed), borders increased to `rgba(0,0,0,0.09)` / `rgba(0,0,0,0.17)`.
**Why:** Previous values (`rgba(0,0,0,0.06)` borders, surfaces within 3% lightness of each other) made cards visually indistinguishable from the page background. Cards were invisible as distinct UI elements.

### Navigation — 4 flat links, Reference replaces Definitions + OWASP
**Decision:** Nav is now: Dashboard | Reference | Resources | AI Guide. External OWASP link removed. "Definitions" renamed to "Reference". WOTD "Full glossary" link on index.html updated to `reference.html#glossary`.
**Why:** External link in the main nav was a dead end. All OWASP content now lives on-site in the Reference page. Keeps the flat-4 constraint.

---

## Session: 2026-05-19 / 2026-05-20

### AI Guide — Prompt audience and tone
**Decision:** Prompts written for "I wouldn't even know how to do that" — complete beginners, not IT staff. Mix of security-awareness prompts (top threats for everyday office workers) and general productivity/day-to-day prompts (improve your day, handle basic tasks). Not a power-user guide.
**Why:** The site is for everyone. If the content assumes competence it doesn't help the people who most need it.

### AI Guide — Tool filter behaviour
**Decision:** Selecting a tool filters ALL visible prompts to that tool. Not a jump-to-section — the whole prompt set changes.
**Why:** User confirmed this directly. Cleaner interaction model: one tool selected = one context, everything scoped to it.

### AI Guide — Tool selector at top
**Decision:** AI Tools section lives at the top of `ai-guide.html`, not as a separate page or nav item.
**Why:** User selects their tool first (Claude, ChatGPT, Copilot, Gemini, Canva, Zoom), then sees prompts in that context. Tool-first ordering matches how people actually approach AI — they have a tool, they want to know what to do with it. Keeps nav at 4 items.

### Navigation — Flat nav, internal tabs
**Decision:** Main nav stays flat at 4 links. Pages with multiple sections (Reference, AI Guide) use internal JS show/hide tabs — one URL, content switches in place.
**Why:** Dropdowns are a pain on mobile, add JS complexity, and obscure structure. Internal tabs are simpler, more accessible, and easier to build on a static site.

### Essential Eight — Moved to Reference page
**Decision:** Removed Essential Eight from the dashboard sidebar. Will live on the Reference page alongside OWASP.
**Why:** It's reference/framework content, not live data. Sitting next to Tool Updates (dynamic, timely) was the wrong context. Sidebar should be dynamic content only.

### Sidebar — Tool Updates only, sticky
**Decision:** Sidebar is now Tool Updates only. Sticky positioning (`top: 70px`) so it stays in view while the main feed scrolls.
**Why:** Cleaner, more purposeful. Dynamic content in a dedicated panel. Sticky sidebar is better UX than a fixed-height trapped container.

### Page scroll — Natural scroll, no fixed-height feed
**Decision:** Removed `height: calc(100vh - 460px)` from `#articles-container`. Articles now flow naturally and the page scrolls through them all.
**Why:** The fixed-height container created a "you hit the bottom quickly" feeling. Natural scroll gives the feed room to breathe and feels less like a widget.

### Reference page — Replaces Definitions
**Decision:** `definitions.html` becomes `reference.html` (or renamed in nav to "Reference"). Contains: OWASP Top 10 (Web), OWASP API Top 10, OWASP LLM Top 10, Essential Eight, Glossary — as tabbed sections.
**Why:** Definitions alone is thin. Grouping all reference/educational content in one place gives users a single destination for "I need to understand something."

### OWASP scope — All three Top 10 lists
**Decision:** Include OWASP Web Top 10 (2021 edition at the time; updated to the 2025 edition once it superseded 2021), API Top 10, and LLM Top 10.
**Why:** Site assists people using AI, so LLM Top 10 is directly relevant. API Top 10 rounds out the reference for developers and IT professionals.

### Featured story — AI-picked, stored in briefing.json
**Decision:** `generate_featured_article()` in fetch script uses Claude Haiku to pick the most notable article from each run and write a one-sentence pull quote. Stored as `featured` in `briefing.json`.
**Why:** "Most popular" requires analytics. Day-seeded random risks dull picks. AI editorial selection gives quality and daily refresh without a backend.

### Tracker blurb — 7 rotating messages, day-seeded
**Decision:** `count-voice` paragraph cycles through 7 pre-written messages picked by day-of-epoch. Same message all day, new one each day.
**Why:** User wanted it to feel like new content daily. Static array + date seed is zero-dependency, fully offline, consistent within a day.

### Tracker blurb — Tone direction A+B
**Decision:** Blurbs blend contextualising the counter range (A) with demystifying cybercrime as opportunistic/preventable (B). Not dramatic, not Matrix-thriller, not robotic.
**Why:** "From a $30 phishing text to a ransomware attack on a hospital" contextualises range. "Most of it isn't sophisticated" demystifies. Together they say something real without performative drama.

### Count numeral font — Inter, tabular
**Decision:** `count-num` uses `'Inter'` (not Space Grotesk or Hack), 52px bold, `font-variant-numeric: tabular-nums`.
**Why:** Space Grotesk has a dotted zero. Hack is a code font — wrong register for a hero counter. Inter has clean zeros. Tabular numerals prevent width-jitter as the count ticks up.

### Heading font — Space Grotesk
**Decision:** `h1–h4` use Space Grotesk (400–700, loaded from Google Fonts). Body stays Inter.
**Why:** Space Grotesk adds character to headings without competing with the logo. Geometric, modern, personality without quirk.

### Logo — No change to asset
**Decision:** The `pseudosec.png` logo stays as-is. The 3D extrusion is part of the brand.
**Why:** The converging perspective is inherent to the logo artwork. Header gap (column-gap removed, logo stays centred) addresses perceived crowding in CSS, not the image.

### Favicon — Branded SVG
**Decision:** Inline SVG favicon: dark rounded square (#0f0d0b), bold lowercase "p" in yellow (#f8ce2a) with orange (#e07830) offset shadow — mimics the logo's 3D extrusion at small scale.
**Why:** The shield emoji was completely off-brand. The "p" with orange shadow is recognisable at 16px and directly references the logo mark.

### Colour — Orange as secondary accent (#e07830)
**Decision:** `--orange: #e07830` added as a second accent token. Used for hover states, interactive moments, warning-adjacent UI. Distinct from `--accent` (yellow, reserved for active/selected states).
**Why:** Orange comes directly from the logo extrusion — it's already in the brand, just unused. Gives hover states warmth and creates a two-colour interactive language (yellow = selected, orange = hover/active).

### Colour — Dark theme backgrounds warmed
**Decision:** `--bg: #0f0d0b`, surface layers follow. Cold-blue-black (#0d0f14) replaced with warm near-black.
**Why:** Cold dark backgrounds fought the warm yellow/orange logo. Warm dark lets the brand colours breathe and feel intentional rather than dropped onto a generic dark theme.

### Colour — Light theme accent shifted to warm amber
**Decision:** Light mode `--accent: #c85200`, text family shifted from navy (#0D3B66) to warm dark brown (#1a1208).
**Why:** Navy on warm cream backgrounds (light mode) created a hot/cold clash. The brand identity is warm. Amber accent + warm brown text coheres with the logo's yellow/orange family.

### Tracker — Natural column height with sticky voice
**Decision:** `tracker-body` uses `align-items: stretch`. `count-voice` uses `margin-top: auto` to anchor to the bottom of the hero column. Hero column is `display: flex; flex-direction: column`.
**Why:** `align-items: start` left empty space at the bottom of the hero column when the CVE column was taller. Stretch + auto margin fills the gap purposefully — data at top, human voice at bottom.

### Tracker — Merged crime chart, human voice
**Decision:** Crime type distribution chart merged into the tracker section (`.tracker-crime`). Removed standalone `.crime-chart`. Added `.count-voice` paragraph with human-register writing.
**Why:** Two separate sections covering the same dataset felt redundant. Merged gives the tracker completeness. Human voice makes the counter feel real rather than just a number.

### Source quality — APPROVED_DOMAINS allowlist
**Decision:** Google News proxy articles only accepted if publisher is in `APPROVED_DOMAINS`. Direct RSS feeds always trusted.
**Why:** Broad Google News keyword queries pulled low-quality/irrelevant content. Allowlist ensures only credible, relevant publications reach the feed.

### File structure — Organised into subdirectories
**Decision:** `data/`, `scripts/`, `assets/`, `docs/` subdirectories. All JSON data files in `data/`, Python scripts in `scripts/`, images in `assets/`.
**Why:** Root was cluttered with a mix of HTML, CSS, JS, JSON, Python. Subfolders make the project navigable and separate concerns.

### Threat map — Replaced iframe with Threat Intel panel
**Decision:** Removed `cyberattackmap.net` iframe (unreliable, CSP issues). Replaced with 4-card curated Threat Intel panel linking to Cloudflare Radar, CISA KEV, ASD Advisories, Scamwatch Alerts.
**Why:** The external embed was flaky and blocked by CSP. Curated links are more reliable and more actionable. Cloudflare Radar embed can be swapped in later when the user retrieves the embed code.

### Header — 3-column CSS grid
**Decision:** `site-header` uses `grid-template-columns: 1fr auto 1fr` with logo centred in the auto column.
**Why:** Flex-based header couldn't reliably centre the logo. Grid gives explicit column control — nav fills left 1fr, logo sits in the auto centre column, utility buttons fill right 1fr.

---

## Pending decisions (open)

- **Light mode** — still some rough edges, needs another pass

## Resolved since last update

- **AI Guide tab names** — done. Situation-based categories shipped: Staying Safe | Everyday Work | Writing & Comms | Understanding Something | Your Day-to-Day (`ai-guide.js`).
- **AI Guide audience toggle** — done. "Everyone / Security & IT" segmented control shipped (commit `3e33bf8`, 2026-05-20); 'pro' prompts hidden by default, revealed in Security & IT mode.
- **Sidebar empty space** — filled with a "Tip of the day" panel above Tool Updates.
