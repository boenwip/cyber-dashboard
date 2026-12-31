/* leaked.js — pseudosec. Already leaked: pick what leaked and only those answers stay, opened.
   Without JavaScript every answer is there, folded. Nothing is stored or sent. */
document.addEventListener('DOMContentLoaded', function () {
  var pick = document.getElementById('leak-pick'), leaks = [].slice.call(document.querySelectorAll('.leak'));
  leaks.forEach(function (d) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'pill';
    b.textContent = d.querySelector('b').textContent;
    b.setAttribute('aria-pressed', 'false');
    b.setAttribute('aria-controls', d.id);
    pick.appendChild(b);
  });
  pick.hidden = false;
  pick.addEventListener('click', function (e) {
    var b = e.target.closest('.pill');
    if (!b) return;
    b.setAttribute('aria-pressed', b.getAttribute('aria-pressed') === 'true' ? 'false' : 'true');
    var on = [].map.call(pick.children, function (x) { return x.getAttribute('aria-pressed') === 'true'; });
    var any = on.indexOf(true) > -1;
    leaks.forEach(function (d, i) { d.hidden = any && !on[i]; d.open = on[i]; });
  });
});
