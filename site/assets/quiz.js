/* Checking answers: on the course practice pages, and the two quiz pages. */
(function () {
  'use strict';

  /* Practice pages: the first click on an option marks it, and shows the right one. Order is never changed. */
  var picked = {};
  function show(q, choice) {
    var a = +q.getAttribute('data-a');
    q.querySelectorAll('.opts li').forEach(function (li, i) {
      li.classList.toggle('right', i === a);
      li.classList.toggle('wrong', i === choice && i !== a);
      li.setAttribute('aria-disabled', 'true');
    });
    q.classList.add('done');
    var note = q.querySelector('.q-note');
    if (note) note.hidden = false;
    var body = q.closest('.pg-body');              // the page grows if the note does not fit
    if (body && body.scrollHeight > body.clientHeight + 1) body.parentNode.classList.add('tall');
  }
  function ready() {                               // also after reader.js lays the pages out again
    document.querySelectorAll('.q[data-a]').forEach(function (q) {
      q.querySelectorAll('.opts li').forEach(function (li) { li.tabIndex = 0; li.setAttribute('role', 'button'); });
      var c = picked[q.getAttribute('data-q')];
      if (c != null) show(q, c);
    });
  }
  function choose(e) {
    var li = e.target.closest && e.target.closest('.q[data-a] .opts li');
    if (!li) return;
    var q = li.closest('.q'), id = q.getAttribute('data-q');
    if (picked[id] != null) return;
    picked[id] = Array.prototype.indexOf.call(li.parentNode.children, li);
    show(q, picked[id]);
  }
  document.addEventListener('click', choose);
  document.addEventListener('keydown', function (e) {
    if ((e.key === 'Enter' || e.key === ' ') && e.target.closest && e.target.closest('.q[data-a] .opts li')) { e.preventDefault(); choose(e); }
  });
  document.addEventListener('paged', ready);
  ready();

  /* Quiz pages */
  var source = document.getElementById('quiz-data');
  if (!source) return;
  var D = JSON.parse(source.textContent), W = D.words, box = document.getElementById('quiz');
  var list, at, score, missed, started, clock;

  function shuffle(a) {
    for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), x = a[i]; a[i] = a[j]; a[j] = x; }
    return a;
  }
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function time() {
    var s = Math.floor((Date.now() - started) / 1000), h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60;
    return (h ? h + ':' : '') + (m < 10 ? '0' : '') + m + ':' + (s % 60 < 10 ? '0' : '') + s % 60;
  }

  /* One question as shown: {q, img, opts: [text], right: index, note} with the choices in a new order. */
  function ask(item) {
    if (D.kind === 'signs') {
      var seen = [item.t];
      var others = shuffle(D.pool.filter(function (s) { return s.g === item.g && s.i !== item.i; })).filter(function (s) {
        if (seen.indexOf(s.t) !== -1) return false;
        seen.push(s.t); return true;
      }).slice(0, 3);
      var texts = shuffle([item.t].concat(others.map(function (s) { return s.t; })));
      return { q: W.sq_q, img: D.img + item.i, opts: texts, right: texts.indexOf(item.t) };
    }
    // plain choices are shuffled; "all of these", "no answer" and "A and B" stay at the bottom
    var plain = [], last = [];
    item.o.forEach(function (o, i) { (o.p || o.r ? last : plain).push(i); });
    var order = shuffle(plain).concat(last);
    var opts = order.map(function (i) {
      var o = item.o[i];
      if (!o.r) return o.t;
      var letters = o.r.map(function (k) { return order.indexOf(k); }).sort().map(function (k) { return D.letters[k]; });
      return letters[0] + ' ' + W.and_ + ' ' + letters[1];
    });
    return { q: item.q, opts: opts, right: order.indexOf(item.a), note: item.n };
  }

  function start(items) {
    list = items; at = 0; score = 0; missed = []; started = Date.now();
    clearInterval(clock);
    clock = setInterval(function () { var t = box.querySelector('.qz-time b'); if (t) t.textContent = time(); }, 1000);
    question();
  }
  function fresh() { start(shuffle(D.pool.slice()).slice(0, D.size)); }

  function stat(cls, label, value) {
    var s = el('span', cls, label + ' ');
    s.appendChild(el('b', null, value));
    return s;
  }

  function question() {
    var item = list[at], x = ask(item);
    box.textContent = '';
    var bar = el('div', 'qz-bar');
    bar.appendChild(stat('qz-no', '#', (at + 1) + ' / ' + list.length));
    bar.appendChild(stat('qz-score', W.score, score + ' / ' + at));
    bar.appendChild(stat('qz-time', W.time, time()));
    box.appendChild(bar);
    if (x.img) { var img = el('img', 'qz-sign'); img.src = x.img; img.alt = W.sign; box.appendChild(img); }
    box.appendChild(el('p', 'qz-stem', x.q));
    var ol = el('ol', 'qz-opts'), done = false;
    var note = x.note && el('p', 'q-note', x.note);
    var next = el('button', 'qz-next', at + 1 < list.length ? W.next_q : W.finish);
    next.type = 'button'; next.hidden = true;
    next.onclick = function () { at++; if (at < list.length) question(); else end(); window.scrollTo(0, 0); };
    var buttons = x.opts.map(function (text, i) {
      var li = el('li'), b = el('button');
      b.type = 'button';
      b.appendChild(el('span', 'l', D.letters[i]));
      b.appendChild(el('span', null, text));
      b.onclick = function () {
        if (done) return;
        done = true;
        if (i === x.right) score++; else { missed.push(item); b.classList.add('wrong'); }
        buttons[x.right].classList.add('right');
        buttons.forEach(function (o) { o.setAttribute('aria-disabled', 'true'); });
        box.querySelector('.qz-score b').textContent = score + ' / ' + (at + 1);
        if (note) note.hidden = false;
        next.hidden = false;
        next.focus();
      };
      li.appendChild(b); ol.appendChild(li);
      return b;
    });
    box.appendChild(ol);
    if (note) { note.hidden = true; box.appendChild(note); }
    box.appendChild(next);
  }

  function end() {
    clearInterval(clock);
    var took = time(), wrong = missed.slice();
    box.textContent = '';
    box.appendChild(el('p', 'qz-label', W.result));
    box.appendChild(el('p', 'qz-result', score + ' / ' + list.length));
    box.appendChild(el('p', 'qz-label', Math.round(score / list.length * 100) + '% · ' + W.time + ' ' + took));
    var again = el('button', 'qz-next', W.again);
    again.type = 'button'; again.onclick = fresh;
    box.appendChild(again);
    if (wrong.length) {
      var retry = el('button', 'qz-next alt', W.missed + ' (' + wrong.length + ')');
      retry.type = 'button'; retry.onclick = function () { start(shuffle(wrong)); };
      box.appendChild(retry);
    }
  }
  fresh();
})();
