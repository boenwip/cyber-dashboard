/* hubs.js — pseudosec. Stay safe: ticks the steps and controls you've already ticked on
   I've been scammed and Essential Eight (kept in this browser only, by guide.js). */

document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('[data-progress]').forEach(function (list) {
    var done = {};
    try { done = JSON.parse(localStorage.getItem('csi-track-' + list.dataset.progress)) || {}; } catch (e) {}
    var items = list.children, n = 0;
    for (var i = 0; i < items.length; i++) if (done[i]) { items[i].classList.add('done'); n++; }
    var note = document.getElementById(list.dataset.progress + '-note');
    if (note && n) note.textContent = n === items.length ? 'All ' + n + ' done' : n + ' of ' + items.length + ' done. Carry on';
  });
});
