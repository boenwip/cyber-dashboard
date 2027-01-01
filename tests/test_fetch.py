"""Regression tests for scripts/fetch_cyber_news.py. Run: python -m pytest tests"""
import os
import sys

import feedparser

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import fetch_cyber_news as f  # noqa: E402

ACSC = {"name": "ACSC Alerts", "url": "https://www.cyber.gov.au/rss/alerts", "official": True}
DIRECT = {"name": "Dark Reading", "url": "https://www.darkreading.com/rss.xml"}


def entry(title, summary="", link="https://example.com/a", published="Thu, 24 Sep 2026 10:01:59 +1000", source=None):
    e = {"title": title, "summary": summary, "link": link, "published": published}
    if source:   # Google News names each item's publisher: <source url="https://www.theguardian.com">
        e["source"] = feedparser.FeedParserDict({"href": source, "title": title.rsplit(" - ", 1)[-1]})
    return feedparser.FeedParserDict(e)


GNEWS = {"name": "Google News — Guardian AU Cyber", "url": "https://news.google.com/rss/search?q=site:theguardian.com"}


# ── Blocklist ──────────────────────────────────────────────

def test_blocklist_matches_hostname_not_substring():
    # "news.com.au" is blocked; "itnews.com.au" must not be.
    assert not f.is_blocked("https://www.itnews.com.au/news/ryuk-ransomware-raider-sentenced")
    assert f.is_blocked("https://www.news.com.au/technology/story")
    assert f.is_blocked("https://news.com.au/x")
    assert not f.is_blocked("https://example.com/?ref=news.com.au")


# ── Official ACSC items ────────────────────────────────────

def test_acsc_alert_kept_without_keywords_and_severity_from_prefix():
    a = f.build_article(ACSC, entry("HIGH ALERT: Risks of AI misalignment to Australian organisations"))
    assert a is not None
    assert a["threat"] == "High"
    assert a["title"] == "Risks of AI misalignment to Australian organisations"
    assert a["official"] is True
    assert "Cyber" in a["tags"]


def test_acsc_critical_prefix():
    a = f.build_article(ACSC, entry("CRITICAL ALERT: Critical vulnerabilities in Citrix NetScaler"))
    assert a["threat"] == "Critical"


def test_acsc_advisory_without_prefix():
    a = f.build_article(ACSC, entry("Digital camouflage: crypters make malware undetectable"))
    assert a["threat"] == "Advisory"


def test_non_official_articles_get_no_threat_level():
    a = f.build_article(DIRECT, entry("SpiderSilk Hunts External Threats", "Scans for zero-day vulnerabilities and critical risk"))
    assert a is not None
    assert "threat" not in a


# ── Keyword matching ───────────────────────────────────────

def test_keywords_match_whole_words_only():
    assert "Compliance" not in f.get_topic_tags("record tourism numbers and criticism of journalism")
    assert "Scams" not in f.get_topic_tags("senator discusses scampi exports")
    assert "Compliance" not in f.get_topic_tags("the regulator of tourism")
    assert "Compliance" in f.get_topic_tags("aligning with the ism and essential eight")
    assert "Scams" in f.get_topic_tags("text scams are rising")


def test_breach_and_hack_wording_tags_au_cyber():
    # The OpenAI/Medicare stories were tagged AI only (Content Integrity report, Oct 2026)
    for text in ["openai hacked australian medicare govt site",
                 "openai agent breached australian medicare statistics portal",
                 "agent 'infiltrated' government website",
                 "dutch police arrest reformed hacker",
                 "suspect used ai tools in south korean bank hacks"]:
        assert "Cyber" in f.get_topic_tags(text), text


def test_ai_tag_needs_a_security_angle():
    assert f.get_topic_tags("how david jones and canva are putting agentic ai to work") == []
    assert f.get_topic_tags("openai takes on meta with dots agent") == []
    assert "AI & Tools" in f.get_topic_tags("is it fair to blame rogue ai for security failures?")
    assert "AI & Tools" in f.get_topic_tags("researchers get ai drunk to test chatbot cyber risks")
    # With another topic, the AI tag stays
    assert f.get_topic_tags("government weighs mandatory ai incident reporting") == ["AI & Tools", "Compliance"]


def test_compliance_needs_more_than_the_word_regulation():
    # TA419 espionage story was tagged Compliance for "AI regulation" (Content Integrity report)
    assert "Compliance" not in f.get_topic_tags("phishing targets experts in ai regulation, export controls")
    assert "Compliance" in f.get_topic_tags("oaic finds breach of the privacy act")


def test_off_topic_article_dropped():
    assert f.build_article(DIRECT, entry("Kodak Alaris launches N2000 series scanners for offices")) is None


def test_listing_pages_dropped():
    gnews = {"name": "Google News — ScamWatch", "url": "https://news.google.com/rss/search?q=site:scamwatch.gov.au"}
    assert f.build_article(gnews, entry("Browse news and alerts - page 2 - Scamwatch", "scam")) is None


# ── Sanitising ─────────────────────────────────────────────

def test_strip_html_outputs_plain_text_decoded_once():
    assert f.strip_html("<p>Tom &amp; Jerry</p>") == "Tom & Jerry"
    # Double-encoded input stays literal text rather than becoming markup.
    assert f.strip_html("&amp;lt;img&amp;gt;") == "&lt;img&gt;"
    assert f.strip_html("It&apos;s &#8217;fine&#8217;") == "It's ’fine’"
    # Escaped placeholders in release notes stay readable but not tag-shaped.
    assert f.strip_html("<p>Added --marketplace &lt;source&gt; to install</p>") == "Added --marketplace ‹source› to install"
    assert f.strip_html("a &lt; b and x &lt;img") == "a < b and x ‹img"


def test_http_links_upgraded():
    assert f.https_link("http://chromereleases.googleblog.com/x") == "https://chromereleases.googleblog.com/x"
    assert f.https_link("https://a.example/") == "https://a.example/"


def test_truncate_breaks_on_word():
    assert f.truncate("one two three four", 9) == "one two…"
    assert f.truncate("short", 10) == "short"


# ── Dates ──────────────────────────────────────────────────

def test_dates_are_iso_utc():
    a = f.build_article(ACSC, entry("HIGH ALERT: x", published="Thu, 24 Sep 2026 10:01:59 +1000"))
    assert a["date"] == "2026-09-24T00:01:59Z"


def test_undated_entries_have_empty_date_and_sort_last():
    e = feedparser.FeedParserDict({"title": "t"})
    assert f.parse_date(e) == ""
    items = [{"date": ""}, {"date": "2026-09-24T00:00:00Z"}, {"date": "2026-09-25T00:00:00Z"}]
    assert [i["date"] for i in f.sort_newest_first(items)] == ["2026-09-25T00:00:00Z", "2026-09-24T00:00:00Z", ""]


# ── CVEs ───────────────────────────────────────────────────

def test_kev_item_has_no_invented_severity():
    item = f.kev_item({
        "cveID": "CVE-2026-1", "vendorProject": "WSO2", "product": "API Manager",
        "shortDescription": "Path traversal.", "dateAdded": "2026-09-24",
        "dueDate": "2026-10-15", "knownRansomwareCampaignUse": "Known",
    })
    assert "severity" not in item and "score" not in item
    assert item["due_date"] == "2026-10-15"
    assert item["ransomware"] == "Known"
    assert item["name"] == "WSO2 API Manager"


# ── Saving ─────────────────────────────────────────────────

def test_empty_fetch_keeps_previous_file(tmp_path):
    path = str(tmp_path / "news.json")
    f.save_json([{"title": "old"}], path)
    f.save_json([], path)
    import json
    assert json.load(open(path, encoding="utf-8"))["items"] == [{"title": "old"}]


def test_empty_fetch_with_no_previous_file_still_saves(tmp_path):
    path = str(tmp_path / "cve.json")
    f.save_json([], path)
    import json
    assert json.load(open(path, encoding="utf-8"))["count"] == 0


# ── ACSC fallback (Google News drops severity prefixes) ────

def test_fallback_acsc_item_is_official_without_invented_severity():
    a = f.build_article(f.ACSC_FALLBACK_FEED, entry("Risks of AI misalignment to Australian organisations - Cyber.gov.au"))
    assert a["official"] is True
    assert "threat" not in a
    assert a["title"] == "Risks of AI misalignment to Australian organisations"
    assert "Cyber" in a["tags"]


def test_fallback_skips_section_index_pages():
    assert f.build_article(f.ACSC_FALLBACK_FEED, entry("Alerts and advisories - Cyber.gov.au")) is None


def test_fallback_used_only_when_direct_feeds_empty(monkeypatch):
    calls = []
    def fake_fetch(url, timeout=10, retries=0):
        calls.append(url)
        return feedparser.FeedParserDict({"entries": []})
    monkeypatch.setattr(f, "fetch_feed", fake_fetch)
    f.fetch_news()
    assert calls[-1] == f.ACSC_FALLBACK_FEED["url"]


def test_threat_actor_headlines_are_not_blocked():
    a = f.build_article(ACSC, entry('North Korean "WaterPlum" cyber actor group targeting IT professionals'))
    assert a is not None
    b = f.build_article(DIRECT, entry("Threat actor abuses iCloud calendars to spread malware"))
    assert b is not None


# ── Whole pipeline (offline) ───────────────────────────────

def test_main_runs_end_to_end_with_fallback_acsc_items(tmp_path, monkeypatch):
    """Guards the summary/printing code at the end of main(), which crashed once on
    ACSC fallback items that have no threat level."""
    import json
    (tmp_path / "data").mkdir()
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    now = f.now_iso()

    def fake_fetch(url, timeout=10, retries=0):
        if "cyber.gov.au/rss" in url:
            return feedparser.FeedParserDict({"entries": []})          # direct ACSC unreachable
        if url == f.ACSC_FALLBACK_FEED["url"]:
            return feedparser.FeedParserDict({"entries": [entry("Risks of AI misalignment - Cyber.gov.au", published=now)]})
        return feedparser.FeedParserDict({"entries": [entry("Ransomware hits a hospital", "ransomware attack", published=now)]})

    monkeypatch.setattr(f, "fetch_feed", fake_fetch)
    monkeypatch.setattr(f, "fetch_cves", lambda: [])
    f.main()
    news = json.load(open("data/news.json", encoding="utf-8"))["items"]
    assert any(n.get("official") and "threat" not in n for n in news)


def test_fallback_strips_google_news_publisher_suffixes():
    for raw in ["Critical vulnerabilities in Fortinet products - Australian Cyber Security",
                "Critical vulnerabilities in PHP | CGA - Australian Cyber Security Centre"]:
        a = f.build_article(f.ACSC_FALLBACK_FEED, entry(raw, source="https://www.cyber.gov.au"))
        assert a["title"] in ("Critical vulnerabilities in Fortinet products", "Critical vulnerabilities in PHP")


def test_fallback_keeps_alert_now_labelled_cyber_gov():
    # Since 2026-11 Google News names the publisher "cyber.gov"; every fallback alert was being dropped.
    a = f.build_article(f.ACSC_FALLBACK_FEED, entry(
        "Vulnerabilities are moving quickly, so patch, protect, prevent - cyber.gov", source="https://www.cyber.gov.au"))
    assert a is not None and a["official"] is True
    assert a["title"] == "Vulnerabilities are moving quickly, so patch, protect, prevent"


# ── Google News publisher allowlist ────────────────────────

def test_gnews_approved_by_publisher_host():
    for title, host in [("Coles investigates cyber-attack and apologises to customers - The Guardian", "https://www.theguardian.com"),
                        ("Hackers hit Australian retailer's data - The Register", "https://www.theregister.com")]:
        assert f.build_article(GNEWS, entry(title, source=host)) is not None, title


def test_gnews_rejects_unapproved_publisher_whatever_the_headline_says():
    # The old check approved any headline whose last 3 words contained "abc", "wired", "risky"...
    assert f.build_article(GNEWS, entry("Scam warning from abc - Facebook", "scam", source="https://www.facebook.com")) is None
    assert f.build_article(GNEWS, entry("Data breach leaves every home wired - Local Blog", "breach")) is None


def test_gnews_without_source_needs_exact_publisher_name():
    assert f.build_article(GNEWS, entry("FBI breached by hackers - The Guardian")) is not None
    assert f.build_article(GNEWS, entry("FBI breached by hackers - Guardian Fan Blog")) is None


def test_gnews_blocked_publisher_host_dropped():
    # ABC iview TV episode pages, not articles (garbled "The Business ... - ABC iview" items)
    assert f.build_article(GNEWS, entry("The Business: Thursday 19/11/2026 The Business - ABC iview", "cyber hacks",
                                        source="https://iview.abc.net.au")) is None


# ── Trusted security feeds ─────────────────────────────────

def test_trusted_security_feed_kept_without_keywords():
    troy = next(feed for feed in f.NEWS_FEEDS if feed["name"] == "Troy Hunt Blog")
    a = f.build_article(troy, entry("Weekly Update 531: Optimizely. Script Dependencies & Third Parties"))
    assert a is not None and a["tags"] == ["Cyber"]


# ── Query freshness ────────────────────────────────────────

def test_google_news_queries_use_recency_not_a_hard_coded_year():
    gnews = [feed["url"] for feed in f.NEWS_FEEDS + f.TOOL_FEEDS if "news.google.com" in feed["url"]]
    assert not [u for u in gnews if "2026" in u]
    scamwatch = next(feed["url"] for feed in f.NEWS_FEEDS if "scamwatch" in feed["url"])
    assert "when:" in scamwatch   # without it the search returns evergreen pages from 2015-2024


def test_fallback_skips_ordinary_site_pages():
    for raw in ["ASD Essentials | CGA - Australian Cyber Security", "Submit a Report - Australian Cyber Security",
                "Glossary - Australian Cyber Security", "Small Business Hub - Australian Cyber Security"]:
        assert f.build_article(f.ACSC_FALLBACK_FEED, entry(raw)) is None


# ── December 2026 integrity findings ───────────────────────

TRADE = {"name": "Security Brief Australia", "url": "https://securitybrief.com.au/feed", "trade": True}
PRESS = {"name": "iTnews", "url": "https://www.itnews.com.au/RSS/rss.ashx"}


def test_breaching_a_rule_is_not_a_cyber_story():
    assert "Cyber" not in f.get_topic_tags("abc victorian election night coverage didn't breach standards")
    assert "Cyber" not in f.get_topic_tags("high court finds demolition plan breached duty to residents")
    assert "Cyber" in f.get_topic_tags('nib breach hits "internal document storage system"')
    assert "Cyber" in f.get_topic_tags("optus breached the privacy act after hackers took customer records")


def test_ai_story_needs_security_not_just_threat_or_risk():
    assert f.get_topic_tags("from ai crash to el niño: five threats to the global economy in 2027") == []


def test_vendor_announcements_dropped_from_trade_press_only():
    assert f.build_article(TRADE, entry("Jurin AI launches offline cybersecurity service for firms")) is None
    assert f.build_article(TRADE, entry("Meta removes 21,700 scam accounts in Myanmar crackdown")) is not None
    assert f.build_article(PRESS, entry("AFP launches ransomware taskforce")) is not None


def test_newsroom_housekeeping_dropped():
    assert f.build_article(PRESS, entry("Australian reader callout: tell us your experience with cyber-attacks")) is None
    assert f.build_article(PRESS, entry("SUPPORT CYBER JOURNALISM")) is None


def test_google_news_publisher_suffix_removed_exactly():
    e = entry("Bank hacked - what we know - ABC News & Headlines – Australian Broadcasting Corporation", source="https://www.abc.net.au")
    e["source"]["title"] = "ABC News & Headlines – Australian Broadcasting Corporation"
    assert f.build_article(GNEWS, e)["title"] == "Bank hacked - what we know"


def test_kev_name_does_not_repeat_the_vendor():
    assert f.kev_item({"cveID": "CVE-2026-1", "vendorProject": "Trellix", "product": "Trellix HX Console"})["name"] == "Trellix HX Console"


def test_old_tool_updates_dropped(monkeypatch):
    old, new = entry("Old release"), entry("New release")
    now = f.datetime.datetime.now(f.datetime.timezone.utc)
    old["published_parsed"] = (now - f.datetime.timedelta(days=90)).timetuple()
    new["published_parsed"] = (now - f.datetime.timedelta(days=2)).timetuple()
    monkeypatch.setattr(f, "TOOL_FEEDS", [{"name": "Blog", "tool": "Tool", "url": "x"}])
    monkeypatch.setattr(f, "fetch_feed", lambda *a, **k: f.feedparser.FeedParserDict({"entries": [old, new]}))
    assert [u["title"] for u in f.fetch_tool_updates()] == ["New release"]


def story(title, hours=1, source="BleepingComputer", tags=("Cyber",), **kw):
    now = f.datetime.datetime.now(f.datetime.timezone.utc)
    return dict(title=title, source=source, link="https://example.com/" + title, tags=list(tags),
                date=f.iso_utc(now - f.datetime.timedelta(hours=hours)), **kw)


def test_top_stories_put_australian_breaches_ahead_of_newer_ai_business_news():
    items = [story("Agentic AI adoption grows", 1, "Dark Reading", ["AI & Tools"]),
             story("Vim flaw allows command execution", 2),
             story("Woolworths customers warned after cyber-attack", 40, "iTnews")]
    assert f.select_top(items)[0]["title"].startswith("Woolworths")
    assert f.select_featured(items)["title"].startswith("Woolworths")


def test_top_stories_limit_one_outlet_and_prefer_recent():
    items = [story("Flaw %d" % i, i) for i in range(1, 5)] + [story("Old Australian customers breach", 24 * 5, "iTnews")]
    top = f.select_top(items, 3)
    assert [s["title"] for s in top] == ["Flaw 1", "Flaw 2", "Old Australian customers breach"]
    assert f.select_top([]) == [] and f.select_featured([]) is None


# ── Exploited flaws: everyday products and vendor fixes ────

def test_vendor_fix_skips_cisa_and_nvd_links():
    notes = "https://www.cisa.gov/news ; https://support.apple.com/en-us/150281 ; https://nvd.nist.gov/vuln/detail/CVE-2026-1"
    assert f.vendor_fix(notes) == "https://support.apple.com/en-us/150281"
    assert f.vendor_fix("https://nvd.nist.gov/x") == "" and f.vendor_fix(None) == ""


def test_everyday_products_are_marked():
    def home(vendor, product):
        return f.kev_item({"cveID": "CVE-2026-1", "vendorProject": vendor, "product": product})["home"]
    assert home("Apple", "iOS and iPadOS") and home("Google", "Chromium V8") and home("TP-Link", "Archer AX21")
    assert not home("Broadcom", "VMware vCenter") and not home("Microsoft", "Windows Server Update Service")


def test_exploited_phone_flaw_survives_a_busy_week(monkeypatch):
    import io
    import json
    today = f.datetime.datetime.now(f.datetime.timezone.utc)

    def day(n):
        return (today - f.datetime.timedelta(days=n)).strftime("%Y-%m-%d")
    vulns = [{"cveID": "CVE-2026-%d" % i, "vendorProject": "Acme", "product": "Server", "dateAdded": day(1)} for i in range(40)]
    vulns += [{"cveID": "CVE-2026-900", "vendorProject": "Apple", "product": "iOS", "dateAdded": day(9)},
              {"cveID": "CVE-2026-901", "vendorProject": "Apple", "product": "iOS", "dateAdded": day(200)}]
    monkeypatch.setattr(f.urllib.request, "urlopen", lambda *a, **k: io.BytesIO(json.dumps({"vulnerabilities": vulns}).encode()))
    ids = [c["id"] for c in f.fetch_cves()]
    assert len(ids) == 31 and "CVE-2026-900" in ids and "CVE-2026-901" not in ids
