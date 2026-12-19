#!/usr/bin/env python3
"""Build the static study-guide site.

    python3 build.py            → site/  (publish build: review notes hidden)
    python3 build.py --draft    → site/  (shows "needs checking" notes)

Inputs:  content/am/**.md, content/am/law/signs.txt, questions/am/*.txt, static/
Output:  site/  (plain HTML + CSS + images; deploy this folder)
Only the Python standard library is used.
"""
import html, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / 'site'
DRAFT = '--draft' in sys.argv
LANG = 'am'

SITE_TITLE = 'የመንጃ ፈቃድ መማሪያ'
SITE_TITLE_EN = 'Driving License Study Guide'

# ── Structure ────────────────────────────────────────────────────────────────
# (part key, Amharic title, English title, [(section id, slug, Amharic, English)])
PARTS = [
    ('law', 'የማሽከርከር ህግ', 'Traffic law', [
        ('1.1', 'signs', 'የመንገድ ዳር ምልክቶች', 'Road signs'),
        ('1.2', 'markings', 'የመንገድ ላይ መስመሮችና ቅቦች', 'Road markings'),
        ('1.3', 'traffic-lights', 'የትራፊክ መብራት', 'Traffic lights'),
        ('1.4', 'police-signals', 'የትራፊክ ፖሊስ የእጅ ምልክቶች', 'Police hand signals'),
        ('1.5', 'speed-limits', 'የፍጥነት ወሰን ገደብ', 'Speed limits'),
        ('1.6', 'road-conduct', 'የመንገድ ስነ-ስርዓት', 'Rules of the road'),
        ('1.7', 'fines', 'የጥፋት ዝርዝርና የገንዘብ ቅጣት', 'Offences and fines'),
    ]),
    ('behavior', 'የማሽከርከር ስነ-ባህሪ', 'Driving behavior', [
        ('2.1', 'basics', 'መሰረታዊ ሃሳቦች', 'Basic concepts'),
        ('2.2', 'factors', 'የማሽከርከር ስነ-ባህሪ ጉዳዮች', 'Behavior factors'),
        ('2.3', 'ethics', 'ሙያዊ ስነ-ምግባር', 'Professional ethics'),
        ('2.4', 'alcohol', 'አልኮልና ማሽከርከር', 'Alcohol and driving'),
        ('2.5', 'aggressive', 'ሞገደኝነት', 'Aggressive driving'),
        ('2.6', 'motivation', 'የባህሪ ዘርፎችና ተነሳሽነት', 'Behavior types and motivation'),
        ('2.7', 'defensive', 'በመከላከል ላይ የተመሰረተ አነዳድ', 'Defensive driving'),
    ]),
    ('technical', 'ቴክኒክ', 'Vehicle technical', [
        ('3.1', 'engine', 'ሞተር', 'Engine'),
        ('3.2', 'engine-systems', 'የሞተር ሀይል አጋዥ ክፍሎች', 'Fuel, cooling, lubrication'),
        ('3.3', 'electrical', 'የኤሌክትሪክ ክፍሎች', 'Electrical system'),
        ('3.4', 'transmission', 'የሀይል አስተላላፊ ክፍሎች', 'Power transmission'),
        ('3.5', 'chassis', 'ሻንሲ', 'Chassis'),
        ('3.6', 'body', 'የተሽከርካሪ አካል', 'Body'),
    ]),
]
PART_NO = {'law': '1', 'behavior': '2', 'technical': '3'}
LETTERS = 'ሀለሐመ'

def esc(s): return html.escape(s, quote=True)

def section_file(part, sid, slug):
    return ROOT / 'content' / LANG / part / f'{sid}-{slug}.md'

def section_url(part, sid, slug): return f'{part}/{sid}-{slug}.html'

def all_sections():
    for part, *_ , secs in PARTS:
        for sid, slug, am, en in secs:
            yield part, sid, slug, am, en

def built_sections():
    return [s for s in all_sections() if section_file(s[0], s[1], s[2]).exists()]

# ── Inline + block markup ────────────────────────────────────────────────────
def inline(s):
    s = esc(s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2">\1</a>', s)
    return s

def heading_parts(text):
    am, _, en = text.partition(' | ')
    return am.strip(), en.strip()

def slugify(text, used):
    base = re.sub(r'[^\w]+', '-', text.lower()).strip('-') or 'sec'
    slug, i = base, 2
    while slug in used: slug, i = f'{base}-{i}', i + 1
    used.add(slug); return slug

def render_blocks(text, ctx):
    """Tiny Markdown subset: ## / ###, paragraphs, - and 1. lists, ::signs, ::: summary."""
    out, toc, used = [], [], set()
    lines = text.split('\n')
    i = 0
    def take_list(prefix_re):
        nonlocal i
        items = []
        while i < len(lines) and re.match(prefix_re, lines[i]):
            items.append(re.sub(prefix_re, '', lines[i], count=1)); i += 1
        return items
    while i < len(lines):
        ln = lines[i]
        if not ln.strip(): i += 1; continue
        if ln.startswith('::: summary'):
            body = []; i += 1
            while i < len(lines) and lines[i].strip() != ':::': body.append(lines[i]); i += 1
            i += 1
            inner, _ = render_blocks('\n'.join(body), ctx)
            out.append(f'<aside class="summary"><h2>ዋና ዋና ነጥቦች <span class="en" lang="en">Key points</span></h2>{inner}</aside>')
            continue
        m = re.match(r'::signs (\w+)', ln)
        if m: out.append(render_signs(m.group(1), ctx)); i += 1; continue
        m = re.match(r'(#{2,3}) (.+)', ln)
        if m:
            level = len(m.group(1)); am, en = heading_parts(m.group(2))
            hid = slugify(en or am, used)
            if level == 2: toc.append((hid, am, en))
            en_html = f' <span class="en" lang="en">{esc(en)}</span>' if en else ''
            out.append(f'<h{level} id="{hid}">{inline(am)}{en_html}</h{level}>'); i += 1; continue
        if re.match(r'- ', ln):
            out.append('<ul>' + ''.join(f'<li>{inline(x)}</li>' for x in take_list(r'- ')) + '</ul>'); continue
        if re.match(r'\d+\. ', ln):
            out.append('<ol>' + ''.join(f'<li>{inline(x)}</li>' for x in take_list(r'\d+\. ')) + '</ol>'); continue
        para = []
        while i < len(lines) and lines[i].strip() and not re.match(r'(#{2,3} |- |\d+\. |::)', lines[i]):
            para.append(lines[i].strip()); i += 1
        out.append(f'<p>{inline(" ".join(para))}</p>')
    return '\n'.join(out), toc

def check_note(note):
    if not DRAFT or not note: return ''
    return f'<p class="check" lang="am">ማረጋገጥ ያስፈልጋል፦ {esc(note)}</p>'

# ── Road signs ───────────────────────────────────────────────────────────────
_signs = None
def load_signs():
    global _signs
    if _signs is None:
        _signs, cat = {}, None
        for ln in (ROOT / 'content' / LANG / 'law' / 'signs.txt').read_text().splitlines():
            if not ln.strip() or ln.startswith('#'): continue
            m = re.match(r'\[(\w+)\]', ln)
            if m: cat = m.group(1); _signs[cat] = []; continue
            cols = [c.strip() for c in ln.split(' | ')]
            num, img, desc = cols[0], cols[1], cols[2] if len(cols) > 2 else ''
            note = cols[3][1:].strip() if len(cols) > 3 and cols[3].startswith('?') else ''
            _signs[cat].append((num, img, desc, note))
    return _signs

def render_signs(cat, ctx):
    items = []
    for num, img, desc, note in load_signs()[cat]:
        alt = desc or f'ምልክት {num}'
        items.append(
            f'<li><img src="{ctx["up"]}assets/img/signs/{esc(img)}" alt="{esc(alt)}" loading="lazy" width="96" height="96">'
            f'<div><span class="num">{esc(num)}</span>{inline(desc) or "<span class=muted>—</span>"}{check_note(note)}</div></li>')
    return f'<ul class="signs">{"".join(items)}</ul>'

# ── Questions ────────────────────────────────────────────────────────────────
def load_questions(part):
    f = ROOT / 'questions' / LANG / f'{part}.txt'
    secs, cur, q = {}, None, None
    if not f.exists(): return secs
    def flush():
        nonlocal q
        if q: secs[cur].append(q); q = None
    for ln in f.read_text().splitlines() + ['']:
        if ln.startswith('#') and not ln.startswith('## '): continue
        if ln.startswith('## '): flush(); cur = ln[3:].strip(); secs[cur] = []; continue
        if ln.startswith('? '): flush(); q = {'q': ln[2:].strip(), 'opts': [], 'ans': None}; continue
        if q is None: continue
        if ln.startswith('- '): q['opts'].append(ln[2:].strip())
        elif ln.startswith('= '): q['ans'] = ln[2:].strip()
        elif not ln.strip(): flush()
    return secs

def render_question(n, q):
    opts = q['opts']
    if len(opts) == 2 and opts[0] == 'እውነት':
        body = f'<p class="tf">ሀ. {esc(opts[0])} <span class="sep">/</span> ለ. {esc(opts[1])}</p>'
    elif opts:
        body = '<ol class="opts">' + ''.join(f'<li><span class="l">{LETTERS[k]}.</span> {inline(o)}</li>' for k, o in enumerate(opts)) + '</ol>'
    else: body = ''
    ans = ''
    if q['ans'] and q['ans'] in LETTERS:
        k = LETTERS.index(q['ans'])
        txt = opts[k] if k < len(opts) else ''
        ans = f'<details><summary>መልስ</summary><p>{q["ans"]}. {inline(txt)}</p></details>'
    return f'<li class="q" value="{n}"><p class="stem">{inline(q["q"])}</p>{body}{ans}</li>'

# ── Page shell ───────────────────────────────────────────────────────────────
def page(title, body, depth, current=''):
    up = '../' * depth
    nav = ''.join(
        f'<a href="{up}index.html#part-{k}"{" aria-current=page" if current == k else ""}>{esc(am)}</a>'
        for k, am, en, _ in PARTS)
    nav += f'<a href="{up}questions/index.html"{" aria-current=page" if current == "questions" else ""}>ጥያቄዎች</a>'
    draft = '<div class="draft">ረቂቅ · draft build</div>' if DRAFT else ''
    return f'''<!doctype html>
<html lang="am">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · {SITE_TITLE}</title>
<link rel="stylesheet" href="{up}assets/style.css">
</head>
<body>
{draft}<header class="top">
  <a class="brand" href="{up}index.html">{SITE_TITLE}</a>
  <nav>{nav}</nav>
</header>
<main>
{body}
</main>
<footer class="foot">
  <p>{SITE_TITLE} <span class="en" lang="en">{SITE_TITLE_EN}</span></p>
  <p>ህጎችና ቅጣቶች ሊለወጡ ስለሚችሉ ወቅታዊ መረጃ ያረጋግጡ።</p>
</footer>
</body>
</html>
'''

def eyebrow(part):
    _, am, en, _ = next(p for p in PARTS if p[0] == part)
    return f'<p class="eyebrow">ክፍል {PART_NO[part]} · {esc(am)} <span class="en" lang="en">Part {PART_NO[part]} · {esc(en)}</span></p>'

def write(rel, content):
    p = OUT / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(content)

# ── Builders ─────────────────────────────────────────────────────────────────
def build_section(part, sid, slug, am, en, prev, nxt):
    raw = section_file(part, sid, slug).read_text()
    meta, body = {}, raw
    if raw.startswith('---'):
        head, body = raw[3:].split('\n---', 1)
        meta = dict(l.split(':', 1) for l in head.strip().splitlines())
        meta = {k.strip(): v.strip() for k, v in meta.items()}
    ctx = {'up': '../'}
    content, toc = render_blocks(body, ctx)
    toc_html = ''
    if len(toc) > 1:
        toc_html = '<nav class="toc" aria-label="በዚህ ገጽ"><ol>' + ''.join(
            f'<li><a href="#{h}">{inline(a)}</a></li>' for h, a, e in toc) + '</ol></nav>'
    qs = load_questions(part).get(sid, [])
    qlink = (f'<p class="qlink"><a href="../questions/{part}.html#q-{sid.replace(".", "-")}">'
             f'ለዚህ ክፍል የተዘጋጁ ጥያቄዎች ({len(qs)}) →</a></p>') if qs else ''
    def pn(s, cls, label):
        if not s: return '<span></span>'
        return f'<a class="{cls}" href="../{section_url(s[0], s[1], s[2])}"><small>{label}</small>{s[1]} {esc(s[3])}</a>'
    pager = f'<nav class="pager">{pn(prev, "prev", "← ቀዳሚ")}{pn(nxt, "next", "ቀጣይ →")}</nav>'
    src = f'<p class="source">ምንጭ፦ {esc(meta["source"])}</p>' if DRAFT and meta.get('source') else ''
    body_html = (f'<article class="section">{eyebrow(part)}'
                 f'<h1><span class="secno">{sid}</span> {esc(am)} <span class="en" lang="en">{esc(en)}</span></h1>'
                 f'{toc_html}{content}{qlink}{src}{pager}</article>')
    write(section_url(part, sid, slug), page(f'{sid} {am}', body_html, 1, part))

def build_index():
    built = {s[1] for s in built_sections()}
    parts_html = []
    for k, am, en, secs in PARTS:
        rows = []
        for sid, slug, sam, sen in secs:
            label = f'<span class="secno">{sid}</span> {esc(sam)} <span class="en" lang="en">{esc(sen)}</span>'
            if sid in built: rows.append(f'<li><a href="{section_url(k, sid, slug)}">{label}</a></li>')
            else: rows.append(f'<li class="soon">{label} <small>በቅርቡ</small></li>')
        parts_html.append(f'<section id="part-{k}" class="part"><h2><span class="partno">ክፍል {PART_NO[k]}</span> {esc(am)} '
                          f'<span class="en" lang="en">{esc(en)}</span></h2><ol class="contents">{"".join(rows)}</ol></section>')
    body = (f'<div class="intro"><h1>{SITE_TITLE}</h1><p class="en lead" lang="en">{SITE_TITLE_EN}</p>'
            '<p>ለመንጃ ፈቃድ ፈተና የሚያስፈልጉ የማሽከርከር ህግ፣ የማሽከርከር ስነ-ባህሪ እና የተሽከርካሪ ቴክኒክ ትምህርቶች በአንድ ቦታ።'
            ' እያንዳንዱን ክፍል ካነበቡ በኋላ <a href="questions/index.html">የልምምድ ጥያቄዎችን</a> ይሞክሩ።</p></div>'
            + ''.join(parts_html))
    write('index.html', page('ማውጫ', body, 0))

def build_questions():
    cards = []
    for k, am, en, secs in PARTS:
        data = load_questions(k)
        total = sum(len(v) for v in data.values())
        if not total:
            cards.append(f'<li class="soon">ክፍል {PART_NO[k]} · {esc(am)} <span class="en" lang="en">{esc(en)}</span> <small>በቅርቡ</small></li>'); continue
        cards.append(f'<li><a href="{k}.html">ክፍል {PART_NO[k]} · {esc(am)} <span class="en" lang="en">{esc(en)}</span></a> <small>{total} ጥያቄዎች</small></li>')
        groups = []
        for sid, slug, sam, sen in secs:
            qs = data.get(sid)
            if not qs: continue
            items = ''.join(render_question(n + 1, q) for n, q in enumerate(qs))
            groups.append(f'<section id="q-{sid.replace(".", "-")}"><h2><span class="secno">{sid}</span> {esc(sam)} '
                          f'<span class="en" lang="en">{esc(sen)}</span></h2>'
                          f'<p class="back"><a href="../{section_url(k, sid, slug)}">← ትምህርቱን ያንብቡ</a></p>'
                          f'<ol class="questions">{items}</ol></section>')
        body = (f'<article>{eyebrow(k)}<h1>የልምምድ ጥያቄዎች <span class="en" lang="en">Practice questions</span></h1>'
                f'{"".join(groups)}</article>')
        write(f'questions/{k}.html', page(f'ጥያቄዎች · {am}', body, 1, 'questions'))
    note = ('<p class="note">መልሶች የተካተቱት በምንጩ ውስጥ ያሉት ብቻ ናቸው። '
            'ተጨማሪ ጥያቄዎችና መልሶች በቅርቡ ይጨመራሉ።</p>')
    body = (f'<article><h1>የልምምድ ጥያቄዎች <span class="en" lang="en">Practice questions</span></h1>{note}'
            f'<ul class="contents plain">{"".join(cards)}</ul></article>')
    write('questions/index.html', page('የልምምድ ጥያቄዎች', body, 1, 'questions'))

def main():
    if OUT.exists(): shutil.rmtree(OUT)
    shutil.copytree(ROOT / 'static', OUT / 'assets')
    secs = built_sections()
    for i, s in enumerate(secs):
        build_section(*s, secs[i - 1] if i else None, secs[i + 1] if i + 1 < len(secs) else None)
    build_index(); build_questions()
    n = sum(1 for _ in OUT.rglob('*.html'))
    print(f'built {n} pages → {OUT}{"  (draft)" if DRAFT else ""}')

if __name__ == '__main__':
    main()
