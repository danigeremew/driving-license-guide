/* Turns a course into 16:9 slides. → next step or slide, ← back.
   Every slide is laid out for what is on it: text beside its own animation, short parts side by side as cards,
   and letters as large as the space allows. */
(function () {
  'use strict';
  var body = document.body, d = body.dataset, stage = document.getElementById('stage');
  var src = document.getElementById('src').content;
  var slides = [], sections = [], lesson = null;

  function el(tag, cls, html) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html != null) e.innerHTML = html;
    return e;
  }
  function all(root, q) { return Array.prototype.slice.call(root.querySelectorAll(q)); }
  function label(h) { return h.querySelector('span:not(.badge):not(.letter):not(.num)').textContent.trim(); }
  function size(nodes) { return nodes.reduce(function (n, b) { return n + b.textContent.length; }, 0); }
  function template(name) { return document.querySelector('template[data-art="' + name + '"]'); }

  // the same drawing can be on several slides: each copy gets its own ids
  var copies = 0;
  function drawing(name, cls) {
    var box = el('div', cls), n = ++copies;
    box.setAttribute('aria-hidden', 'true');
    box.appendChild(template(name).content.cloneNode(true));
    box.innerHTML = box.innerHTML.replace(/ id="([^"]+)"/g, ' id="$1-c' + n + '"').replace(/url\(#([^)"]+)\)/g, 'url(#$1-c' + n + ')').replace(/href="#([^"]+)"/g, 'href="#$1-c' + n + '"');
    return box;
  }

  /* ── Building ─────────────────────────────────────────────────────────── */
  function slide(kind, title, crumb) {
    var s = el('section', 'slide ' + kind);
    if (title != null) {
      var h = el('header', 's-head', '<b class="s-no"></b><div><p></p><h2></h2></div>');
      h.querySelector('b').textContent = lesson.lid || '?';
      h.querySelector('p').textContent = crumb || lesson.title;
      h.querySelector('h2').textContent = title;
      s.appendChild(h);
      s.body = s.appendChild(el('div', 's-body'));
    }
    s.kind = kind; s.count = 0;
    stage.appendChild(s); slides.push(s);
    return s;
  }
  function within(b) { return b.scrollHeight <= b.clientHeight + 1 && b.scrollWidth <= b.clientWidth + 1; }
  // sign cards have a fixed height, so each one is checked too: text spilling out of a card does not grow the slide
  function fits(b) { return within(b) && all(b, '.signs li').every(within); }
  // the largest letters that fit; 0 when even the smallest do not
  function fitText(b, lo, hi) {
    var best = 0;
    while (lo <= hi) {
      var mid = (lo + hi) >> 1;
      b.style.fontSize = mid + 'px';
      if (fits(b)) { best = mid; lo = mid + 1; } else hi = mid - 1;
    }
    if (best) b.style.fontSize = best + 'px';
    return best;
  }
  function alone(s) { slides.forEach(function (x) { x.hidden = x !== s; }); }

  function titleSlide(kicker, name, intro, big) {
    var s = slide('title');
    var t = el('div', 't-text');
    t.appendChild(el('p', 't-kick', kicker));
    t.appendChild(el('h1', '', name));
    intro.forEach(function (p) { p.className = 't-intro'; t.appendChild(p); });
    if (big) s.appendChild(el('div', 't-no', big));
    s.appendChild(t);
    s.appendChild(drawing('banner', 'banner'));
    return s;
  }

  function build() {
    sections.push({ name: d.course, at: 0, top: true });
    titleSlide(d.kicker, d.course, []);
    all(src, 'div[data-lid]').forEach(buildLesson);
    slides.forEach(function (s, i) { s.no = i; s.hidden = true; });
  }

  function buildLesson(part) {
    lesson = { lid: part.getAttribute('data-lid'), title: part.getAttribute('data-title') };
    lesson.art = JSON.parse(part.getAttribute('data-art') || '{}');
    sections.push({ name: lesson.title, no: lesson.lid, at: slides.length, top: true });
    var nodes = Array.prototype.slice.call(part.children), intro = [];
    while (nodes.length && nodes[0].tagName === 'P') intro.push(nodes.shift());
    titleSlide(d.kicker + ' · ' + d.course, lesson.title, intro, lesson.lid);

    // 1. cut the lesson into units: a heading, its text, and at most one animation
    var n_ = {}, units = [], h2 = lesson.title, sec = 0, h3 = '', sub = '', u = null;
    function unit(kind) { n_[sec] = (n_[sec] || 0) + 1; u = { id: sec + '.' + n_[sec], kind: kind || 'text', h2: h2, sec: sec, h3: h3, sub: sub, blocks: [] }; units.push(u); return u; }
    nodes.forEach(function (n) {
      var c = n.classList;
      if (n.tagName === 'H2') { h2 = label(n); sec++; h3 = sub = ''; u = null; }
      else if (n.tagName === 'H3') { h3 = sub = label(n); u = null; }
      else if (n.tagName === 'H4') { sub = label(n); u = null; }
      else if (n.tagName === 'FIGURE' && c.contains('an')) { if (!u || u.kind !== 'text') unit(); u.anim = n; u = null; }
      else if (c.contains('signs')) { unit('signs').blocks.push(n); u = null; }
      else if (c.contains('police')) { unit('police').blocks.push(n); u = null; }
      else if (c.contains('remember')) { unit('remember').blocks.push(n); u = null; }
      else if (c.contains('questions')) { unit('quiz').blocks.push(n); u = null; }
      else { if (!u) unit(); u.blocks.push(n); }
    });

    // 2. a short opening line goes on the slide it opens
    for (var i = 0; i + 1 < units.length; i++) {
      var a = units[i], b = units[i + 1];
      if (a.kind === 'text' && !a.anim && !a.sub && a.sec === b.sec && b.kind !== 'remember' && size(a.blocks) < 170 &&
          a.blocks.every(function (x) { return x.tagName === 'P' || (x.tagName === 'UL' && x.children.length === 1) || x.classList.contains('facts') && b.kind === 'signs'; })) {
        b.lead = a.blocks; units.splice(i, 1); i--;
      }
    }

    // 3. lay the units out
    var last = 0;
    for (i = 0; i < units.length; i++) {
      u = units[i];
      if (u.sec !== last && u.kind !== 'quiz') { last = u.sec; sections.push({ name: u.h2, at: slides.length }); }
      if (u.kind === 'signs') signs(u);
      else if (u.kind === 'police') police(u);
      else if (u.kind === 'remember') remember(u);
      else if (u.kind === 'quiz') quiz(u);
      else {
        var run = [u];
        while (small(u) && run.length < 3 && units[i + run.length] && units[i + run.length].sec === u.sec && small(units[i + run.length])) run.push(units[i + run.length]);
        if (run.length > 1 && columns(run)) { i += run.length - 1; continue; }
        if (u.anim && together(u)) continue;
        if (u.blocks.length || u.lead) text(u);
        if (u.anim) { u.blocks = []; u.lead = null; together(u); }
      }
    }
  }
  function small(u) { return u.kind === 'text' && !u.anim && u.sub && !u.lead && size(u.blocks) < 330 && !u.blocks.some(function (b) { return b.classList.contains('groups') || b.classList.contains('tbl'); }); }
  function crumb(u, inner) { return inner && u.sub ? lesson.title + '  ›  ' + u.h2 + (u.h3 && u.h3 !== u.sub ? '  ›  ' + u.h3 : '') : lesson.title; }
  function heading(u) { return u.sub || u.h2; }
  function put(box, u) {
    (u.lead || []).forEach(function (x) { box.appendChild(x).classList.add('lead'); });
    u.blocks.forEach(function (x) { box.appendChild(x); });
  }

  // several short parts, side by side
  function columns(run) {
    var s = slide('cols', run[0].h2, lesson.title);
    alone(s);
    var grid = s.body.appendChild(el('div', 'cols-in n' + run.length));
    run.forEach(function (u) {
      var c = grid.appendChild(el('article', 'card', '<h3></h3>'));
      c.firstChild.textContent = u.sub;
      put(c, u);
    });
    if (fitText(s.body, 22, 32)) return true;
    run.forEach(function (u, i) { u.blocks = Array.prototype.slice.call(grid.children[i].children, 1); });
    slides.pop(); stage.removeChild(s);
    return false;
  }

  // text and its animation on one slide
  function together(u) {
    var s = slide('anim', heading(u), crumb(u, true)), b = s.body, fig = u.anim;
    alone(s);
    var svg = fig.querySelector('svg'), box = svg.viewBox.baseVal, steps = fig.querySelector('.an-steps');
    var wide = box.width / box.height > 2.15, words = u.blocks.length || u.lead;
    s.classList.add(wide ? (words ? 'beside' : 'over') : 'left');
    if (!words && !steps) s.classList.add('only');
    var side = words || (!wide && steps) ? b.appendChild(el('div', 'side')) : null;
    if (words) put(side, u);
    b.appendChild(fig);
    if (steps && !wide) { // the lines keep the figure's class, which is what lights them up
      var holder = side.appendChild(el('div', 'steplist ' + fig.className)); holder.classList.remove('fig');
      holder.appendChild(steps);
    }
    var cap = fig.querySelector('figcaption');
    if (cap && (cap.textContent.trim() === heading(u) || !words && !steps)) cap.remove();
    if (!side) return true;
    var crowded = wide && steps && steps.children.length > 3;
    if (!crowded && fitText(side, words ? 20 : 17, 28)) return true;
    if (!words) return true;
    // too much text: the caller puts it on a slide of its own first
    (u.lead || []).concat(u.blocks).forEach(function (x) { x.remove(); });
    if (steps) fig.insertBefore(steps, cap && cap.parentNode ? cap : null);
    slides.pop(); stage.removeChild(s);
    return false;
  }

  // text only, with a picture drawn for it when there is one
  function text(u) {
    var s, b, base = 25, made = [];
    var pics = lesson.art[u.id];
    function fresh() { s = slide('text' + (pics ? ' with-art' : ''), heading(u), crumb(u, true)); b = s.body; b.style.fontSize = base + 'px'; alone(s); made.push(s); }
    fresh();
    (u.lead || []).concat(u.blocks).forEach(add);
    function add(n) {
      if (u.lead && u.lead.indexOf(n) !== -1) n.classList.add('lead');
      b.appendChild(n);
      if (!pics && n.tagName === 'UL' && n.children.length > 6 && size([n]) / n.children.length < 75) n.classList.add('two');
      if (fits(b)) return;
      b.removeChild(n);
      var items = Array.prototype.slice.call(n.children);
      if (!/^(UL|OL)$/.test(n.tagName) && !n.classList.contains('facts') || items.length < 2) { if (b.children.length) fresh(); b.appendChild(n); return; }
      b.appendChild(n);                                       // a little smaller, and it may all fit on one slide
      b.style.fontSize = '21px'; if (fits(b)) return;
      b.style.fontSize = base + 'px'; b.removeChild(n);
      var room = b.children.length;
      // share a long list out evenly
      for (var k = 1; k <= items.length; k++) {
        if (k === 1 && room) continue;
        var per, ok = true, first = made.length, keep = s, start = 0;
        for (var j = 0; j < k && ok; j++) {
          if (j) fresh();
          per = Math.ceil((items.length - start) / (k - j));
          if (items.length > 5) s.range = [start + 1, start + per];
          var shell = n.cloneNode(false); if (n.tagName === 'OL') shell.start = start + 1;
          items.slice(start, start + per).forEach(function (x) { shell.appendChild(x); });
          start += per; b.appendChild(shell); ok = fits(b);
        }
        if (ok) return;
        while (made.length > first) { var x = made.pop(); slides.pop(); stage.removeChild(x); }
        s = keep; b = s.body; s.range = null; while (b.children.length > room) b.removeChild(b.lastChild);
      }
      if (!room) return;
      items.forEach(function (x) { n.appendChild(x); });        // no room left beside what is here: start a new slide
      fresh(); add(n);
    }
    made.forEach(function (x, i) {
      alone(x);
      if (pics && !x.querySelector('.tbl')) {
        // "name@7" belongs beside the seventh line of a long list
        var pic = pics.filter(function (q) { var at = +q.split('@')[1]; return at && x.range && at >= x.range[0] && at <= x.range[1]; })[0] || pics[i % pics.length];
        x.appendChild(drawing(pic.split('@')[0], 'art'));
        x.body.style.fontSize = '';
        fitText(x.body, 20, 33);
        return;
      }
      x.classList.remove('with-art');
      x.bare = lesson.lid + '|' + u.id + '|' + i;
      fitText(x.body, 22, 36);
    });
  }

  function signs(u) {
    var items = Array.prototype.slice.call(u.blocks[0].children), n = Math.ceil(items.length / 6), at = 0;
    if (u.lead) { var f = slide('text', u.h2, lesson.title); alone(f); u.lead.forEach(function (x) { f.body.appendChild(x); });
      var set = f.appendChild(el('div', 'art fan')); items.slice(0, 40).filter(function (x, i, l) { return i % Math.max(1, Math.floor(l.length / 6)) === 0; }).slice(0, 6).forEach(function (x) { set.appendChild(x.querySelector('img').cloneNode()); });
      f.classList.add('with-art'); fitText(f.body, 24, 33); }
    for (var i = 0; i < n; i++) {
      var take = Math.ceil((items.length - at) / (n - i));
      var s = slide('signs', u.h2, lesson.title); alone(s);
      var ul = s.body.appendChild(el('ul', 'signs n' + take));
      items.slice(at, at + take).forEach(function (x) { x.appendChild(el('i', 'ask', '?')); ul.appendChild(x); });
      at += take; s.count = 1;
      if (fitText(s.body, 14, 24) < 18) { ul.classList.add('long'); fitText(s.body, 12, 24); }
    }
  }
  function police(u) {
    var items = Array.prototype.slice.call(u.blocks[0].children), at = 0;
    while (at < items.length) {
      var s = slide('police-s', u.h2, lesson.title);
      var ul = s.body.appendChild(el('ul', 'police'));
      items.slice(at, at + 4).forEach(function (x) { ul.appendChild(x); });
      at += 4;
    }
  }
  function remember(u) {
    var s = slide('remember-s', u.blocks[0].querySelector('.kicker').textContent, lesson.title); alone(s);
    s.body.appendChild(u.blocks[0].querySelector('ul'));
    s.appendChild(drawing('sl-remember', 'art'));
    fitText(s.body, 20, 30);
  }
  function quiz(u) {
    var list = Array.prototype.slice.call(u.blocks[0].children);
    list.forEach(function (q, i) {
      var s = slide('quiz-s'); alone(s);
      var p = s.appendChild(el('aside', 'q-side', '<p></p><b>' + (i + 1) + '</b><span>/ ' + list.length + '</span>'));
      p.querySelector('p').textContent = d.quiz;
      p.appendChild(drawing('sl-quiz', 'q-art'));
      s.body = s.appendChild(el('div', 's-body'));
      s.body.appendChild(el('ol', 'questions')).appendChild(q);
      s.count = q.querySelector('details') ? 1 : 0;
      fitText(s.body, 20, 30);
    });
  }

  /* ── Animation steps: every movement in the figure shares one clock. The step being shown
     plays round and round, with its line lit, until the presenter moves on. ── */
  var anims = [], windows = [];
  function readAnim(s) {
    anims = all(s, '.an').reduce(function (l, f) { return l.concat(f.getAnimations({ subtree: true })); }, []).filter(function (x) { return x.effect.getTiming().iterations === Infinity; });
    windows = [];
    all(s, '.an-steps li').forEach(function (li) {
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
  function playFrom(t) { anims.forEach(function (a) { a.currentTime = t; a.play(); }); }
  function watch() {
    var w = windows[step], a = anims[0];
    if (w && a && (a.currentTime >= w[1] || a.currentTime < w[0] - 50)) playFrom(w[0]);
    requestAnimationFrame(watch);
  }

  /* ── Showing ──────────────────────────────────────────────────────────── */
  var at = 0, step = 0, count, topics, other;
  function show(n, back) {
    at = Math.max(0, Math.min(slides.length - 1, n));
    var s = slides[at];
    alone(s);
    s.classList.toggle('from-left', !!back);
    anims = []; windows = [];
    if (s.kind === 'anim') readAnim(s);
    step = back ? s.count : 0;
    paint();
    history.replaceState(null, '', '#' + (at + 1));
    var sec = 0;
    sections.forEach(function (x, i) { if (x.at <= at) sec = i; });
    topics.value = sec;
    count.textContent = (at + 1) + ' / ' + slides.length;
    other.href = d.other + '#sec-' + sec;
  }
  function paint() {
    var s = slides[at];
    if (windows.length) playFrom(windows[step][0]);
    if (s.kind === 'signs') all(s, 'li').forEach(function (li) { li.classList.toggle('told', step === 1); });
    if (s.kind === 'quiz-s' && s.count) {
      var letter = s.querySelector('details p').textContent.split('.')[0];
      all(s, '.opts li').forEach(function (li) { li.classList.toggle('right', step === 1 && li.querySelector('.l').textContent === letter); });
    }
  }
  function next() { if (step < slides[at].count) { step++; paint(); } else if (at < slides.length - 1) show(at + 1); }
  function back() { if (step > 0) { step--; paint(); } else if (at > 0) show(at - 1, true); }
  function full() { if (document.fullscreenElement) document.exitFullscreen(); else document.documentElement.requestFullscreen(); }
  function fit() { stage.style.transform = 'translate(-50%,-50%) scale(' + Math.min(window.innerWidth / 1280, window.innerHeight / 720) + ')'; }

  function controls() {
    var bar = el('nav', 'bar'), pick = el('select');
    function button(label, name, fn) {
      var b = el('button', '', label); b.type = 'button'; b.setAttribute('aria-label', name);
      b.addEventListener('click', function () { b.blur(); fn(); });
      bar.appendChild(b);
    }
    button('←', '←', back);
    count = bar.appendChild(el('span', 'count'));
    button('→', '→', next);
    sections.forEach(function (sec, i) { var o = el('option'); o.value = i; o.textContent = (sec.no ? sec.no + '  ' : '') + sec.name; pick.appendChild(o); });
    pick.setAttribute('aria-label', d.slides);
    pick.addEventListener('change', function () { pick.blur(); show(sections[+pick.value].at); });
    bar.appendChild(pick);
    topics = pick;
    if (document.documentElement.requestFullscreen) button(d.full, d.full, full);
    other = bar.appendChild(el('a', '', d.otherName));
    body.appendChild(bar);
    var x = stage.appendChild(el('a', 'exit', '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>'));
    x.href = d.exitTo; x.title = d.exit; x.setAttribute('aria-label', d.exit);
    var idle;
    function wake() { body.classList.remove('idle'); clearTimeout(idle); idle = setTimeout(function () { body.classList.add('idle'); }, 3000); }
    ['mousemove', 'pointerdown', 'keydown'].forEach(function (e) { document.addEventListener(e, wake); });
    wake();
  }

  function start() {
    var asked = location.hash;
    build(); controls(); fit();
    var m = /^#sec-(\d+)$/.exec(asked);
    show(m ? (sections[+m[1]] || sections[0]).at : (parseInt(asked.slice(1), 10) || 1) - 1);
    document.documentElement.classList.remove('placing');
    body.classList.add('ready');
    watch();
  }

  window.addEventListener('resize', fit);
  document.addEventListener('keydown', function (e) {
    if (e.target.tagName === 'SELECT' || e.ctrlKey || e.metaKey || e.altKey || !count) return;
    if (['ArrowRight', 'ArrowDown', 'PageDown', ' ', 'Enter'].indexOf(e.key) !== -1) { if (e.target.tagName === 'BUTTON' || e.target.tagName === 'A') return; e.preventDefault(); next(); }
    else if (['ArrowLeft', 'ArrowUp', 'PageUp', 'Backspace'].indexOf(e.key) !== -1) { e.preventDefault(); back(); }
    else if (e.key === 'Home') show(0);
    else if (e.key === 'End') show(slides.length - 1);
    else if (e.key === 'f') full();
    else if (e.key === 'Escape' && !document.fullscreenElement) location.href = d.exitTo;
  });
  stage.addEventListener('click', function (e) {
    if (e.target.closest('.exit')) return;
    var li = e.target.closest('.slide.signs li');            // a click on one sign tells its name only
    if (li && !li.classList.contains('told')) { li.classList.add('told'); return; }
    if (e.clientX < window.innerWidth / 4) back(); else next();
  });
  if (document.fonts && document.fonts.load) Promise.all([document.fonts.load('400 28px Guide', 'ሀAa'), document.fonts.load('700 28px Guide', 'ሀAa')]).then(start, start);
  else start();
  window.deck = { slides: slides, show: show };
})();
