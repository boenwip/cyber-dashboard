/**
 * shared.js — pseudosec.
 * Theme toggle, nav, escaping, date utilities, word of the day.
 * Load before page-specific scripts. The initial theme is applied by a
 * tiny inline script in each page's <head> so there is no flash.
 */

// ── THEME ──────────────────────────────────────────────────
function currentTheme() {
  return document.documentElement.getAttribute('data-theme') === 'light' ? 'light' : 'dark';
}

// The button's icon is swapped by CSS; keep its label in step for screen readers.
function syncThemeButton() {
  var btn = document.getElementById('theme-btn');
  if (btn) btn.setAttribute('aria-label', currentTheme() === 'dark' ? 'Switch to light theme' : 'Switch to dark theme');
}

function toggleTheme() {
  var next = currentTheme() === 'dark' ? 'light' : 'dark';
  document.documentElement.setAttribute('data-theme', next);
  try { localStorage.setItem('csi-theme', next); } catch (e) {}
  syncThemeButton();
}

// ── ESCAPING ────────────────────────────────────────────────
// Every value from data/*.json goes through esc() (text) or safeUrl() (links)
// before it is placed in an HTML string. Feed content is untrusted.
function esc(value) {
  return String(value == null ? '' : value)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

// Returns an escaped absolute https URL, or '' if the value isn't one.
function safeUrl(value) {
  try {
    var u = new URL(String(value || ''));
    return u.protocol === 'https:' ? esc(u.href) : '';
  } catch (e) {
    return '';
  }
}

// ── DATES ───────────────────────────────────────────────────
// Data files store ISO 8601 UTC. Display is always Sydney time, so
// daylight saving (AEDT) is handled by the browser.
var SYDNEY = 'Australia/Sydney';

function parseDate(value) {
  if (!value) return null;
  var d = new Date(value);
  return isNaN(d) ? null : d;
}

function formatDate(value, withTime) {
  var d = parseDate(value);
  if (!d) return '';
  var opts = { timeZone: SYDNEY, day: 'numeric', month: 'short' };
  if (withTime) { opts.hour = 'numeric'; opts.minute = '2-digit'; }
  return d.toLocaleString('en-AU', opts);
}

// Whole days since 1970-01-01 in Sydney's calendar. Every daily rotation
// (word, tip, blurb) uses this so they all change at Sydney midnight.
function sydneyDayNumber() {
  var parts = new Intl.DateTimeFormat('en-CA', {
    timeZone: SYDNEY, year: 'numeric', month: '2-digit', day: '2-digit'
  }).format(new Date()).split('-');
  return Math.floor(Date.UTC(+parts[0], +parts[1] - 1, +parts[2]) / 86400000);
}

function pickForToday(list) {
  return list && list.length ? list[sydneyDayNumber() % list.length] : null;
}

// Spot the scam: which puzzle is today's. Puzzle 1 was 25 October 2026.
function puzzleNumber() { return Math.max(1, sydneyDayNumber() - 20751 + 1); }

// ── WORD OF THE DAY ─────────────────────────────────────────
function renderWotd(terms) {
  var term = pickForToday(terms);
  if (!term) return;
  var termEl = document.getElementById('wotd-term');
  var defEl  = document.getElementById('wotd-def');
  if (termEl) termEl.textContent = term.term || '';
  if (defEl)  defEl.textContent  = term.short || '';
}

// ── SHARING ─────────────────────────────────────────────────
// ── NEWS SOURCES: short publisher names and clean headlines ──
var SHORT_SOURCE = {
  'Australian Cyber Security Magazine': 'AU Cyber Security Mag',
  'Security Brief Australia': 'Security Brief',
  'Bleeping Computer AU': 'BleepingComputer',
  'Guardian AU Cyber': 'The Guardian',
  'The Register AU': 'The Register',
  'ABC Tech': 'ABC',
  'Privacy & Compliance AU': 'Google News',
  'ACSC (via Google News)': 'ACSC'
};
function sourceName(s) {
  var name = String(s || '').replace(/^Google News\s*[—-]\s*/i, '');
  return SHORT_SOURCE[name] || name;
}
// Google News headlines end with the publisher ("… - bleepingcomputer.com", "… – BleepingComputer")
function headline(t, source) {
  var s = String(t || '').replace(/\s+[-–|]\s+(?:[\w.-]+\.(?:com|net|org|co|au)(?:\.au)?|The Guardian|The Register|ABC News|Cyber\.gov\.au)\s*$/i, '');
  var pub = sourceName(source).toLowerCase().replace(/\s+/g, '');
  var m = s.match(/^(.*\S)\s+[-–|]\s+([^-–|]{3,40})$/);
  return m && pub && m[2].toLowerCase().replace(/\s+/g, '') === pub ? m[1] : s;
}
// Google News "summaries" only repeat the headline and publisher, so they're not shown.
function hasSummary(s) {
  return !!s.summary && s.summary.length > 60 && !/Google News/i.test(s.source || '');
}

function siteUrl() { return location.href.split('#')[0].split('?')[0]; }

function canNativeShare() { return typeof navigator.share === 'function'; }

function copyText(text) {
  // The clipboard API can be missing, or refuse (permissions, iframes): fall back to execCommand either way
  if (navigator.clipboard && navigator.clipboard.writeText) {
    return navigator.clipboard.writeText(text).catch(function () { return legacyCopy(text); });
  }
  return legacyCopy(text);
}

function legacyCopy(text) {
  try {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    document.execCommand('copy');
    document.body.removeChild(ta);
    return Promise.resolve();
  } catch (e) {
    return Promise.reject(e);
  }
}

// Dated notices take themselves down: <p data-until="2027-01-04T12:00:00+11:00">
function hideExpired() {
  document.querySelectorAll('[data-until]').forEach(function (el) {
    if (Date.now() >= Date.parse(el.getAttribute('data-until'))) el.hidden = true;
  });
}

// ── INIT ────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', function() {
  hideExpired();
  syncThemeButton();
  // On phones the section tabs scroll sideways: bring this page's tab into view
  var tab = document.querySelector('.subnav [aria-current]');
  if (tab) tab.parentNode.scrollLeft = tab.offsetLeft - 48;
  var themeBtn = document.getElementById('theme-btn');
  if (themeBtn) themeBtn.addEventListener('click', toggleTheme);
});
