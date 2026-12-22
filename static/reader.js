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

/* Flows lesson content into A4 pages and drives the reader sidebar.
   Without JavaScript the content stays readable as one long sheet (.flow). */
(function () {
  'use strict';
  var doc = document.querySelector('.doc');
  if (!doc) return;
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

  function paginate() {
    if (!flow) return;
    doc.querySelectorAll('.page:not(.fixed)').forEach(function (p) { p.remove(); });
    var tmp = el('div'); tmp.innerHTML = source;
    var blocks = Array.prototype.slice.call(tmp.childNodes).filter(function (n) {
      return n.nodeType === 1 || (n.nodeType === 3 && n.textContent.trim());
    });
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
      if (Math.abs(w - lastWidth) > 30) { lastWidth = w; paginate(); }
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
    paginate();
    if (location.hash) {
      var t = document.getElementById(location.hash.slice(1));
      if (t) t.scrollIntoView();
    }
  }
  // Measure only after the real fonts are in: Ethiopic text is much taller in fallback fonts.
  var started = false;
  function go() { if (!started) { started = true; start(); } }
  if (document.fonts && document.fonts.load) {
    Promise.all(['400', '700'].map(function (w) {
      return Promise.all([document.fonts.load(w + ' 16px Guide', 'ሀለሐ'), document.fonts.load(w + ' 16px Guide', 'Aa1')]);
    })).then(go, go);
    setTimeout(go, 2500);   // never wait forever on a slow connection
    document.fonts.addEventListener && document.fonts.addEventListener('loadingdone', function () { if (started) paginate(); });
  } else {
    window.addEventListener('load', go);
  }
})();
