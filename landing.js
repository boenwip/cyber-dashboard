/* landing.js — pseudosec. The home page: today's top 5 stories, the ACSC alert when there is
   one, a tip, three exploited flaws, today's puzzle, and Swoop the lookout. Requires shared.js, tips.js, kev.js, swoop.js. */

// The old home page's #topic links now live on their own pages
if (location.hash === '#scams') location.replace('play.html');
else if (location.hash === '#cve') location.replace('exploited.html');
else if (location.hash === '#news') location.replace('stories.html');
else if (/^#(alerts|tools)$/.test(location.hash)) location.replace('stories.html' + location.hash);
else if (location.hash === '#year') location.replace('year.html');
else if (location.hash === '#learn') location.replace('learn.html');

var DAY = 86400000;
var sw;   // Swoop, from swoop.js

// His mood comes from real data: a critical/high ACSC alert in the last two weeks, any alert, or none
function arrive(mood) {
  var swoop = sw.el;
  swoop.dataset.mood = mood;
  sw.rest = mood === 'calm' ? 'idle' : 'alert';
  swoop.setAttribute('aria-label', mood === 'calm' ? 'Swoop, the lookout: a quiet day' :
    mood === 'alert' ? 'Swoop, the lookout: there is an ACSC alert' : 'Swoop, the lookout: there is a serious ACSC alert');
  if (SWOOP_REDUCED) { sw.pose(sw.rest); return; }
  if (mood === 'calm') sw.play([['idle', 700], ['blink', 140], ['idle', 260], ['blink', 140]]);
  else if (mood === 'alert') { setTimeout(function () { swoop.classList.add('ruffle'); sw.play([['alert', 10]]); }, 500); }
  else {
    // One swoop across the top of the page, then he lands on his perch, alert
    swoop.classList.add('incoming');
    var flaps = [];
    for (var i = 0; i < 10; i++) flaps.push([i % 2 ? 'idle' : 'fly', 120]);
    void swoop.offsetWidth;   // apply the start position before the transition
    setTimeout(function () { swoop.classList.add('landing'); swoop.classList.remove('incoming'); }, 20);
    sw.play(flaps.concat([['alert', 10]]), function () { swoop.classList.remove('landing'); swoop.classList.add('ruffle'); });
  }
}

function initSwoop(mood) {
  sw = Swoop(document.getElementById('swoop'));
  arrive(mood);
  // He responds to you, and only to you
  function react() { sw.react('hop'); }
  sw.el.addEventListener('mouseenter', react);
  sw.el.addEventListener('click', react);
}

// ── STORIES ────────────────────────────────────────────────
function topic(s) {
  var t = s.tags || [];
  if (s.official) return { key: 'acsc', label: 'ACSC' };
  if (t.indexOf('Scams') > -1) return { key: 'scams', label: 'Scams' };
  if (t.indexOf('AI & Tools') > -1) return { key: 'ai', label: 'AI and tools' };
  return { key: 'cyber', label: 'Cyber' };
}
function outlets(s) { return 1 + (s.coverage ? s.coverage.length : 0); }
function when(s) { return parseDate(s.latest || s.date); }
function within(d, days) { return d && Date.now() - d < days * DAY; }

function metaLine(s) {
  var n = outlets(s);
  return esc(sourceName(s.source)) + ', ' + esc(formatDate(s.latest || s.date)) + (n > 1 ? ', covered by ' + n + ' outlets' : '');
}
function storyLink(s) { return '<a href="' + safeUrl(s.link) + '" target="_blank" rel="noopener noreferrer">' + esc(headline(s.title, s.source)) + '</a>'; }
function topicTag(s) { return '<span class="topic t-' + topic(s).key + '">' + esc(topic(s).label) + '</span>'; }
// How other outlets told it: a second opinion on the lead story
function alsoCovered(s) {
  var c = (s.coverage || []).filter(function (x) { return safeUrl(x.link); }).slice(0, 3);
  return c.length ? '<div class="covered"><b>Also covered by</b><ul>' + c.map(function (x) {
    return '<li>' + esc(sourceName(x.source)) + ': ' + storyLink(x) + '</li>';
  }).join('') + '</ul></div>' : '';
}
// A breach story gets a way to act on it
function isBreach(s) { return /\b(breach|leak(ed|s)?|stolen|data theft)\b/i.test(s.title || ''); }

// The pipeline picks and orders the top 5 (select_top in fetch_cyber_news.py); without it, the newest
function renderTop(items, links) {
  var picked = (links || []).map(function (l) { return items.filter(function (s) { return s.link === l; })[0]; }).filter(Boolean);
  var top = (picked.length ? picked : items).slice(0, 5), lead = top[0], el = document.getElementById('lead');
  if (!lead) { el.textContent = 'No stories this week.'; return; }
  el.innerHTML = topicTag(lead) + '<h2>' + storyLink(lead) + '</h2>' +
    (hasSummary(lead) ? '<p>' + esc(lead.summary) + '</p>' : '') + '<small>' + metaLine(lead) + '</small>' + alsoCovered(lead) +
    (isBreach(lead) ? '<a class="btn btn--quiet" href="leaked.html">Were you in a breach? What to do</a>' : '');
  document.getElementById('also').innerHTML = top.slice(1).map(function (s) {
    return '<li><h3>' + storyLink(s) + '</h3><small>' + topicTag(s) + ' ' + metaLine(s) + '</small></li>';
  }).join('');
}

function findAlert(items) {
  var recent = items.filter(function (s) { return s.official && within(when(s), 14) && safeUrl(s.link); });
  return recent.filter(function (s) { return s.threat === 'Critical' || s.threat === 'High'; })[0] || recent[0] || null;
}
function showAlert(a) {
  var el = document.getElementById('alert');
  if (!a) { el.hidden = true; return; }
  el.hidden = false;
  el.href = a.link;
  el.innerHTML = '<b>' + esc(a.threat ? 'ACSC ' + a.threat.toLowerCase() + ' alert' : 'ACSC alert') + '</b><span>' + esc(headline(a.title, a.source)) + '</span>' +
    (a.date ? '<time>' + esc(formatDate(a.date)) + '</time>' : '');
}

// Three flaws: anything recent in a phone, browser or home computer first, then the newest
function renderKev(cves) {
  var rows = kevRows(cves), near = rows.filter(function (r) { return r.home && within(parseDate(r.added + 'T00:00:00Z'), 21); });
  var show = near.concat(rows.filter(function (r) { return near.indexOf(r) < 0; })).slice(0, 3);
  document.getElementById('kev-mini').innerHTML = show.length ? show.map(function (r) {
    return '<li><b>' + esc(r.name) + '</b><span>' + (r.home ? 'Phones and computers' : 'Business software') + ', added ' + esc(kevDay(r.added)) + '</span></li>';
  }).join('') : '<li>The list is unavailable right now.</li>';
}

function renderYear(report) {
  if (!report) return;
  var month = +new Intl.DateTimeFormat('en-AU', { timeZone: SYDNEY, month: 'numeric' }).format(new Date());
  var year = +new Intl.DateTimeFormat('en-AU', { timeZone: SYDNEY, year: 'numeric' }).format(new Date());
  var start = new Date((month >= 7 ? year : year - 1) + '-07-01T00:00:00+10:00');
  var n = Math.floor((Date.now() - start) / 1000 * report.reports_per_year / (365.25 * 86400));
  document.getElementById('on-year').textContent = 'About ' + n.toLocaleString('en-AU') + ' cybercrime reports so far this financial year';
}

function getJson(p) { return fetch(p, { cache: 'no-cache' }).then(function (r) { if (!r.ok) throw new Error(p); return r.json(); }); }

// His mood: no alert is calm, a critical or high alert is critical, anything else is alert
function moodFor(a) { return !a ? 'calm' : (a.threat === 'Critical' || a.threat === 'High') ? 'critical' : 'alert'; }

document.addEventListener('DOMContentLoaded', function () {
  document.getElementById('date').textContent = new Date().toLocaleDateString('en-AU', { timeZone: SYDNEY, weekday: 'long', day: 'numeric', month: 'long' });
  var news = getJson('data/news.json'), brief = getJson('data/briefing.json').catch(function () { return {}; });
  Promise.all([news, brief]).then(function (r) {
    var items = Array.isArray(r[0].items) ? r[0].items : [], a = findAlert(items), ts = formatDate(r[0].last_updated, true);
    document.getElementById('last-updated').textContent = document.getElementById('footer-updated').textContent = ts ? 'Updated ' + ts : '';
    renderTop(items, r[1].items && r[1].items.top);
    showAlert(a);
    initSwoop(moodFor(a));
  }).catch(function () { var l = document.getElementById('lead'); if (l) l.textContent = 'News is unavailable right now.'; });
  var tip = pickForToday(TIPS);
  document.getElementById('tip-title').textContent = tip[0];
  document.getElementById('tip-text').textContent = tip[1];
  getJson('data/cve.json').then(function (d) { renderKev(d.items || []); }, function () { renderKev([]); });
  getJson('data/annual_report.json').then(renderYear, function () {});
  getJson('data/puzzles.json').then(function (d) {
    var p = d.items[(puzzleNumber() - 1) % d.items.length], text = p.body.map(function (seg) { return seg.t; }).join('');
    document.getElementById('sms').innerHTML = '<b>' + esc(p.from) + '</b>' + esc(text.length > 170 ? text.slice(0, 170).replace(/\s+\S*$/, '') + '…' : text);
  }).catch(function () { document.getElementById('sms').textContent = 'A new message every day. Real, or a scam?'; });
});
