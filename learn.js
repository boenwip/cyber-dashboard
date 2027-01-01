/* learn.js — pseudosec. Learn: the word of the day (from definitions.js), a one-question quiz, the tip of the day
   and practise picks by who they're for.
   Requires shared.js (esc, pickForToday, renderWotd) and definitions.js. */


document.addEventListener('DOMContentLoaded', function () {
  var word = typeof DEFINITIONS !== 'undefined' && pickForToday(DEFINITIONS);
  if (word) {
    renderWotd(DEFINITIONS);
    document.getElementById('wotd-full').textContent = word.full || '';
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
