/* =============================================================================
   GreenChemX — site behaviour
   No dependencies. Content is fully visible without script: anything that
   animates is hidden only under html.js, and never under reduced motion.
   ============================================================================= */

(function () {
  'use strict';

  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  var desktop = window.matchMedia('(min-width: 1280px)');

  /* ---------------------------------------------------------------------------
     Header: deeper surface once the page has scrolled (opacity/transform only)
     ------------------------------------------------------------------------- */
  function initHeader() {
    var header = document.querySelector('.site-header');
    if (!header) return;
    var ticking = false;
    function update() {
      header.classList.toggle('is-scrolled', window.scrollY > 8);
      ticking = false;
    }
    window.addEventListener('scroll', function () {
      if (!ticking) { ticking = true; window.requestAnimationFrame(update); }
    }, { passive: true });
    update();
  }

  /* ---------------------------------------------------------------------------
     Desktop dropdowns (Industries, Capabilities). The top-level label is a
     normal link; the chevron button beside it opens the list. Hover opens too.
     ------------------------------------------------------------------------- */
  function initDropdowns() {
    var items = Array.prototype.slice.call(document.querySelectorAll('.nav__item--sub'));
    if (!items.length) return;
    var hoverTimer = null;

    function setOpen(item, open) {
      var btn = item.querySelector('.nav__sub-toggle');
      var menu = item.querySelector('.nav__menu');
      item.classList.toggle('is-open', open);
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      menu.hidden = !open;
    }
    function closeAll(except) {
      items.forEach(function (it) { if (it !== except) setOpen(it, false); });
    }

    items.forEach(function (item) {
      var btn = item.querySelector('.nav__sub-toggle');
      var menu = item.querySelector('.nav__menu');
      btn.addEventListener('click', function () {
        var open = !item.classList.contains('is-open');
        closeAll(item);
        setOpen(item, open);
        if (open) { var first = menu.querySelector('a'); if (first) first.focus(); }
      });
      item.addEventListener('mouseenter', function () {
        if (!desktop.matches) return;
        clearTimeout(hoverTimer);
        closeAll(item);
        setOpen(item, true);
      });
      item.addEventListener('mouseleave', function () {
        clearTimeout(hoverTimer);
        hoverTimer = setTimeout(function () { setOpen(item, false); }, 180);
      });
      item.addEventListener('focusout', function (e) {
        if (!item.contains(e.relatedTarget)) setOpen(item, false);
      });
      item.addEventListener('keydown', function (e) {
        if (e.key === 'Escape' && item.classList.contains('is-open')) {
          setOpen(item, false);
          btn.focus();
        }
        if ((e.key === 'ArrowDown' || e.key === 'ArrowUp') && item.classList.contains('is-open')) {
          var links = Array.prototype.slice.call(menu.querySelectorAll('a'));
          var i = links.indexOf(document.activeElement);
          e.preventDefault();
          i = e.key === 'ArrowDown' ? Math.min(links.length - 1, i + 1) : Math.max(0, i - 1);
          links[i].focus();
        }
      });
    });
    document.addEventListener('pointerdown', function (e) {
      if (!e.target.closest('.nav__item--sub')) closeAll();
    });
  }

  /* ---------------------------------------------------------------------------
     Mobile drawer: modal dialog with focus trap, Escape, backdrop and
     return of focus to the menu button.
     ------------------------------------------------------------------------- */
  function initDrawer() {
    var openBtn = document.querySelector('[data-nav-open]');
    var drawer = document.getElementById('mobile-nav');
    var backdrop = document.querySelector('.drawer-backdrop');
    if (!openBtn || !drawer) return;
    var closeBtn = drawer.querySelector('[data-nav-close]');
    var closeTimer = null;

    function focusables() {
      return Array.prototype.slice.call(
        drawer.querySelectorAll('a[href], button:not([disabled])'));
    }
    function open() {
      clearTimeout(closeTimer);
      drawer.hidden = false;
      if (backdrop) backdrop.hidden = false;
      // next frame so the transform transition runs
      window.requestAnimationFrame(function () {
        window.requestAnimationFrame(function () {
          drawer.classList.add('is-open');
          if (backdrop) backdrop.classList.add('is-open');
        });
      });
      openBtn.setAttribute('aria-expanded', 'true');
      document.body.classList.add('is-locked');
      closeBtn.focus();
    }
    function close(returnFocus) {
      drawer.classList.remove('is-open');
      if (backdrop) backdrop.classList.remove('is-open');
      openBtn.setAttribute('aria-expanded', 'false');
      document.body.classList.remove('is-locked');
      closeTimer = setTimeout(function () {
        drawer.hidden = true;
        if (backdrop) backdrop.hidden = true;
      }, reduceMotion.matches ? 0 : 300);
      if (returnFocus !== false) openBtn.focus();
    }

    openBtn.addEventListener('click', open);
    closeBtn.addEventListener('click', function () { close(); });
    if (backdrop) backdrop.addEventListener('click', function () { close(); });
    drawer.addEventListener('click', function (e) {
      var a = e.target.closest('a[href]');
      if (a && a.getAttribute('href').indexOf('#') !== -1) close(false);
    });
    drawer.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { close(); return; }
      if (e.key !== 'Tab') return;
      var f = focusables();
      var first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    });
    desktop.addEventListener('change', function (e) {
      if (e.matches && !drawer.hidden) close(false);
    });
  }

  /* ---------------------------------------------------------------------------
     Scroll reveal: [data-reveal] fades and rises once; [data-stagger] does the
     same for its children in sequence. Hidden only under html.js (see CSS).
     ------------------------------------------------------------------------- */
  function initReveal() {
    var els = Array.prototype.slice.call(document.querySelectorAll('[data-reveal], [data-stagger]'));
    if (!els.length) return;
    els.forEach(function (el) {
      if (el.hasAttribute('data-stagger')) {
        Array.prototype.forEach.call(el.children, function (c, i) { c.style.setProperty('--i', Math.min(i, 8)); });
      }
    });
    function showAll() { els.forEach(function (el) { el.classList.add('is-visible'); }); }
    if (reduceMotion.matches || !('IntersectionObserver' in window)) { showAll(); return; }

    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          io.unobserve(entry.target);
        }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    els.forEach(function (el) { io.observe(el); });

    // Safety net: anything still hidden after a jump to an anchor or a print.
    window.addEventListener('beforeprint', showAll);
    window.addEventListener('hashchange', function () { setTimeout(showAll, 50); });
  }

  /* ---------------------------------------------------------------------------
     Enquiry form (Web3Forms delivery: keep the submit logic as is)
     Validates on blur (never per keystroke), reports errors beside the field,
     announces them, and moves focus to the first problem.
     ------------------------------------------------------------------------- */
  function initForm() {
    var form = document.querySelector('[data-validate]');
    if (!form) return;

    var sentEl = form.querySelector('[data-status="sent"]');
    var failedEl = form.querySelector('[data-status="failed"]');
    var submitBtn = form.querySelector('[type="submit"]');

    function fieldOf(input) {
      return input.closest('.field');
    }

    function messageFor(input) {
      if (input.validity.valueMissing) {
        return input.dataset.errorRequired || 'This field is required.';
      }
      if (input.validity.typeMismatch && input.type === 'email') {
        return 'Enter a valid email address, e.g. name@company.com';
      }
      if (input.validity.tooShort) {
        return 'Please describe the question in a few sentences.';
      }
      return input.validationMessage || 'Please check this field.';
    }

    function validate(input) {
      var field = fieldOf(input);
      if (!field) return true;
      var errorEl = field.querySelector('.field__error');
      var ok = input.checkValidity();

      // tooShort only applies once the value is user-dirty, so a pasted or
      // programmatically set value would slip past checkValidity alone.
      var min = input.minLength;
      if (ok && min > 0 && input.value.length > 0 && input.value.length < min) {
        ok = false;
        field.classList.add('has-error');
        input.setAttribute('aria-invalid', 'true');
        if (errorEl) {
          errorEl.textContent =
            'Please describe the question in a few sentences.';
        }
        return false;
      }

      field.classList.toggle('has-error', !ok);
      input.setAttribute('aria-invalid', ok ? 'false' : 'true');
      if (errorEl) errorEl.textContent = ok ? '' : messageFor(input);
      return ok;
    }

    var inputs = form.querySelectorAll('input[required], textarea[required], select[required], input[type="email"]');

    inputs.forEach(function (input) {
      input.addEventListener('blur', function () {
        validate(input);
      });
      // Once a field is marked bad, correct it live so the error clears promptly.
      input.addEventListener('input', function () {
        if (fieldOf(input) && fieldOf(input).classList.contains('has-error')) validate(input);
      });
    });

    form.addEventListener('submit', function (e) {
      e.preventDefault();

      var firstBad = null;
      inputs.forEach(function (input) {
        if (!validate(input) && !firstBad) firstBad = input;
      });

      if (firstBad) {
        firstBad.focus();
        firstBad.scrollIntoView({
          behavior: reduceMotion.matches ? 'auto' : 'smooth',
          block: 'center'
        });
        return;
      }

      // Deliver through Web3Forms (form action). Multiple "need" boxes are joined into one field.
      var data = new FormData(form);
      var needs = data.getAll('need');
      data.delete('need');
      if (needs.length) data.append('need', needs.join(', '));

      function show(el) {
        [sentEl, failedEl].forEach(function (s) { if (s) s.classList.remove('is-visible'); });
        if (el) { el.classList.add('is-visible'); el.focus(); }
      }

      if (submitBtn) { submitBtn.disabled = true; submitBtn.setAttribute('aria-busy', 'true'); }

      fetch(form.action, { method: 'POST', body: data, headers: { Accept: 'application/json' } })
        .then(function (res) { return res.json().then(function (j) { return res.ok && j.success; }); })
        .catch(function () { return false; })
        .then(function (ok) {
          if (submitBtn) submitBtn.removeAttribute('aria-busy');
          if (ok) {
            show(sentEl);
            form.querySelectorAll('input, textarea, select, button').forEach(function (el) {
              el.disabled = true;
            });
          } else {
            show(failedEl);
            if (submitBtn) submitBtn.disabled = false;
          }
        });
    });
  }


  /* ---------------------------------------------------------------------------
     Boot
     ------------------------------------------------------------------------- */
  function boot() {
    initHeader();
    initDropdowns();
    initDrawer();
    initReveal();
    initForm();
    document.querySelectorAll('[data-year]').forEach(function (el) {
      el.textContent = String(new Date().getFullYear());
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
