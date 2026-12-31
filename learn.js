/* learn.js — pseudosec. Learn: the word of the day (from definitions.js), a one-question quiz, the tip of the day
   and practise picks by who they're for.
   Requires shared.js (esc, pickForToday, renderWotd) and definitions.js. */

var TIPS = [
  ['Start with your email', 'Turn on multi-factor authentication for your email first. It\'s where every password-reset link goes, so it\'s the key to everything else. An authenticator app or a passkey is stronger than text-message codes.'],
  ['Use a password manager', 'You remember one strong passphrase and it creates and fills the rest. Most phones and browsers include one for free.'],
  ['Hang up and call back', 'A bank, telco or government agency won\'t ask for your password, PIN or one-time code over the phone. Hang up and call back on a number you find yourself.'],
  ['Check for breaches', 'See whether your email has appeared in a data breach at haveibeenpwned.com. If it has, change that password everywhere you used it.'],
  ['Keep things updated', 'Attackers look for devices that are missing a fix that\'s already out. Turn on automatic updates for your phone, computer and browser.'],
  ['Don\'t reuse passwords', 'If one site is breached, attackers try the same email and password everywhere else. A different password per site keeps one breach to one account.'],
  ['Type the address yourself', 'Don\'t use links in unexpected texts or emails to log in. Open the app or type the website address yourself; scammers rely on you clicking.'],
  ['Back up what matters', 'Keep a copy of important files somewhere separate, like an external drive or cloud storage. If ransomware locks your files, you can restore them without paying.'],
  ['Lock your phone', 'Use a PIN, fingerprint or face unlock. A swipe pattern can often be guessed from the smudges on your screen.'],
  ['Trust your gut', 'If a call, email or message feels off, stop. Contact the organisation through details you find yourself. Legitimate organisations won\'t mind.']
];

document.addEventListener('DOMContentLoaded', function () {
  var word = typeof DEFINITIONS !== 'undefined' && pickForToday(DEFINITIONS);
  if (word) {
    renderWotd(DEFINITIONS);
    document.getElementById('wotd-link').href = 'glossary.html#letter-' + word.term[0].toUpperCase();
    quiz(word);
  }
  var tip = pickForToday(TIPS);
  document.getElementById('tip-title').textContent = tip[0];
  document.getElementById('tip-text').textContent = tip[1];
  who();
});

// Today's quiz: yesterday's word, so it isn't the answer shown in the next box
function quiz(today) {
  var i = DEFINITIONS.indexOf(today), word = DEFINITIONS[(i + DEFINITIONS.length - 1) % DEFINITIONS.length];
  var others = DEFINITIONS.filter(function (d) { return d !== word && d.term !== today.term; });
  var a = others[(i * 7) % others.length], b = others[(i * 13 + 5) % others.length];
  if (a === b) b = others[(i * 13 + 6) % others.length];
  var opts = [word, a, b], shift = i % 3;
  opts = opts.slice(shift).concat(opts.slice(0, shift));
  document.getElementById('quiz-q').textContent = 'Which word means: ' + word.short.replace(/\.$/, '') + '?';
  var box = document.getElementById('quiz-opts'), done = document.getElementById('quiz-done');
  box.innerHTML = opts.map(function (o) { return '<button type="button">' + esc(o.term) + '</button>'; }).join('');
  [].forEach.call(box.children, function (btn, k) {
    btn.addEventListener('click', function () {
      [].forEach.call(box.children, function (x, j) { x.disabled = true; if (opts[j] === word) x.classList.add('right'); });
      if (opts[k] !== word) btn.classList.add('wrong');
      done.textContent = (opts[k] === word ? 'Right: ' : 'It was ') + word.term + '.';
      done.parentNode.hidden = false;
    });
  });
}

// Practise picks: who they're for
function who() {
  var btns = document.querySelectorAll('[data-who]'), items = document.querySelectorAll('.picks-mini li');
  btns.forEach(function (b) {
    b.addEventListener('click', function () {
      btns.forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
      items.forEach(function (li) { li.hidden = li.dataset.for.split(' ').indexOf(b.dataset.who) < 0; });
    });
  });
}
