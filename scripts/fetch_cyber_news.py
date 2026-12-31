# fetch_cyber_news.py
# -------------------------------------------------------
# Fetches news from RSS feeds, tags each article, and saves:
#   - data/news.json         (Zone 1: Cyber & Sector news)
#   - data/tool_updates.json (Zone 2: Tool product updates)
#   - data/cve.json          (CISA Known Exploited Vulnerabilities)
#   - data/briefing.json     (Featured "Today's Story")
# All dates are stored as ISO 8601 UTC; the browser formats them
# in Australia/Sydney time.
#
# HOW TO RUN:
#   1. Install required library (only once):
#      pip install feedparser
#   2. Run from the repo root:
#      python scripts/fetch_cyber_news.py
# -------------------------------------------------------

import feedparser
import json
import datetime
import email.utils
import html
import re
import urllib.request
import urllib.error
import urllib.parse
import socket

import stories


# -------------------------------------------------------
# SOURCE BLOCKLIST
# Articles from these domains are excluded regardless of feed
# Prioritises factual, credible sources only
# -------------------------------------------------------

BLOCKED_DOMAINS = [
    # TV episode pages, not articles (Google News returns them for site:abc.net.au)
    "iview.abc.net.au",
    # Murdoch / News Corp Australia
    "theaustralian.com.au",
    "heraldsun.com.au",
    "dailytelegraph.com.au",
    "couriermail.com.au",
    "adelaidenow.com.au",
    "perthnow.com.au",
    "townsvillebulletin.com.au",
    "cairnspost.com.au",
    "goldcoastbulletin.com.au",
    "skynews.com.au",
    "foxnews.com",
    "nypost.com",
    # Nine Entertainment / tabloid
    "9news.com.au",
    "news.com.au",
    "dailymail.co.uk",
    # Seven West Media
    "7news.com.au",
    "7news.com",
    "thewest.com.au",
    # Low quality / clickbait
    "buzzfeed.com",
    "ladbible.com",
    "unilad.com",
    "viral.com",
    "loyaltylobby.com",
    "corbado.com",
    "oz-arab-media.com",
    "ozarabmedia.com",
    "vocal.media",
    "medium.com",
    "glam-adelaide.com.au",
    "glamadelaide.com.au",
]


# Keywords that indicate irrelevant celebrity/tabloid content
# Deliberately no bare "actor": in security news it almost always means "threat actor".
BLOCKED_TITLE_KEYWORDS = [
    "nude photo", "naked", "sex tape", "celebrity hack", "snapchat leak",
    "onlyfans", "nudes leaked", "intimate images", "revenge porn",
    "bachelor", "bachelorette", "reality tv", "kardashian", "taylor swift",
    "rebel wilson", "celebrity", "actress", "leaked photo", "influencer",
    "tiktok star", "youtube star",
    # Newsroom housekeeping, not news
    "reader callout", "tell us your experience", "– cartoon", "- cartoon", "letters - the guardian",
    "support cyber journalism", "webinar:",
]

# Trade press republishes vendor announcements ("X launches Y", "X named a leader"). Applied only to
# feeds marked "trade": the same words from iTnews or the ABC are usually a real story.
VENDOR_PR = re.compile(
    r"\b(launch(es|ed)?|unveils?|introduces|debuts?|rolls out|partners? (with|to)|partnership|teams up"
    r"|appoints?|hires|promotes|(is )?named|recogni[sz]ed|tops|wins?|awarded|raises \$|secures \$|funding"
    r"|acquires?|expands|extends|integrates?|achieves|certification|joins|opens)\b", re.I)

def host_matches(link, domains):
    """True if the link's hostname is one of `domains` or a subdomain of one.
    Matching on the parsed hostname (not a substring of the URL) matters:
    "news.com.au" must not match "itnews.com.au"."""
    try:
        host = (urllib.parse.urlparse(link).hostname or "").lower()
    except ValueError:
        return False
    return any(host == d or host.endswith("." + d) for d in domains)


def is_blocked(link, title=""):
    """Return True if the article should be excluded based on source domain or title keywords."""
    if link and host_matches(link, BLOCKED_DOMAINS):
        return True
    title_lower = title.lower()
    return any(kw in title_lower for kw in BLOCKED_TITLE_KEYWORDS)


# -------------------------------------------------------
# ZONE 1: NEWS FEEDS
# APPROVED DOMAINS — Google News results are kept only if the
# publisher link (entry.source.href) is on one of these sites.
# Direct RSS feeds (non-Google-News) are always trusted.
# -------------------------------------------------------

APPROVED_DOMAINS = {
    # Government / authoritative
    "scamwatch.gov.au", "cyber.gov.au", "asd.gov.au", "cisa.gov",
    "oaic.gov.au", "accc.gov.au",
    # Specialist AU cyber / tech press
    "cyberdaily.au", "australiancybersecuritymagazine.com.au",
    "securitybrief.com.au", "itnews.com.au", "zdnet.com",
    # Reputable AU general tech / news
    "abc.net.au", "theguardian.com", "smh.com.au", "afr.com",
    "theconversation.com", "crikey.com.au",
    # High-quality international cyber
    "krebsonsecurity.com", "troyhunt.com", "risky.biz",
    "darkreading.com", "404media.co", "theregister.com",
    "arstechnica.com", "wired.com", "bleepingcomputer.com",
    "threatpost.com", "securityweek.com", "infosecurity-magazine.com",
}


NEWS_FEEDS = [
    # ── Government & Official ──
    # "official": always included and tagged Cyber, whatever the keywords say.
    # These are the only items that carry a threat level (see official_threat()).
    {
        "name": "ACSC Alerts",
        "url": "https://www.cyber.gov.au/rss/alerts",
        "official": True,
        "timeout": 20,
    },
    {
        "name": "ACSC Advisories",
        "url": "https://www.cyber.gov.au/rss/advisories",
        "official": True,
        "timeout": 20,
    },
    {
        "name": "Google News — ScamWatch",
        "url": "https://news.google.com/rss/search?q=site:scamwatch.gov.au+when:30d&hl=en-AU&gl=AU&ceid=AU:en"
    },
    # ── Australian Cyber & Tech News (direct RSS — always trusted) ──
    {
        "name": "Australian Cyber Security Magazine",
        "url": "https://australiancybersecuritymagazine.com.au/feed",
        "trade": True,
    },
    {
        "name": "Security Brief Australia",
        "url": "https://securitybrief.com.au/feed",
        "trade": True,
    },
    {
        "name": "iTnews",
        "url": "https://www.itnews.com.au/RSS/rss.ashx"
    },
    {
        # "trusted": every post is security news, but titles like "Weekly Update 531: Optimizely"
        # carry no tag keyword, so 7 of 8 posts were dropped. Kept and tagged Cyber instead.
        "name": "Troy Hunt Blog",
        "url": "https://www.troyhunt.com/rss/",
        "trusted": True,
    },
    {
        "name": "404 Media",
        "url": "https://www.404media.co/rss"
    },
    {
        "name": "Risky Business",
        "url": "https://risky.biz/feeds/risky-business/",
        "trusted": True,
    },
    {
        "name": "Dark Reading",
        "url": "https://www.darkreading.com/rss.xml"
    },
    {
        "name": "Krebs on Security",
        "url": "https://krebsonsecurity.com/feed/"
    },
    # Direct feeds come before the Google News searches of the same outlets: they carry a real
    # summary and a direct link, and deduplicate() keeps the first copy.
    {
        "name": "The Guardian",
        "url": "https://www.theguardian.com/technology/data-computer-security/rss"
    },
    {
        "name": "BleepingComputer",
        "url": "https://www.bleepingcomputer.com/feed/"
    },
    # ── Google News: site-scoped queries only (vetted outlets) ──
    {
        "name": "Google News — Guardian AU Cyber",
        "url": "https://news.google.com/rss/search?q=site:theguardian.com+australia+cyber+security&hl=en-AU&gl=AU&ceid=AU:en"
    },
    {
        "name": "Google News — ABC Tech",
        "url": "https://news.google.com/rss/search?q=site:abc.net.au+cyber+security+scam&hl=en-AU&gl=AU&ceid=AU:en"
    },
    {
        "name": "Google News — Bleeping Computer AU",
        "url": "https://news.google.com/rss/search?q=site:bleepingcomputer.com+australia&hl=en-AU&gl=AU&ceid=AU:en"
    },
    {
        "name": "Google News — The Register AU",
        "url": "https://news.google.com/rss/search?q=site:theregister.com+australia&hl=en-AU&gl=AU&ceid=AU:en"
    },
    {
        "name": "Google News — Privacy & Compliance AU",
        "url": "https://news.google.com/rss/search?q=(site:abc.net.au+OR+site:theguardian.com)+privacy+act+australia&hl=en-AU&gl=AU&ceid=AU:en"
    },
]


# -------------------------------------------------------
# ZONE 2: TOOL UPDATE FEEDS
# -------------------------------------------------------

# cyber.gov.au often times out from cloud/datacentre networks (it does from GitHub
# Actions). When both direct ACSC feeds return nothing, this Google News search of
# cyber.gov.au is used instead. Google News drops ACSC's "HIGH ALERT:" style
# prefixes, so these items are marked official with NO threat level — the site
# shows them as ACSC items without inventing a severity.
# The search can't be limited to the alerts section by path (alert URLs no longer
# share one Google indexes), so it searches the whole site for the last 14 days (the
# alert bar's window; without a limit Google fills its 100 results with old pages) and
# build_article() keeps only alert-like headlines (ACSC_ALERT_WORDS).
ACSC_FALLBACK_FEED = {
    "name": "ACSC (via Google News)",
    "url": "https://news.google.com/rss/search?q=site:cyber.gov.au+when:14d&hl=en-AU&gl=AU&ceid=AU:en",
    "official": True,
    "severity_known": False,
}


TOOL_FEEDS = [
    {
        "name": "Google Workspace Updates",
        "tool": "Google Workspace",
        "url": "https://workspaceupdates.googleblog.com/feeds/posts/default"
    },
    {
        "name": "Google Chrome Releases",
        "tool": "Google Chrome",
        "url": "https://chromereleases.googleblog.com/feeds/posts/default"
    },
    {
        "name": "Microsoft 365 Blog",
        "tool": "Microsoft 365",
        "url": "https://www.microsoft.com/en-us/microsoft-365/blog/feed/"
    },
    {
        "name": "Google News — Microsoft 365",
        "tool": "Microsoft 365",
        "url": "https://news.google.com/rss/search?q=Microsoft+365+Word+Excel+update+feature+when:30d&hl=en-AU&gl=AU&ceid=AU:en"
    },
    {
        "name": "Google News — ChatGPT Updates",
        "tool": "AI Tools",
        "url": "https://news.google.com/rss/search?q=ChatGPT+OpenAI+update+new+feature+when:30d&hl=en-AU&gl=AU&ceid=AU:en"
    },
    {
        "name": "Google News — Canva Updates",
        "tool": "Canva",
        "url": "https://news.google.com/rss/search?q=Canva+new+feature+update+when:30d&hl=en-AU&gl=AU&ceid=AU:en"
    },
    {
        "name": "Claude Code Releases",
        "tool": "Claude",
        "url": "https://github.com/anthropics/claude-code/releases.atom"
    },
    {
        "name": "Google News — Claude Updates",
        "tool": "Claude",
        "url": "https://news.google.com/rss/search?q=Anthropic+Claude+new+model+update+release&hl=en-AU&gl=AU&ceid=AU:en"
    },
]


# -------------------------------------------------------
# TAGGING RULES — TOPIC
# An article can match multiple topic tags
# -------------------------------------------------------

TOPIC_TAG_RULES = [
    {
        "tag": "Cyber",   # any cyber story, Australian or not (was "AU Cyber")
        "keywords": [
            "acsc", "asd", "cyber.gov", "auscert",
            "critical infrastructure", "ransomware",
            "phishing", "data breach", "vulnerability", "vulnerabilities", "cve",
            "malware", "threat actor", "exploit", "security patch",
            "security incident", "compromise", "security advisory",
            "cyber attack", "cyberattack", "cyber-attack", "cyberwarfare", "cybercrime",
            "breach", "hack", "hacker", "intrusion", "infiltrate",
            "unauthorised access", "unauthorized access", "credentials",
            "security controls", "zero-day", "spyware", "botnet", "ddos",
            "infostealer", "backdoor", "extortion", "data theft",
            "security weakness", "security flaw", "code execution",
        ]
    },
    {
        "tag": "AI & Tools",
        "keywords": [
            "ai", "artificial intelligence", "generative ai", "chatgpt", "copilot",
            "large language model", "llm", "machine learning", "chatbot",
            "agentic", "openai", "anthropic", "gemini", "frontier model",
            "open-weight", "deepfake",
        ]
    },
    {
        "tag": "Scams",
        "keywords": [
            "scam", "fraud", "scamwatch", "phishing", "impersonation",
            "deepfake scam", "romance scam", "investment scam",
            "ato scam", "mygov scam", "centrelink scam",
            "bank scam", "text scam", "email scam", "phone scam",
            "social engineering", "identity theft", "money mule",
        ]
    },
    {
        "tag": "Compliance",
        "keywords": [
            "privacy act", "privacy law", "oaic", "notifiable data breach",
            "ndb scheme", "gdpr", "compliance", "legislation", "legal requirement",
            "mandatory reporting", "incident reporting", "privacy commissioner",
            "information commissioner", "apra", "cps 234", "soci act",
            "security of critical infrastructure", "irap", "fined",
            "data protection", "information security policy",
            "ism", "essential eight", "iso 27001", "soc 2",
            "audit", "data governance", "data sovereignty",
        ]
    },
]


# -------------------------------------------------------
# THREAT LEVEL — official sources only
# ACSC alert titles carry their own severity ("CRITICAL ALERT: ...",
# "HIGH ALERT: ..."). Every other article gets no threat level: guessing
# severity from words like "critical" or "risk" in a headline mislabels
# product launches and podcasts as critical threats.
# -------------------------------------------------------

ACSC_PREFIX = re.compile(r"^\s*(CRITICAL|HIGH|MEDIUM|MODERATE|LOW)\s+ALERT\s*[:\-–]\s*", re.I)


def official_threat(title):
    """Return (threat_level, title_without_prefix) for an ACSC alert/advisory."""
    m = ACSC_PREFIX.match(title)
    if not m:
        return "Advisory", title
    level = m.group(1).capitalize()
    if level == "Moderate":
        level = "Medium"
    return level, title[m.end():].strip()


# -------------------------------------------------------
# HELPER: Dates
# Stored as ISO 8601 UTC ("2026-09-25T00:05:00Z"). The browser formats them
# in Australia/Sydney time, so daylight saving is handled correctly.
# -------------------------------------------------------

def iso_utc(dt):
    return dt.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def now_iso():
    return iso_utc(datetime.datetime.now(datetime.timezone.utc))


def parse_date(entry):
    """Return the entry's publish/update time as ISO 8601 UTC, or "" if unknown."""
    for key in ("published_parsed", "updated_parsed"):
        # feedparser warns when "updated*" is read but missing; check the raw dict first
        parsed = dict.get(entry, key)
        if parsed:
            try:
                return iso_utc(datetime.datetime(*parsed[:6], tzinfo=datetime.timezone.utc))
            except (TypeError, ValueError):
                pass
    for key in ("published", "updated"):
        raw = dict.get(entry, key)
        if raw:
            try:
                dt = email.utils.parsedate_to_datetime(raw)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=datetime.timezone.utc)
                return iso_utc(dt)
            except (TypeError, ValueError):
                pass
    return ""


# -------------------------------------------------------
# HELPER: Convert feed HTML to plain text
# Output is plain text only. Entities are decoded exactly once, after tags
# are removed, and the browser escapes everything on render, so no markup
# from a feed can reach the page as HTML.
# -------------------------------------------------------

def strip_html(text):
    text = re.sub(r"<[^>]*>", " ", text or "")
    text = html.unescape(text)
    # Escaped literals like "&lt;source&gt;" decode to tag-shaped text; swap in
    # angle quotes so it reads the same but can never be mistaken for markup.
    text = re.sub(r"<([a-zA-Z/!][^<>]*)>", "‹\\1›", text)
    text = re.sub(r"<(?=[a-zA-Z/!])", "‹", text)
    return " ".join(text.split())


def https_link(link):
    """Feeds (e.g. Blogger) often publish http:// links; the site only renders https."""
    link = (link or "").strip()
    return "https://" + link[7:] if link.lower().startswith("http://") else link


def truncate(text, limit):
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0].rstrip(" ,.;:") + "…"


# -------------------------------------------------------
# HELPER: Check if a Google News proxied article is from an approved domain
# Google News RSS titles often end with "- Publisher Name"
# -------------------------------------------------------

def is_approved_gnews(entry):
    """Approve a Google News item only when its publisher is in APPROVED_DOMAINS.
    Google News names the publisher's site on every item (<source url="https://www.theguardian.com">),
    so that hostname is checked. Matching words in the headline instead let any headline ending in
    "abc" or "wired" through, while rejecting "- The Guardian" and "- cyber.gov".
    Without a source, the publisher after the last " - " must exactly match a domain or its first
    label ("Scamwatch", "The Guardian" -> "theguardian")."""
    href = (entry.get("source") or {}).get("href", "")
    if href:
        return host_matches(href, APPROVED_DOMAINS) and not host_matches(href, BLOCKED_DOMAINS)
    title = strip_html(entry.get("title", ""))
    if " - " not in title:
        return False
    publisher = title.rsplit(" - ", 1)[1].lower().replace(" ", "")
    return any(publisher in (d, d.split(".")[0]) for d in APPROVED_DOMAINS)


# -------------------------------------------------------
# HELPER: Fetch a feed safely with timeout + User-Agent
# -------------------------------------------------------

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"


def fetch_feed(url, timeout=10, retries=0):
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=timeout) as response:
                data = response.read()
            return feedparser.parse(data)
        except (urllib.error.URLError, socket.timeout) as e:
            print(f"    Could not reach (attempt {attempt + 1}/{retries + 1}): {e}")
        except Exception as e:
            print(f"    Skipping (unexpected error): {e}")
            break
    return feedparser.FeedParserDict({"entries": []})


# -------------------------------------------------------
# HELPER: Tagging
# -------------------------------------------------------

def _keyword_regex(keywords):
    # Whole-word/phrase matching: "ism" must not match "tourism", "ato" must
    # not match "senator". Optional regular endings let "scam" match "scams",
    # "breach" match "breached" and "hack" match "hacking"; irregular forms
    # ("vulnerabilities") need their own entry.
    alts = "|".join(re.escape(k.lower()) for k in sorted(keywords, key=len, reverse=True))
    return re.compile(r"(?<![a-z0-9])(?:" + alts + r")(?:s|es|ed|d|ing)?(?![a-z0-9])")


# "Breach" of a rule rather than a system ("didn't breach standards", "breached the Privacy Act").
# Removed before Cyber matching, so the word only counts when something was broken into.
RULE_BREACH = re.compile(
    r"\bbreach(?:es|ed|ing)?\s+(?:of\s+)?(?:[\w'’-]+\s+){0,3}?"
    r"(?:standards?|codes?|contracts?|rules?|laws?|acts?|duty|duties|trust|guidelines|conditions|orders?|bail|regulations?)\b")

for _rule in TOPIC_TAG_RULES:
    _rule["regex"] = _keyword_regex(_rule["keywords"])

# AI news is in scope only when it's about security: attacks, misuse, safety, risk.
# Product launches and business adoption stories ("agentic AI at work") are not.
AI_SECURITY_CONTEXT = _keyword_regex([
    # No bare "threat" or "risk": "five threats to the global economy" is not security news.
    "security", "cyber", "cybersecurity", "attack", "attacker",
    "safety", "misuse", "abuse", "jailbreak", "prompt injection", "guardrail",
    "rogue", "escape", "containment", "misalignment", "incident", "privacy",
    "vulnerability", "vulnerabilities", "defender",
])


def get_topic_tags(combined):
    combined = RULE_BREACH.sub(" ", combined)
    tags = [rule["tag"] for rule in TOPIC_TAG_RULES if rule["regex"].search(combined)]
    if tags == ["AI & Tools"] and not AI_SECURITY_CONTEXT.search(combined):
        return []
    return tags


# -------------------------------------------------------
# HELPER: Filter out articles older than N days
# Undated articles are kept (sorted last) rather than silently dropped.
# -------------------------------------------------------

def filter_old_articles(articles, days=30):
    cutoff = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days)
    kept = []
    for article in articles:
        dt = stories.parse_iso(article.get("date", ""))
        if dt is None or dt >= cutoff:
            kept.append(article)
    return kept


def sort_newest_first(items):
    # ISO 8601 UTC strings sort chronologically; "" (undated) sorts last.
    return sorted(items, key=lambda a: a.get("date") or "", reverse=True)


# -------------------------------------------------------
# HELPER: Deduplicate articles by title similarity
# -------------------------------------------------------

def deduplicate(articles):
    seen_titles = []
    unique = []

    for article in articles:
        title = article["title"].lower().strip()
        is_dupe = False

        for seen in seen_titles:
            if title == seen:
                is_dupe = True
                break
            if len(title) > 20 and (title in seen or seen in title):
                is_dupe = True
                break

        if not is_dupe:
            seen_titles.append(title)
            unique.append(article)

    return unique


# -------------------------------------------------------
# FETCH ZONE 1: News articles
# -------------------------------------------------------

# Section index pages (not alerts) that the ACSC Google News fallback can return
ACSC_INDEX_PAGES = {"alerts and advisories", "homepage | cyber.gov.au", "report", "report and recover"}

# The fallback searches all of cyber.gov.au, so it also returns ordinary site pages
# ("Glossary", "Small Business Hub"). Only headlines that read like an alert are kept.
ACSC_ALERT_WORDS = re.compile(
    r"vulnerab|exploit|compromise|advisory|alert|threat|malicious|malware|ransomware"
    r"|risks?\b|protecting|target(ing|ed)|actors?\b|attack|campaign|breach|scam|impersonat|incident", re.I)

# Publisher suffixes Google News appends to cyber.gov.au headlines
ACSC_GNEWS_SUFFIX = re.compile(
    r"(\s+\|\s+(CGA|cyber\.gov\.au))?\s+[-\u2013|]\s+(Cyber\.gov(\.au)?|Australian Cyber Secur\w*( Centre)?)$", re.I)

# Index/listing pages that Google News returns for site: queries
LISTING_PAGE = re.compile(r"\b(browse news|news and alerts|alerts and news)\b|\bpage \d+\b", re.I)


def build_article(feed, entry):
    """Turn one feed entry into an article dict, or None if it should be skipped."""
    title = strip_html(entry.get("title", ""))
    summary = strip_html(entry.get("summary", ""))
    link = https_link(entry.get("link", ""))
    official = feed.get("official", False)

    if not title or title.lower().startswith("sponsored"):
        return None
    if is_blocked(link, title):
        return None
    if feed["url"].startswith("https://news.google.com") and not is_approved_gnews(entry):
        return None
    # Google News appends " - Publisher" and names that publisher in <source>, so remove exactly that.
    publisher = (entry.get("source") or {}).get("title", "")
    if publisher and not official:
        title = title.removesuffix(" - " + publisher).strip()
    if LISTING_PAGE.search(title):
        return None
    if feed.get("trade") and VENDOR_PR.search(title):
        return None

    combined = (title + " " + summary).lower()
    topic_tags = get_topic_tags(combined)
    threat = None
    if official:
        if feed.get("severity_known", True):
            threat, title = official_threat(title)
        else:
            title = ACSC_GNEWS_SUFFIX.sub("", title)
            if title.lower() in ACSC_INDEX_PAGES or not ACSC_ALERT_WORDS.search(title):
                return None
        if "Cyber" not in topic_tags:
            topic_tags.insert(0, "Cyber")
    if not topic_tags and feed.get("trusted"):
        topic_tags = ["Cyber"]
    if not topic_tags:
        return None

    article = {
        "source":    feed["name"],
        "title":     title,
        "link":      link,
        "summary":   truncate(summary, 300),
        "date":      parse_date(entry),
        "tags":      topic_tags,
    }
    if official:
        article["official"] = True
        if threat:
            article["threat"] = threat
    return article


def fetch_news():
    all_articles = []

    official_entries = 0
    for feed in NEWS_FEEDS:
        print(f"  Fetching: {feed['name']}...")
        parsed = fetch_feed(feed["url"], feed.get("timeout", 10), feed.get("retries", 0))
        if feed.get("official"):
            official_entries += len(parsed.entries)
        for entry in parsed.entries:
            article = build_article(feed, entry)
            if article:
                all_articles.append(article)

    if not official_entries:
        print(f"  Direct ACSC feeds unavailable — fetching: {ACSC_FALLBACK_FEED['name']}...")
        for entry in fetch_feed(ACSC_FALLBACK_FEED["url"]).entries:
            article = build_article(ACSC_FALLBACK_FEED, entry)
            if article:
                all_articles.insert(0, article)   # ahead of press coverage of the same alert in dedupe

    all_articles = deduplicate(all_articles)
    all_articles = filter_old_articles(all_articles, days=14)
    return sort_newest_first(all_articles)


# -------------------------------------------------------
# FETCH ZONE 2: Tool updates
# -------------------------------------------------------

def fetch_tool_updates():
    all_updates = []
    seen_titles = set()

    for feed in TOOL_FEEDS:
        print(f"  Fetching: {feed['name']}...")
        parsed = fetch_feed(feed["url"])

        for entry in parsed.entries[:5]:
            title = strip_html(entry.get("title", ""))
            title_key = title.lower()
            if not title or title_key in seen_titles:
                continue
            seen_titles.add(title_key)

            all_updates.append({
                "source":  feed["name"],
                "tool":    feed["tool"],
                "title":   title,
                "link":    https_link(entry.get("link", "")),
                "summary": truncate(strip_html(entry.get("summary", "")), 200),
                "date":    parse_date(entry),
            })

    # Slow blogs reach back months in five entries; an old release note isn't an update
    return sort_newest_first(filter_old_articles(all_updates, days=45))


# -------------------------------------------------------
# FETCH: CISA Known Exploited Vulnerabilities
# KEV has no severity score, so none is invented here. What it does have
# (ransomware use, and CISA's remediation deadline) is passed through as-is.
# -------------------------------------------------------

KEV_SOURCES = [
    "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json",
    "https://raw.githubusercontent.com/cisagov/kev-data/main/known_exploited_vulnerabilities.json",
]


# Things people have at home or in a pocket. Without this, one busy day of business software pushes
# an exploited iPhone flaw off the list (22 December 2026).
HOME_PRODUCT = re.compile(
    r"^(apple|mozilla|samsung|whatsapp|meta whatsapp|tp-link|d-link|netgear|asus|linksys|rarlab|7-zip|signal)\b"
    r"|chrom(e|ium)|android|pixel|microsoft (windows|office|edge|defender)(?!.*server)", re.I)


def vendor_fix(notes):
    """The vendor's own advisory: the first link in CISA's notes that isn't CISA's or NVD's."""
    for url in re.findall(r"https://[^\s;,]+", notes or ""):
        if not host_matches(url, {"cisa.gov", "nist.gov"}):
            return url
    return ""


def kev_item(v):
    cve_id = v.get("cveID", "")
    vendor = (v.get("vendorProject") or "").strip()
    product = (v.get("product") or "").strip()
    if product.lower().startswith(vendor.lower() + " "):   # "Trellix" + "Trellix HX Console"
        vendor = ""
    desc = (v.get("shortDescription") or v.get("vulnerabilityName") or "").strip()
    name = " ".join(x for x in (vendor, product) if x)
    return {
        "id":          cve_id,
        "name":        name,
        "home":        bool(HOME_PRODUCT.search(name)) and "Internet Information Services" not in desc,
        "cwes":        v.get("cwes") or [],
        "fix":         vendor_fix(v.get("notes")),
        "description": truncate(desc, 400),
        "date_added":  v.get("dateAdded", ""),
        "due_date":    v.get("dueDate", ""),
        "ransomware":  v.get("knownRansomwareCampaignUse", "Unknown"),
        "link":        "https://nvd.nist.gov/vuln/detail/" + cve_id,
    }


def fetch_cves(limit=30, home_days=60):
    """The `limit` newest entries in the CISA KEV catalog, plus any from the last `home_days`
    in everyday products (phones, browsers, home routers)."""
    home_since = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=home_days)).strftime("%Y-%m-%d")
    for url in KEV_SOURCES:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            vulns = data.get("vulnerabilities", [])
            vulns.sort(key=lambda x: x.get("dateAdded", ""), reverse=True)
            items = [kev_item(v) for v in vulns if v.get("cveID")]
            cves = [c for i, c in enumerate(items) if i < limit or (c["home"] and c["date_added"] >= home_since)]
            if cves:
                print(f"    Fetched {len(cves)} CVEs from CISA KEV")
                return cves
        except Exception as e:
            print(f"    KEV source failed ({url[:50]}): {e}")

    print("    All CVE sources failed")
    return []


# -------------------------------------------------------
# FEATURED STORY
# -------------------------------------------------------

# What a member of the public in Australia most needs to see first. Plain points, so the order can be
# explained: more outlets, Australian, affects people directly; opinion and AI business news go last.
AU_STORY = re.compile(
    r"\b(australian?s?|aussies?|nsw|victorian?|queensland|tasmanian?|canberra|sydney|melbourne|brisbane|perth|adelaide"
    r"|mygov|medicare|ato|centrelink|asic|oaic|afp|telstra|optus|woolworths|coles|bunnings|kmart|qantas|nib|medibank)\b", re.I)
HITS_PEOPLE = re.compile(r"\b(customers?|passengers?|patients?|guests?|jobseekers?|data breach|stolen|stole|scam\w*|leak(ed|s)?|exploited)\b", re.I)
OPINION = re.compile(
    r"\b(predictions?|forecasts?|crystal ball|recommendations|weekly update|soap box|part (one|two|three)|podcast"
    r"|worst place to|bright spots|what leaders|how (to|we)|why)\b|\bon ai\b|\?$", re.I)


def distinct_outlets(s):
    return len({stories.outlet(s)} | {stories.outlet(c) for c in s.get("coverage", [])})


def story_score(s):
    title = s.get("title", "")
    text = title + " " + (s.get("summary") or "")
    return (3 * (distinct_outlets(s) - 1)
            + (3 if s.get("official") else 0)
            + (3 if AU_STORY.search(title) else 1 if AU_STORY.search(text) else 0)
            + (1 if HITS_PEOPLE.search(title) else 0)
            - (2 if OPINION.search(title) else 0)
            - (2 if "Cyber" not in s.get("tags", []) and "Scams" not in s.get("tags", []) else 0))


def select_top(items, count=5):
    """The home page's stories, best first: the last 3 days, topped up from the last 7 when it's quiet.
    At most two from one outlet, so one busy feed can't fill the page."""
    now = datetime.datetime.now(datetime.timezone.utc)

    def when(s):
        return s.get("latest") or s.get("date") or ""

    top = []
    for days in (3, 7, 36500):
        cutoff = iso_utc(now - datetime.timedelta(days=days))
        for s in sorted((s for s in items if when(s) >= cutoff), key=lambda s: (story_score(s), when(s)), reverse=True):
            if len(top) == count:
                return top
            if s not in top and sum(stories.outlet(t) == stories.outlet(s) for t in top) < 2:
                top.append(s)
    return top


def select_featured(items):
    """Today's story: the first of select_top()."""
    top = select_top(items, 1)
    if not top:
        return None
    best, count = top[0], distinct_outlets(top[0])
    print('    Featured: {}... ({} source{})'.format(best.get('title', '')[:60], count, '' if count == 1 else 's'))
    return {
        'title':        best.get('title', ''),
        'link':         best.get('link', ''),
        'source':       best.get('source', ''),
        'date':         best.get('date', ''),
        'summary':      truncate(best.get('summary', '') or '', 140),
        'source_count': count,
    }


# -------------------------------------------------------
# SAVE to JSON
# -------------------------------------------------------

def previous_count(filename):
    try:
        with open(filename, encoding="utf-8") as f:
            items = json.load(f).get("items")
        return len(items) if isinstance(items, list) else 0
    except (OSError, ValueError, AttributeError):
        return 0


def save_json(data, filename):
    # An outage upstream shouldn't blank a panel: if this run found nothing but the
    # last saved file has items, keep that file (and its older last_updated).
    if isinstance(data, list) and not data and previous_count(filename):
        print(f"  Nothing fetched for {filename} — keeping the previous file")
        return
    count = len(data) if isinstance(data, list) else 0
    output = {
        "last_updated": now_iso(),
        "count":        count,
        "items":        data,
    }
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"  Saved {count} items to {filename}")


# -------------------------------------------------------
# RUN
# -------------------------------------------------------

def print_breakdown(label, values, order=None):
    counts = {}
    for v in values:
        counts[v] = counts.get(v, 0) + 1
    print(f"\n--- {label} ---")
    for key in (order or counts):
        print(f"  {key}: {counts.get(key, 0)} articles")


def main():
    print("\n=== Fetching news feeds (Zone 1) ===")
    articles = fetch_news()

    print("\n=== Grouping coverage of the same story ===")
    groups, method = stories.choose_groups(articles)
    news = stories.build_stories(articles, groups)
    print(f"    {len(articles)} articles -> {len(news)} stories ({method})")
    save_json(news, "data/news.json")

    print("\n=== Fetching tool updates (Zone 2) ===")
    save_json(fetch_tool_updates(), "data/tool_updates.json")

    print("\n=== Fetching CVEs ===")
    save_json(fetch_cves(), "data/cve.json")

    print("\n=== Selecting featured article ===")
    featured = select_featured(news)
    if featured:
        save_json({"featured": featured, "top": [s["link"] for s in select_top(news)]}, "data/briefing.json")

    print_breakdown("Tag breakdown", [t for a in news for t in a["tags"]])
    print_breakdown("Official threat levels", [a.get("threat", "Not stated") for a in news if a.get("official")],
                    ["Critical", "High", "Medium", "Low", "Advisory", "Not stated"])
    print("\nDone!")


if __name__ == "__main__":
    main()
