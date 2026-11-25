// Mobile navigation toggle & language dropdown
(function () {
  var btn = document.querySelector('.nav-toggle');
  var nav = document.getElementById('site-nav');
  if (btn && nav) {
    var openLabel = btn.getAttribute('data-label-open') || 'Open menu';
    var closeLabel = btn.getAttribute('data-label-close') || 'Close menu';
    btn.addEventListener('click', function () {
      var open = nav.classList.toggle('is-open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      btn.setAttribute('aria-label', open ? closeLabel : openLabel);
    });
  }

  var langSwitch = document.querySelector('.lang-switch');
  if (langSwitch) {
    document.addEventListener('click', function (e) {
      if (langSwitch.open && !langSwitch.contains(e.target)) {
        langSwitch.open = false;
      }
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && langSwitch.open) {
        langSwitch.open = false;
      }
    });
  }
})();
