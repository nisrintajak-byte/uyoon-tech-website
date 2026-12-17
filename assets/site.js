// Copy buttons: <button data-copy="id-of-element">
document.addEventListener('click', function (e) {
  var btn = e.target.closest('[data-copy]');
  if (!btn) return;
  var el = document.getElementById(btn.getAttribute('data-copy'));
  if (!el) return;
  var text = el.textContent.trim();
  function selectIt() {
    var r = document.createRange();
    r.selectNodeContents(el);
    var s = window.getSelection();
    s.removeAllRanges();
    s.addRange(r);
  }
  var done = function () { btn.textContent = 'Copied'; setTimeout(function () { btn.textContent = 'Copy'; }, 1600); };
  try {
    navigator.clipboard.writeText(text).then(done, selectIt);
  } catch (err) {
    selectIt();
  }
});

// Video chapters: <button data-seek="seconds"> inside a .promo-video figure
(function () {
  var figs = document.querySelectorAll('.promo-video');
  Array.prototype.forEach.call(figs, function (fig) {
    var video = fig.querySelector('video');
    var btns = Array.prototype.slice.call(fig.querySelectorAll('[data-seek]'));
    if (!video || !btns.length) return;
    fig.addEventListener('click', function (e) {
      var btn = e.target.closest('[data-seek]');
      if (!btn) return;
      video.currentTime = parseFloat(btn.getAttribute('data-seek')) || 0;
      var p = video.play();
      if (p && p.catch) p.catch(function () {});
    });
    video.addEventListener('timeupdate', function () {
      var t = video.currentTime, cur = null;
      btns.forEach(function (b) { if (t + 0.25 >= parseFloat(b.getAttribute('data-seek'))) cur = b; });
      btns.forEach(function (b) { b.setAttribute('aria-current', b === cur ? 'true' : 'false'); });
    });
  });
})();
