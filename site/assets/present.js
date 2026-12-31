/* Turns a lesson into 16:9 slides. → shows the next point or animation step, ← goes back. */
(function () {
  'use strict';
  var body = document.body, d = body.dataset, stage = document.getElementById('stage');
  var src = document.getElementById('src').content;
  var slides = [], sections = [];

  function el(tag, cls, html) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html != null) e.innerHTML = html;
    return e;
  }
  function slide(heading) {
    var s = el('section', 'slide');
    var head = el('header', 's-head', '<div class="s-kick">' + d.lid + ' ' + d.title + '</div><h2></h2>');
    head.querySelector('h2').textContent = heading;
    s.appendChild(head);
    s.appendChild(el('div', 's-body'));
    stage.appendChild(s);
    slides.push(s);
    return s;
  }
  function fits(b) { return b.scrollHeight <= b.clientHeight + 1; }

  function build() {
    var title = el('section', 'slide title');
    title.appendChild(el('p', '', d.kicker));
    title.appendChild(el('h1', '', d.lid + ' ' + d.title));
    stage.appendChild(title);
    slides.push(title);
    sections.push({ name: d.title, at: 0 });
    var heading = d.title, sub = null, cur = null;
    function room() { if (!cur) { cur = slide(heading); if (sub) cur.lastChild.appendChild(sub.cloneNode(true)); } return cur.lastChild; }
    function add(node) {
      var b = room();
      b.appendChild(node);
      if (fits(b)) return;
      b.removeChild(node);
      if (/^(UL|OL)$/.test(node.tagName) || node.classList.contains('facts')) {   // split a long list between slides
        var shell = node.cloneNode(false);
        b.appendChild(shell);
        Array.prototype.slice.call(node.children).forEach(function (item) {
          shell.appendChild(item);
          if (fits(b)) return;
          shell.removeChild(item);
          if (!shell.children.length) b.removeChild(shell);
          cur = null; b = room(); shell = node.cloneNode(false); b.appendChild(shell); shell.appendChild(item);
        });
        return;
      }
      if (b.children.length > (sub ? 1 : 0)) { cur = null; b = room(); }
      b.appendChild(node);
      if (!fits(b) && node.tagName === 'P') {                 // one very long paragraph: split at sentences
        var parts = node.innerHTML.split(/(?<=[.።!?]) +/), p = node;
        p.innerHTML = '';
        parts.forEach(function (text) {
          var before = p.innerHTML;
          p.innerHTML = before + (before ? ' ' : '') + text;
          if (!fits(b) && before) { p.innerHTML = before; cur = null; b = room(); p = el('p', '', text); b.appendChild(p); }
        });
      }
    }
    Array.prototype.slice.call(src.cloneNode(true).children).forEach(function (node) {
      if (node.classList.contains('remember')) { cur = null; var box = node.querySelector('ul'); box.classList.add('remember'); box.classList.add('dots'); node = box; }
      if (node.tagName === 'H2') {
        var span = node.querySelector('span:not(.badge)');
        heading = span.textContent; sub = null; cur = null;
        sections.push({ name: heading, at: slides.length });
      } else if (/^H[34]$/.test(node.tagName)) {
        sub = node; cur = null;
      } else if (node.tagName === 'FIGURE' && node.classList.contains('an')) {
        var s = slide(sub ? sub.querySelector('span:not(.letter):not(.num)').textContent.trim() : heading);
        s.replaceChild(node, s.lastChild);
        cur = null;
      } else if (node.classList.contains('questions')) {
        sections.push({ name: d.quiz, at: slides.length });
        Array.prototype.slice.call(node.children).forEach(function (q, i, all) {
          var s = slide(d.quiz + ' ' + (i + 1) + ' / ' + all.length);
          var list = el('ol', 'questions'); list.appendChild(q); s.lastChild.appendChild(list);
        });
      } else add(node);
    });
    // what each press of → does on every slide
    slides.forEach(function (s) {
      var q = s.querySelector('.q');
      if (s.querySelector('figure.an')) s.kind = 'anim';
      else if (q) { s.kind = 'quiz'; s.count = q.querySelector('details') ? 1 : 0; }
      else {
        s.items = Array.prototype.slice.call(s.querySelectorAll('.s-body li, .s-body .fact, .s-body tbody tr'));
        s.kind = 'points'; s.count = s.items.length;
        // a slide that is only a list opens with its first line already showing
        var lead = s.querySelector('.s-body > p, .s-body ul.signs, .s-body ul.police');
        s.first = !lead && s.count ? 1 : 0;
      }
    });
  }

  /* Animation steps: every animation on the slide shares one clock. The current step plays
     round and round, with its line lit, until the presenter moves on. */
  var anims = [], windows = [], clock = 0;
  function readAnim(s) {
    anims = s.querySelector('.an').getAnimations({ subtree: true });
    windows = [];
    Array.prototype.forEach.call(s.querySelectorAll('.an-steps li'), function (li) {
      var a = anims.filter(function (x) { return x.effect.target === li; })[0];
      if (!a) return;
      var T = a.effect.getTiming().duration;
      var on = a.effect.getKeyframes().filter(function (k) { return +k.opacity === 1; }).map(function (k) { return k.computedOffset; });
      var inner = on.filter(function (o) { return o > 0 && o < 1; });
      var from = on.indexOf(0) !== -1 ? 0 : Math.min.apply(null, inner);
      var to = from === 0 ? Math.min.apply(null, inner) : Math.max.apply(null, inner.concat(on.filter(function (o) { return o === 1; })));
      windows.push([from * T, to * T - 40]);
    });
    s.count = Math.max(0, windows.length - 1);
  }
  function seek(t) { anims.forEach(function (a) { a.currentTime = t; }); clock = t; }
  function playFrom(t) { anims.forEach(function (a) { a.currentTime = t; a.play(); }); }
  function watch() {
    var s = slides[at];
    if (s && s.kind === 'anim' && windows.length) {
      var w = windows[step], a = anims[0];
      if (a && (a.currentTime >= w[1] || a.currentTime < w[0] - 50)) playFrom(w[0]);
    }
    requestAnimationFrame(watch);
  }

  var at = 0, step = 0;
  function show(n, last) {
    at = Math.max(0, Math.min(slides.length - 1, n));
    slides.forEach(function (s, i) { s.hidden = i !== at; });
    var s = slides[at];
    anims = []; windows = [];
    if (s.kind === 'anim') readAnim(s);
    step = last ? s.count || 0 : s.first || 0;
    paint();
    history.replaceState(null, '', '#' + (at + 1));
    var sec = 0;
    sections.forEach(function (x, i) { if (x.at <= at) sec = i; });
    pick.value = sec;
    count.textContent = (at + 1) + ' / ' + slides.length;
    if (other) other.href = d.other + '#sec-' + sec;
  }
  function paint() {
    var s = slides[at];
    if (s.kind === 'points') s.items.forEach(function (x, i) { x.classList.toggle('hide', i >= step); });
    if (s.kind === 'anim' && windows.length) playFrom(windows[step][0]);
    if (s.kind === 'quiz') {
      var p = s.querySelector('details p'), opts = s.querySelectorAll('.opts li');
      if (p) {
        var letter = p.textContent.split('.')[0];
        opts.forEach(function (li) { li.classList.toggle('right', step === 1 && li.querySelector('.l').textContent === letter); });
      }
    }
  }
  function next() { if (step < (slides[at].count || 0)) { step++; paint(); } else if (at < slides.length - 1) show(at + 1); }
  function back() { if (step > (slides[at].first || 0)) { step--; paint(); } else if (at > 0) show(at - 1, true); }

  var bar = el('nav', 'bar'), pick = el('select'), count = el('span', 'count'), other;
  function button(label, fn, name) {
    var b = el('button', '', label); b.type = 'button';
    if (name) b.setAttribute('aria-label', name);
    b.addEventListener('click', function () { b.blur(); fn(); });
    bar.appendChild(b);
  }
  function full() { if (document.fullscreenElement) document.exitFullscreen(); else document.documentElement.requestFullscreen(); }
  function fit() {
    var k = Math.min(window.innerWidth / 1280, window.innerHeight / 720);
    stage.style.transform = 'translate(-50%,-50%) scale(' + k + ')';
  }

  function start() {
    var asked = location.hash;
    build();
    button('←', back, 'Back'); bar.appendChild(count); button('→', next, 'Next');
    sections.forEach(function (x, i) { var o = el('option', '', ''); o.value = i; o.textContent = x.name; pick.appendChild(o); });
    pick.setAttribute('aria-label', d.slides);
    pick.addEventListener('change', function () { pick.blur(); show(sections[+pick.value].at); });
    bar.appendChild(pick);
    if (document.documentElement.requestFullscreen) button(d.full, full);
    other = el('a', '', d.otherName); bar.appendChild(other);
    body.appendChild(bar);
    var x = el('a', 'exit', '✕');
    x.href = d.exitTo; x.title = d.exit; x.setAttribute('aria-label', d.exit);
    body.appendChild(x);
    fit();
    var m = /^#sec-(\d+)$/.exec(asked);
    show(m ? (sections[+m[1]] || sections[0]).at : (parseInt(asked.slice(1), 10) || 1) - 1);
    document.documentElement.classList.remove('placing');
    watch();
  }

  window.addEventListener('resize', fit);
  document.addEventListener('keydown', function (e) {
    if (e.target.tagName === 'SELECT' || e.ctrlKey || e.metaKey || e.altKey) return;
    if (['ArrowRight', 'ArrowDown', 'PageDown', ' ', 'Enter'].indexOf(e.key) !== -1) { e.preventDefault(); next(); }
    else if (['ArrowLeft', 'ArrowUp', 'PageUp', 'Backspace'].indexOf(e.key) !== -1) { e.preventDefault(); back(); }
    else if (e.key === 'Home') show(0);
    else if (e.key === 'End') show(slides.length - 1);
    else if (e.key === 'f') full();
    else if (e.key === 'Escape' && !document.fullscreenElement) location.href = d.exitTo;
  });
  stage.addEventListener('click', function (e) { if (e.clientX < window.innerWidth / 4) back(); else next(); });
  var idle;
  function wake() { body.classList.remove('idle'); clearTimeout(idle); idle = setTimeout(function () { body.classList.add('idle'); }, 3000); }
  document.addEventListener('mousemove', wake);
  document.addEventListener('pointerdown', wake);
  wake();
  if (document.fonts && document.fonts.load) Promise.all([document.fonts.load('400 28px Guide', 'ሀAa'), document.fonts.load('700 28px Guide', 'ሀAa')]).then(start, start);
  else start();
})();
