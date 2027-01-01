/* Finished lessons: remembered in this browser only (localStorage), no account needed. */
var Progress = (function () {
  'use strict';
  var KEY = 'menja.done';
  function read() { try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { return []; } }
  function save(list) { try { localStorage.setItem(KEY, JSON.stringify(list)); } catch (e) {} }
  function show() {
    var done = read();
    document.querySelectorAll('[data-lesson]').forEach(function (el) {
      var id = el.getAttribute('data-lesson');
      if (id && el.tagName !== 'MAIN') el.classList.toggle('done', done.indexOf(id) !== -1);
    });
    document.querySelectorAll('.course-progress').forEach(function (bar) {
      var c = bar.getAttribute('data-course'), total = +bar.getAttribute('data-total') || 0;
      var n = done.filter(function (id) { return id === c + '/all'; }).length;
      bar.classList.toggle('started', n > 0 && total > 0);
      var i = bar.querySelector('i');
      if (i && total) i.style.width = Math.min(100, n / total * 100) + '%';
    });
  }
  function mark(id) {
    if (!id) return;
    var done = read();
    if (done.indexOf(id) === -1) { done.push(id); save(done); show(); }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', show); else show();
  return { mark: mark };
})();

/* Changing language keeps your place: the link carries it as #at-<spot>_<part of the way to the next spot>. */
var Place = (function () {
  'use strict';
  var pattern = /^#at-([\d.]*)_(\d+)$/, link = document.querySelector('.lang-switch a'), find = null;
  function carry() { if (link) link.href = link.href.split('#')[0] + (window.scrollY > 40 && find ? '#at-' + find() : ''); }
  if (link) ['pointerdown', 'click', 'focus'].forEach(function (e) { link.addEventListener(e, carry); });
  return {
    // the page is where it should be: let it be seen
    ready: function () { document.documentElement.classList.remove('placing'); },
    // find() → "spot_thousandths" for the place now on screen
    by: function (fn) { find = fn; },
    // the place asked for in the address, once; the address is then cleaned up
    asked: function () {
      var m = pattern.exec(location.hash);
      if (!m) return null;
      history.replaceState(null, '', location.pathname + location.search);
      return { spot: m[1], part: +m[2] / 1000 };
    }
  };
})();

/* Flows lesson content into A4 pages and drives the reader sidebar.
   Without JavaScript the content stays readable as one long sheet (.flow). */
(function () {
  'use strict';
  var doc = document.querySelector('.doc');
  if (!doc) {                                    // home page: same share of the way down
    var room = function () { return Math.max(1, document.documentElement.scrollHeight - window.innerHeight); };
    Place.by(function () { return '_' + Math.round(window.scrollY / room() * 1000); });
    var home = Place.asked();
    if (home) window.scrollTo({ top: home.part * room(), behavior: 'instant' });
    Place.ready();
    return;
  }
  var flow = doc.querySelector('.flow');
  var source = flow ? flow.innerHTML : '';
  var head = doc.getAttribute('data-head') || '';
  var foot = doc.getAttribute('data-foot') || '';
  var site = doc.getAttribute('data-site') || '';
  var lastWidth = 0;

  function el(tag, cls, html) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html != null) e.innerHTML = html;
    return e;
  }

  function newPage() {
    var page = el('section', 'page');
    page.appendChild(el('header', 'pg-head', '<b>' + head + '</b><span>' + foot + '</span>'));
    var body = el('div', 'pg-body');
    page.appendChild(body);
    page.appendChild(el('footer', 'pg-foot', '<span>' + site + '</span><span class="no"></span>'));
    doc.appendChild(page);
    return body;
  }

  function fits(body) { return !body.parentNode.classList.contains('tall') && body.scrollHeight <= body.clientHeight + 1; }
  // One block taller than a whole page (small phones): let that page grow instead of cutting the text off.
  function grow(body) { if (!fits(body)) body.parentNode.classList.add('tall'); }
  function isHeading(n) { return n && n.nodeType === 1 && /^H[1-6]$/.test(n.tagName); }
  function splittable(n) { return n.nodeType === 1 && /^(UL|OL)$/.test(n.tagName) && n.children.length > 1; }

  // Move trailing headings from the old page to the new one so a heading never ends a page.
  function carryHeadings(from, to) {
    var moved = [];
    while (from.lastElementChild && isHeading(from.lastElementChild) && from.children.length > 1) {
      moved.unshift(from.lastElementChild);
      from.removeChild(from.lastElementChild);
    }
    moved.forEach(function (h) { to.appendChild(h); });
  }

  // Both languages have the same headings, blocks and list items in the same order, so
  // "third block under the fifth heading, second item" is the same place in either one.
  function mark(blocks) {
    var h = 0, n = 0;
    blocks.forEach(function (b) {
      if (b.nodeType !== 1) return;
      if (isHeading(b)) { h++; n = 0; } else n++;
      if (splittable(b)) Array.prototype.forEach.call(b.children, function (li, i) { li.setAttribute('data-spot', h + '.' + n + '.' + (i + 1)); });
      else b.setAttribute('data-spot', h + '.' + n);
    });
  }
  function spots() {
    return Array.prototype.map.call(doc.querySelectorAll('[data-spot]'), function (e) {
      return { name: e.getAttribute('data-spot'), y: e.getBoundingClientRect().top + window.scrollY };
    });
  }
  function after(list, y) { for (var i = 0; i < list.length; i++) if (list[i].y > y + 1) return list[i].y; return document.documentElement.scrollHeight; }
  var EYE = 90;                                  // reading line, just under the buttons at the top
  function placeNow() {
    var list = spots(), y = window.scrollY + EYE, at = { name: '', y: 0 };
    list.forEach(function (s) { if (s.y <= y && s.y > at.y) at = s; });
    return { spot: at.name, part: (y - at.y) / Math.max(1, after(list, at.y) - at.y) };
  }
  function goTo(place) {
    var list = spots(), at = place.spot ? null : { y: 0 }, name = place.spot;
    while (!at && name) {                        // a block that only one language has: use the one before it
      at = list.filter(function (s) { return s.name === name; })[0];
      if (!at) { var p = name.split('.'), last = +p.pop(); name = last > 1 ? p.concat(last - 1).join('.') : p.length > 1 ? p.join('.') : last ? p.concat(0).join('.') : ''; }
    }
    if (at) window.scrollTo({ top: at.y + place.part * (after(list, at.y) - at.y) - EYE, behavior: 'instant' });
    track();
  }
  Place.by(function () { var p = placeNow(); return p.spot + '_' + Math.round(p.part * 1000); });
  function reflow() { var p = window.scrollY > 40 ? placeNow() : null; paginate(); if (p) goTo(p); }

  function paginate() {
    if (!flow) return;
    doc.querySelectorAll('.page:not(.fixed)').forEach(function (p) { p.remove(); });
    var tmp = el('div'); tmp.innerHTML = source;
    var blocks = Array.prototype.slice.call(tmp.childNodes).filter(function (n) {
      return n.nodeType === 1 || (n.nodeType === 3 && n.textContent.trim());
    });
    mark(blocks);
    var body = newPage();
    blocks.forEach(function (block) {
      // every topic starts on a fresh page
      if (block.classList && block.classList.contains('topic') && body.children.length) body = newPage();
      body.appendChild(block);
      if (fits(body)) return;
      body.removeChild(block);
      if (splittable(block)) {
        var items = Array.prototype.slice.call(block.children);
        var shell = block.cloneNode(false);
        body.appendChild(shell);
        items.forEach(function (li) {
          shell.appendChild(li);
          if (fits(body)) return;
          shell.removeChild(li);
          if (!shell.children.length) body.removeChild(shell);
          var next = newPage();
          if (!shell.children.length) carryHeadings(body, next);
          body = next;
          shell = block.cloneNode(false);
          body.appendChild(shell);
          shell.appendChild(li);
          grow(body);
        });
        return;
      }
      if (body.children.length) {
        var next = newPage();
        carryHeadings(body, next);
        body = next;
      }
      body.appendChild(block);
      grow(body);
    });
    doc.classList.add('paged');
    if (flow.parentNode) flow.parentNode.removeChild(flow);   // keep ids unique once pages exist
    number();
    watchAnims();
    document.dispatchEvent(new Event('paged'));
  }

  // Looping pictures play only while they are on screen.
  var seen = window.IntersectionObserver && new IntersectionObserver(function (list) {
    list.forEach(function (e) { e.target.classList.toggle('off', !e.isIntersecting); });
  });
  function watchAnims() {
    if (!seen) return;
    seen.disconnect();
    doc.querySelectorAll('.an').forEach(function (a) { seen.observe(a); });
  }

  function pages() { return Array.prototype.slice.call(doc.querySelectorAll('.page')); }

  function number() {
    var all = pages(), total = all.length;
    all.forEach(function (p, i) {
      var no = p.querySelector('.pg-foot .no');
      if (no) no.textContent = i + 1;
      p.id = 'page-' + (i + 1);
    });
    // page numbers next to each lesson part, in the sidebar and on the cover
    document.querySelectorAll('[data-target]').forEach(function (a) {
      var t = document.getElementById(a.getAttribute('data-target'));
      var page = t && t.closest('.page');
      var pg = a.querySelector('.pg');
      if (page && pg) pg.textContent = all.indexOf(page) + 1;
    });
    var totalEl = document.querySelector('.r-total');
    if (totalEl) totalEl.textContent = total;
    track();
  }

  // Sidebar: current page, progress, and highlight the part being read
  var links = Array.prototype.slice.call(document.querySelectorAll('.r-toc a[data-target]'));
  function track() {
    var all = pages();
    if (!all.length) return;
    var mid = window.innerHeight * 0.35, cur = 0;
    all.forEach(function (p, i) { if (p.getBoundingClientRect().top < mid) cur = i; });
    if (all.length > 1 && cur === all.length - 1) Progress.mark(doc.getAttribute('data-lesson'));
    var now = document.querySelector('.r-now');
    if (now) now.textContent = cur + 1;
    var bar = document.querySelector('.r-progress i');
    if (bar) bar.style.width = ((cur + 1) / all.length * 100) + '%';
    var on = null;
    links.forEach(function (a) {
      var t = document.getElementById(a.getAttribute('data-target'));
      if (t && t.getBoundingClientRect().top < mid) on = a;
    });
    links.forEach(function (a) { a.classList.toggle('on', a === on); });
  }

  var ticking = false;
  window.addEventListener('scroll', function () {
    if (ticking) return; ticking = true;
    requestAnimationFrame(function () { ticking = false; track(); });
  }, { passive: true });

  // Re-flow when the sheet size changes (rotating a phone, resizing a window).
  var resizeTimer;
  function onResize() {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(function () {
      var w = doc.clientWidth;
      if (Math.abs(w - lastWidth) > 30) { lastWidth = w; reflow(); }
    }, 150);
  }
  window.addEventListener('resize', onResize);
  if (window.ResizeObserver) new ResizeObserver(onResize).observe(doc);

  // Mobile menu
  var toggle = document.querySelector('.reader-toggle');
  var scrim = document.querySelector('.scrim');
  function setOpen(open) { document.body.classList.toggle('reader-open', open); }
  if (toggle) toggle.addEventListener('click', function () { setOpen(!document.body.classList.contains('reader-open')); });
  if (scrim) scrim.addEventListener('click', function () { setOpen(false); });
  document.querySelectorAll('.reader a').forEach(function (a) { a.addEventListener('click', function () { setOpen(false); }); });

  function start() {
    lastWidth = doc.clientWidth;
    var place = Place.asked();
    paginate();
    if (place) goTo(place);
    else if (location.hash) {
      var t = document.getElementById(location.hash.slice(1));
      if (t) t.scrollIntoView();
    }
    Place.ready();
  }
  // Measure only after the real fonts are in: Ethiopic text is much taller in fallback fonts.
  var started = false;
  function go() { if (!started) { started = true; start(); } }
  if (document.fonts && document.fonts.load) {
    Promise.all(['400', '700'].map(function (w) {
      return Promise.all([document.fonts.load(w + ' 16px Guide', 'ሀለሐ'), document.fonts.load(w + ' 16px Guide', 'Aa1')]);
    })).then(go, go);
    setTimeout(go, 2500);   // never wait forever on a slow connection
    document.fonts.addEventListener && document.fonts.addEventListener('loadingdone', function () { if (started) reflow(); });
  } else {
    window.addEventListener('load', go);
  }
})();

/* The menu closes when you click elsewhere or press Escape. */
(function () {
  var menu = document.querySelector('.menu');
  if (!menu) return;
  document.addEventListener('click', function (e) { if (!menu.contains(e.target)) menu.open = false; });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') menu.open = false; });
})();
