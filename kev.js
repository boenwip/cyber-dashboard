/* kev.js — pseudosec. Reads CISA's exploited list (data/cve.json) for the home page and Exploited:
   plain words for each kind of flaw, and one row per product and day. */

// CWE numbers name the kind of mistake; this says what it can let an attacker do
var KEV_CAN = [
  ['Run their own code on it', [77, 78, 94, 95, 426, 427, 434, 470, 502, 1336]],
  ['Crash it or run their own code', [119, 120, 121, 122, 125, 190, 416, 787, 843]],
  ['Get in without a valid login', [287, 288, 290, 294, 306, 798, 1188, 1390, 1391]],
  ['Do things their account shouldn\'t allow', [269, 284, 285, 639, 648, 732, 862, 863, 1220]],
  ['Read or change its database', [89]],
  ['Reach files or data they shouldn\'t', [22, 23, 36, 73, 200, 203, 538, 552, 611]],
  ['Use it to reach other systems on the network', [441, 918]],
  ['Run code in a visitor\'s browser', [79]],
  ['Use harmful code hidden in the product', [506]],
  ['Get around a built-in protection', [20, 41, 116, 345, 347, 356, 693, 1021]]
];
// The description wins where it says so: the category alone called an iPhone takeover "read its database"
function kevCan(c) {
  if (/arbitrary (code|command|OS command)|(code|command) execution|execute (arbitrary |OS |malicious )?(code|command)/i.test(c.description || '')) return KEV_CAN[0][0];
  var n = (c.cwes || []).map(function (w) { return +String(w).replace('CWE-', ''); });
  for (var i = 0; i < KEV_CAN.length; i++) if (KEV_CAN[i][1].some(function (x) { return n.indexOf(x) > -1; })) return KEV_CAN[i][0];
  return 'See the details';
}
// Newest first; several flaws in one product on one day become one row
function kevRows(items) {
  var rows = [], at = {};
  items.filter(function (c) { return c.date_added; })
    .sort(function (a, b) { return a.date_added < b.date_added ? 1 : a.date_added > b.date_added ? -1 : 0; })
    .forEach(function (c) {
      var k = c.name + '|' + c.date_added, r = at[k];
      if (!r) rows.push(r = at[k] = { name: String(c.name || c.id).replace(/ Multiple Products$/, ' (several products)'), added: c.date_added, due: c.due_date, home: !!c.home, ransomware: false, fix: '', flaws: [], can: [] });
      r.flaws.push(c);
      r.ransomware = r.ransomware || c.ransomware === 'Known';
      r.fix = r.fix || c.fix || '';
      if (c.due_date && c.due_date < r.due) r.due = c.due_date;
      if (r.can.indexOf(kevCan(c)) < 0) r.can.push(kevCan(c));
    });
  return rows;
}
// CISA's dates are plain days; read them as Sydney midnight
function kevDay(d) { return formatDate(d + 'T00:00:00+10:00'); }
