/* landing.js — pseudosec. The home page: today's top 5 stories, the ACSC alert when there is
   one, what to update, a tip, today's puzzle, and Swoop the lookout on his powerline. Requires shared.js, tips.js, kev.js, swoop.js. */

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

// ── THE STREET ─────────────────────────────────────────────
// 260 x 62 blocks, each the size of one pixel of Swoop, who perches at 204 (see .swoop in landing.css)
function drawStreet() {
  var W = 260, H = 62, o = '';
  function r(x, y, w, h, c) { o += '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" class="' + c + '"/>'; }
  function house(x, w, h, lit) {
    var top = H - h, n = Math.min(8, Math.floor(w / 5));
    for (var i = 0; i < n; i++) r(x + (n - i) * 2 - 3, top - n + i, w - (n - i) * 4 + 6, 1, 'roof');
    r(x, top, w, h, 'wall');
    for (var k = 0; k < Math.floor((w - 6) / 10); k++) r(x + 5 + k * 10, top + 5, 5, 5, k === lit ? 'glow' : 'roof');
  }
  // A gum: thin forked trunk, loose clumps of leaves
  function gum(x, h) {
    r(x, H - h, 2, h, 'tree');
    [[-1, 3], [-2, 2], [-3, 1], [2, 4], [3, 3], [4, 2]].forEach(function (b) { r(x + b[0], H - h + b[1], 1, 2, 'tree'); });
    [[-8, -3], [3, -2], [-3, -9]].forEach(function (c) {
      [[2, 5], [1, 8], [0, 10], [0, 10], [1, 7], [3, 3]].forEach(function (l, i) { r(x + c[0] + l[0], H - h + c[1] + i, l[1], 1, 'tree'); });
    });
  }
  gum(14, 27); house(26, 42, 15, 1); house(74, 34, 19, 0); gum(115, 21); house(124, 50, 14, 3); house(182, 32, 18, 1); gum(222, 20); house(230, 40, 15, 2);
  var poles = [-50, 62, 174, 286];
  poles.forEach(function (x) { r(x, 18, 2, H - 18, 'wire'); r(x - 6, 20, 14, 1, 'wire'); });
  // Two sagging wires, one pixel step at a time
  for (var x = 0; x < W; x++) {
    var t = ((x + 50) % 112) / 112, sag = Math.round(28 * t * (1 - t));
    r(x, 20 + sag, 1.02, .5, 'wire'); r(x, 24 + sag, 1.02, .5, 'wire');
  }
  document.getElementById('street').insertAdjacentHTML('afterbegin', '<svg class="scene" viewBox="0 0 ' + W + ' ' + H + '" shape-rendering="crispEdges" aria-hidden="true">' + o + '</svg>');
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
function when(s) { return parseDate(s.latest || s.date); }
function within(d, days) { return d && Date.now() - d < days * DAY; }

function metaLine(s) { return esc(sourceName(s.source)) + ', ' + esc(formatDate(s.latest || s.date)); }
function storyLink(s) { return '<a href="' + safeUrl(s.link) + '" target="_blank" rel="noopener noreferrer">' + esc(headline(s.title, s.source)) + '</a>'; }
// Other outlets on the same story: a second opinion on the lead
function alsoAt(s) {
  var c = (s.coverage || []).filter(function (x) { return safeUrl(x.link); }).slice(0, 3);
  return c.length ? ' Also at ' + c.map(function (x) {
    return '<a href="' + safeUrl(x.link) + '" target="_blank" rel="noopener noreferrer">' + esc(sourceName(x.source)) + '</a>';
  }).join(', ') + '.' : '';
}

// The pipeline picks and orders the top 5 (select_top in fetch_cyber_news.py); without it, the newest
function renderTop(items, links) {
  var picked = (links || []).map(function (l) { return items.filter(function (s) { return s.link === l; })[0]; }).filter(Boolean);
  var top = (picked.length ? picked : items).slice(0, 5), lead = top[0], el = document.getElementById('lead');
  if (!lead) { el.textContent = 'No stories this week.'; return; }
  el.innerHTML = '<h2>' + storyLink(lead) + '</h2><p>' + metaLine(lead) + '.' + alsoAt(lead) + '</p>';
  document.getElementById('also').innerHTML = top.slice(1).map(function (s) {
    return '<article><h2>' + storyLink(s) + '</h2><small>' + metaLine(s) + '</small></article>';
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
  el.innerHTML = '<b>' + esc((/^(Critical|High)$/.test(a.threat) ? 'ACSC ' + a.threat.toLowerCase() + ' alert' : 'ACSC alert') + (a.date ? ', ' + formatDate(a.date) : '')) + '</b> <span>' + esc(headline(a.title, a.source)) + '</span>';
}

// What to update: things people own, with where the button is; business software in one line for the IT person
function renderUpdates(cves) {
  var u = kevUpdates(cves), el = document.getElementById('updates');
  if (!u.home.length && !u.work.length) { el.innerHTML = '<p>The list is unavailable right now.</p>'; return; }
  el.innerHTML = (u.home.length ? '<p>Criminals are already breaking in through security holes in these. The latest update closes them, and this is where to find it.</p><dl>' +
      u.home.slice(0, 5).map(function (x) { return '<div><dt>' + esc(x.name) + '</dt><dd>' + esc(x.how) + '</dd></div>'; }).join('') + '</dl>'
    : '<p>No phones, browsers or computers on the list right now.</p>') +
    (u.work.length ? '<p><b>At work:</b> ' + esc(u.work.slice(0, 4).join(', ')) + (u.work.length > 4 ? ' and others need' : u.work.length > 1 ? ' need' : ' needs') + ' updating too. Tell whoever looks after your IT.</p>' : '');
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
  drawStreet();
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
  getJson('data/cve.json').then(function (d) { renderUpdates(d.items || []); }, function () { renderUpdates([]); });
  getJson('data/annual_report.json').then(renderYear, function () {});
  getJson('data/puzzles.json').then(function (d) {
    var p = d.items[(puzzleNumber() - 1) % d.items.length], text = p.body.map(function (seg) { return seg.t; }).join('');
    document.getElementById('sms').innerHTML = '<b>' + esc(p.from) + '</b>' + esc(text.length > 170 ? text.slice(0, 170).replace(/\s+\S*$/, '') + '…' : text);
  }).catch(function () { document.getElementById('sms').textContent = 'A new message every day. Real, or a scam?'; });
});
