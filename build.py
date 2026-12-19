#!/usr/bin/env python3
"""Build the static study-guide site (Amharic + English).

    python3 build.py            → site/  (publish build: review notes hidden)
    python3 build.py --draft    → site/  (shows "needs checking" notes)

Inputs:  content/<lang>/**.md, content/<lang>/law/signs.txt, questions/<lang>/*.txt, static/
Output:  site/      Amharic (default language)
         site/en/   English
         site/assets/  shared CSS, JS, fonts, images
Lesson and practice pages are laid out as A4 sheets by assets/reader.js
(without JavaScript they fall back to one long sheet).
Only the Python standard library is used.
"""
import html, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / 'site'
DRAFT = '--draft' in sys.argv

LANGS = ['am', 'en']           # first = default language, served at the site root
PREFIX = {'am': '', 'en': 'en/'}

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

# One line per lesson for the home page cards: (Amharic, English)
BLURBS = {
    '1.1': ('የሚያስጠነቅቁ፣ የሚቆጣጠሩ እና መረጃ ሰጪ የመንገድ ዳር ምልክቶች በምስል።', 'Warning, regulatory and informative signs, with pictures.'),
    '1.2': ('በመንገድ ላይ የሚሰመሩ መስመሮችና ቅቦች።', 'Lines and markings painted on the road.'),
    '1.3': ('የትራፊክ መብራቶችና ትርጉማቸው።', 'Traffic lights and what each one means.'),
    '1.4': ('የትራፊክ ፖሊስ የእጅ ምልክቶች።', "The traffic police officer's hand signals."),
    '1.5': ('በከተማ ውስጥና ከከተማ ውጪ የተፈቀደ ፍጥነት።', 'Speed limits in and outside towns, by vehicle type.'),
    '1.6': ('መቆም፣ መታጠፍ፣ መጎተትና ሌሎች የመንገድ ህጎች።', 'Stopping, turning, towing and other rules of the road.'),
    '1.7': ('የጥፋቶች ዝርዝርና የገንዘብ ቅጣቶች።', 'The list of offences and their fines.'),
    '2.1': ('ባህሪ፣ ስነ-ባህሪና የማሽከርከር ስነ-ባህሪ።', 'Behavior, psychology and driving behavior.'),
    '2.2': ('ዝግጁነት፣ መነቃቃትና መረጃ የመሰብሰብ ሂደት።', 'Readiness, motivation and how drivers take in information.'),
    '2.3': ('የአሽከርካሪ ሙያዊ ስነ-ምግባርና የማሽከርከር መርሆች።', 'Professional ethics and driving principles.'),
    '2.4': ('አልኮል በአሽከርካሪ ላይ የሚያደርሰው ተጽዕኖና ህጉ።', 'How alcohol affects drivers, and the law.'),
    '2.5': ('ሞገደኛ አሽከርካሪዎችና ሲያጋጥሙን ምን ማድረግ እንዳለብን።', 'Aggressive drivers and how to deal with them.'),
    '2.6': ('የባህሪ ዘርፎች፣ ኃላፊነት፣ ደህንነትና ብቃት።', 'Types of behavior: responsibility, safety and competence.'),
    '2.7': ('በመከላከል ላይ የተመሰረተ አነዳድና የአደጋ መንስኤዎች።', 'Defensive driving and the causes of accidents.'),
    '3.1': ('የሞተር ክፍሎች፣ ዓይነቶችና ጥንቃቄ።', 'Engine parts, engine types and engine care.'),
    '3.2': ('የነዳጅ፣ የማቀዝቀዣና የማለስለሻ ክፍሎች።', 'Fuel, cooling and lubrication systems.'),
    '3.3': ('አቀጣጣይ፣ ማስነሻ፣ ባትሪ መሙያና መብራት።', 'Ignition, starting, charging and lighting.'),
    '3.4': ('ክለች፣ ጊር ቦክስ፣ ደፍረንሻልና አክስል።', 'Clutch, gearbox, differential and axles.'),
    '3.5': ('መሪ፣ ፍሬን፣ እስፕሪንግና ጎማ።', 'Steering, brakes, springs and tires.'),
    '3.6': ('የተሽከርካሪ አካልና ጥንቃቄው።', 'The vehicle body and its care.'),
}

# ── Interface text ───────────────────────────────────────────────────────────
T = {
    'am': dict(
        site='የመንጃ ፈቃድ መማሪያ', lang_name='አማርኛ', lang_short='አማ',
        part='ክፍል', lesson='ትምህርት', questions='ጥያቄዎች', practice='የልምምድ ጥያቄዎች', soon='በቅርቡ',
        prev='ቀዳሚ', next='ቀጣይ', back='← ትምህርቱን ያንብቡ', remember='ያስታውሱ', answer='መልስ',
        count='{n} ጥያቄዎች', signs_count='{n} ምልክቶች', contents='ማውጫ', check='ማረጋገጥ ያስፈልጋል', sign='ምልክት',
        source='ምንጭ', true='እውነት', letters='ሀለሐመ', draft='ረቂቅ', menu='ማውጫ',
        all_lessons='← ሁሉም ትምህርቶች', in_lesson='በዚህ ትምህርት', in_part='በዚህ ክፍል', page='ገጽ', of='ከ',
        st_signs='ምልክቶች', st_parts='ርዕሶች', st_q='የልምምድ ጥያቄዎች',
        cover_tip='ገጾቹን ወደ ታች ያንሸራትቱ፣ ወይም ከማውጫው ወደሚፈልጉት ርዕስ ይሂዱ።',
        try_q='ራስዎን ይፈትኑ', try_q_line='የዚህን ትምህርት {n} ጥያቄዎች ይሞክሩ', next_lesson='ቀጣይ ትምህርት',
        hero='ለመንጃ ፈቃድ ፈተና የሚያስፈልጉ የማሽከርከር ህግ፣ የማሽከርከር ስነ-ባህሪ እና የተሽከርካሪ ቴክኒክ ትምህርቶች፣ በምስልና በልምምድ ጥያቄዎች።',
        steps=[('ትምህርቱን ያንብቡ', 'እያንዳንዱ ትምህርት እንደ መማሪያ መጽሐፍ ገጽ በገጽ ተዘጋጅቷል።'),
               ('ዋና ዋና ነጥቦችን ያስታውሱ', 'እያንዳንዱ ትምህርት በአጭር የማስታወሻ ዝርዝር ይጠናቀቃል።'),
               ('ይለማመዱ', 'በልምምድ ጥያቄዎች ራስዎን ይፈትኑ።')],
        q_hero='እያንዳንዱን ትምህርት ካነበቡ በኋላ ራስዎን ይፈትኑ።',
        q_note='መልሶች የተካተቱት በምንጩ ውስጥ ያሉት ብቻ ናቸው። ተጨማሪ ጥያቄዎችና መልሶች በቅርቡ ይጨመራሉ።',
        footer='ህጎችና ቅጣቶች ሊለወጡ ስለሚችሉ ወቅታዊ መረጃ ያረጋግጡ።',
    ),
    'en': dict(
        site='Driving License Study Guide', lang_name='English', lang_short='EN',
        part='Part', lesson='Lesson', questions='Questions', practice='Practice questions', soon='Coming soon',
        prev='Previous', next='Next', back='← Read the lesson', remember='Remember', answer='Answer',
        count='{n} questions', signs_count='{n} signs', contents='Contents', check='Needs checking', sign='Sign',
        source='Source', true='True', letters='ABCD', draft='Draft', menu='Menu',
        all_lessons='← All lessons', in_lesson='In this lesson', in_part='In this part', page='Page', of='of',
        st_signs='signs', st_parts='topics', st_q='practice questions',
        cover_tip='Scroll down through the pages, or jump to a topic from the menu.',
        try_q='Test yourself', try_q_line='Try the {n} questions for this lesson', next_lesson='Next lesson',
        hero='Traffic law, driving behavior and vehicle technical lessons for the driving license exam, with pictures and practice questions.',
        steps=[('Read the lesson', 'Each lesson is laid out page by page, like a printed workbook.'),
               ('Remember the key points', 'Every lesson ends with a short list to remember.'),
               ('Practice', 'Test yourself with the practice questions.')],
        q_hero='Test yourself after reading each lesson.',
        q_note='Answers are included only where the original notes give them. More questions and answers will be added.',
        footer='Laws and fines can change. Check for current information.',
    ),
}

def esc(s): return html.escape(s, quote=True)
def title_of(lang, am, en): return am if lang == 'am' else en
def helper_span(lang, en): return f' <span class="en" lang="en">{esc(en)}</span>' if lang == 'am' else ''

def section_file(lang, part, sid, slug): return ROOT / 'content' / lang / part / f'{sid}-{slug}.md'
def section_rel(part, sid, slug): return f'{part}/{sid}-{slug}.html'
def qid(sid): return 'q-' + sid.replace('.', '-')

def all_sections():
    for part, _, _, secs in PARTS:
        for sid, slug, am, en in secs:
            yield part, sid, slug, am, en

def built_sections(lang):
    return [s for s in all_sections() if section_file(lang, s[0], s[1], s[2]).exists()]

def part_of(key): return next(p for p in PARTS if p[0] == key)

# ── Inline + block markup ────────────────────────────────────────────────────
def inline(s):
    s = esc(s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2">\1</a>', s)
    return s

def slugify(text, used):
    base = re.sub(r'[^\w]+', '-', text.lower()).strip('-') or 'sec'
    slug, i = base, 2
    while slug in used: slug, i = f'{base}-{i}', i + 1
    used.add(slug); return slug

def split_rows(lines):
    return [[c.strip() for c in l[2:].split(' | ')] if l.startswith('- ') else [c.strip() for c in l.split(' | ')]
            for l in lines if l.strip()]

def render_blocks(text, ctx):
    """Markdown subset for lessons:
       ## 1. Title | English helper     section heading (number becomes a badge)
       ### ሀ. Title | English helper    sub-heading (letter becomes a circle)
       paragraphs, - lists, 1. lists, ::signs <category>
       ::: groups / ::: facts / ::: remember  blocks (rows: 'title | detail')"""
    lang, t = ctx['lang'], T[ctx['lang']]
    out, toc, used = [], [], set()
    lines = text.split('\n')
    i, first_para = 0, True
    def take(prefix_re):
        nonlocal i
        items = []
        while i < len(lines) and re.match(prefix_re, lines[i]):
            items.append(re.sub(prefix_re, '', lines[i], count=1)); i += 1
        return items
    while i < len(lines):
        ln = lines[i]
        if not ln.strip(): i += 1; continue
        m = re.match(r'::: (\w+)', ln)
        if m:
            kind, body = m.group(1), []; i += 1
            while i < len(lines) and lines[i].strip() != ':::': body.append(lines[i]); i += 1
            i += 1
            rows = split_rows(body)
            if kind == 'groups':
                out.append('<ol class="groups">' + ''.join(
                    f'<li><b>{k + 1}</b><strong>{inline(r[0])}</strong>{"<span>" + inline(r[1]) + "</span>" if len(r) > 1 and r[1] else ""}</li>'
                    for k, r in enumerate(rows)) + '</ol>')
            elif kind == 'facts':
                out.append('<div class="facts">' + ''.join(
                    f'<div class="fact"><span>{inline(r[0])}</span><b>{inline(r[1] if len(r) > 1 else "")}</b></div>' for r in rows) + '</div>')
            elif kind in ('remember', 'summary'):
                items = ''.join(f'<li>{inline(" | ".join(r))}</li>' for r in rows)
                out.append(f'<aside class="remember"><p class="kicker">{t["remember"]}</p><ul>{items}</ul></aside>')
            continue
        m = re.match(r'::signs (\w+)', ln)
        if m: out.append(render_signs(m.group(1), ctx)); i += 1; continue
        m = re.match(r'(#{2,3}) (.+)', ln)
        if m:
            level = len(m.group(1))
            main, _, helper = m.group(2).partition(' | ')
            main, helper = main.strip(), helper.strip()
            mm = re.match(r'^([0-9]+|[ሀለሐመA-D])\.\s+(.*)$', main)
            mark, label = (mm.group(1), mm.group(2)) if mm else ('', main)
            hid = slugify(helper or label, used)
            helper_html = f' <span class="en" lang="en">{esc(helper)}</span>' if helper else ''
            if level == 2:
                toc.append((hid, label))
                badge = f'<span class="badge">{esc(mark)}</span>' if mark else ''
                out.append(f'<h2 class="sec" id="{hid}">{badge}<span>{inline(label)}{helper_html}</span></h2>')
            else:
                letter = f'<span class="letter">{esc(mark)}</span>' if mark else ''
                out.append(f'<h3 class="sub" id="{hid}">{letter}<span>{inline(label)}{helper_html}</span></h3>')
            i += 1; continue
        if re.match(r'- ', ln):
            out.append('<ul class="dots">' + ''.join(f'<li>{inline(x)}</li>' for x in take(r'- ')) + '</ul>'); continue
        if re.match(r'\d+\. ', ln):
            out.append('<ol class="plain">' + ''.join(f'<li>{inline(x)}</li>' for x in take(r'\d+\. ')) + '</ol>'); continue
        para = []
        while i < len(lines) and lines[i].strip() and not re.match(r'(#{2,3} |- |\d+\. |::)', lines[i]):
            para.append(lines[i].strip()); i += 1
        cls = ' class="lede"' if first_para and not out else ''
        first_para = False
        out.append(f'<p{cls}>{inline(" ".join(para))}</p>')
    return '\n'.join(out), toc

def check_note(note, lang):
    if not DRAFT or not note: return ''
    return f'<span class="check">{T[lang]["check"]}: {esc(note)}</span>'

# ── Road signs ───────────────────────────────────────────────────────────────
_signs = {}
def load_signs(lang):
    if lang not in _signs:
        data, cat = {}, None
        f = ROOT / 'content' / lang / 'law' / 'signs.txt'
        for ln in (f.read_text().splitlines() if f.exists() else []):
            if not ln.strip() or ln.startswith('#'): continue
            m = re.match(r'\[(\w+)\]', ln)
            if m: cat = m.group(1); data[cat] = []; continue
            cols = [c.strip() for c in ln.split(' | ')]
            num, img, desc = cols[0], cols[1], cols[2] if len(cols) > 2 else ''
            note = cols[3][1:].strip() if len(cols) > 3 and cols[3].startswith('?') else ''
            data[cat].append((num, img, desc, note))
        _signs[lang] = data
    return _signs[lang]

def render_signs(cat, ctx):
    lang, items = ctx['lang'], []
    for num, img, desc, note in load_signs(lang)[cat]:
        alt = desc or f'{T[lang]["sign"]} {num}'
        text = inline(desc) if desc else '<span class="muted">—</span>'
        items.append(f'<li><span class="num">{esc(num)}</span>'
                     f'<img src="{ctx["up"]}assets/img/signs/{esc(img)}" alt="{esc(alt)}" width="96" height="96">'
                     f'<p>{text}</p>{check_note(note, lang)}</li>')
    return f'<ul class="signs">{"".join(items)}</ul>'

# ── Questions ────────────────────────────────────────────────────────────────
def load_questions(lang, part):
    f = ROOT / 'questions' / lang / f'{part}.txt'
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

def render_question(n, q, lang):
    t, opts = T[lang], q['opts']
    L = t['letters']
    tf = len(opts) == 2 and opts[0] == t['true']
    body = ''
    if opts:
        body = f'<ol class="opts{" tf" if tf else ""}">' + ''.join(
            f'<li><span class="l">{L[k]}</span><span>{inline(o)}</span></li>' for k, o in enumerate(opts)) + '</ol>'
    ans = ''
    if q['ans'] and q['ans'] in L:
        k = L.index(q['ans'])
        txt = opts[k] if k < len(opts) else ''
        ans = f'<details><summary>{t["answer"]}</summary><p>{q["ans"]}. {inline(txt)}</p></details>'
    return f'<li class="q"><span class="qn">{n}</span><div><p class="stem">{inline(q["q"])}</p>{body}</div>{ans}</li>'

# ── Shared pieces ────────────────────────────────────────────────────────────
PAGES = {l: set() for l in LANGS}   # which pages exist per language (for the switcher)

def head_html(lang, title, up):
    return f'''<!doctype html>
<html lang="{lang}" translate="no">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="google" content="notranslate">
<title>{esc(title)}</title>
<link rel="preload" href="{up}assets/fonts/NotoSansEthiopic-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}assets/style.css">
</head>'''

def lang_switch(lang, rel, up):
    out = []
    for other in LANGS:
        if other == lang:
            out.append(f'<span lang="{other}">{T[other]["lang_name"]}</span>')
        else:
            target = rel if rel in PAGES[other] else 'index.html'
            out.append(f'<a href="{up}{PREFIX[other]}{target}" hreflang="{other}" lang="{other}">{T[other]["lang_name"]}</a>')
    return f'<nav class="lang-switch" aria-label="Language">{"".join(out)}</nav>'

def depth_up(lang, rel): return '../' * (PREFIX[lang] + rel).count('/')

def write(lang, rel, content):
    p = OUT / (PREFIX[lang] + rel); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(content)

def reader(lang, up, current_kicker, current_title, toc, part, active_sid=None, practice=None, turn=('', ''), mode='lesson'):
    """Left sidebar used on lesson and practice pages."""
    t = T[lang]
    home = up + PREFIX[lang]
    toc_html = ''.join(
        f'<li><a href="#{h}" data-target="{h}"><span class="n">{k + 1}</span><span>{inline(lbl)}</span><span class="pg"></span></a></li>'
        for k, (h, lbl) in enumerate(toc))
    key, pam, pen, secs = part_of(part)
    built = {s[1] for s in built_sections(lang)}
    rows = []
    for sid, slug, sam, sen in secs:
        name = esc(title_of(lang, sam, sen))
        if mode == 'practice':
            qs = load_questions(lang, part).get(sid)
            if qs: rows.append(f'<li><a href="#{qid(sid)}" data-target="{qid(sid)}"><span class="n">{sid}</span><span>{name}</span><span class="pg"></span></a></li>')
            continue
        if sid in built:
            on = ' class="on"' if sid == active_sid else ''
            rows.append(f'<li><a{on} href="{home}{section_rel(part, sid, slug)}"><span class="n">{sid}</span><span>{name}</span></a></li>')
        else:
            rows.append(f'<li><span class="soon"><span class="n">{sid}</span><span>{name}</span><em>{t["soon"]}</em></span></li>')
    part_title = f'{t["part"]} {PART_NO[part]} · {esc(title_of(lang, pam, pen))}'
    toc_block = f'<p class="r-label">{t["in_lesson"]}</p><ol class="r-list r-toc">{toc_html}</ol>' if toc_html else ''
    part_block = f'<p class="r-label">{part_title}</p><ol class="r-list{" r-toc" if mode == "practice" else ""}">{"".join(rows)}</ol>'
    practice_html = f'<a class="r-practice" href="{practice[0]}"><span>{practice[1]}</span><span>→</span></a>' if practice else ''
    prev, nxt = turn
    turn_html = f'<div class="r-turn">{prev or "<span></span>"}{nxt}</div>' if (prev or nxt) else ''
    return f'''<aside class="reader" aria-label="{t["menu"]}">
  <div class="r-head">
    <a class="r-brand" href="{home}index.html"><i></i><span>{t["site"]}</span></a>
    <div class="r-current"><p class="kicker">{current_kicker}</p><strong>{current_title}</strong></div>
  </div>
  <nav class="r-scroll">{toc_block}{practice_html}{part_block}
    <p class="r-label"><a href="{home}index.html" style="color:inherit;text-decoration:none">{t["all_lessons"]}</a></p>
  </nav>
  <div class="r-foot">
    <div class="r-progress"><i></i></div>
    <div class="r-page">{t["page"]} <b class="r-now">1</b> {t["of"]} <span class="r-total">1</span></div>
    {turn_html}
  </div>
</aside>
<button class="reader-toggle" type="button" aria-label="{t["menu"]}">☰ {t["menu"]}</button>
<div class="scrim"></div>'''

def turn_links(lang, prev, nxt):
    t = T[lang]
    def a(s, cls, label):
        if not s: return ''
        return f'<a class="{cls}" href="../{section_rel(s[0], s[1], s[2])}"><small>{label}</small>{s[1]} {esc(title_of(lang, s[3], s[4]))}</a>'
    return a(prev, 'prev', '← ' + t['prev']), a(nxt, 'next', t['next'] + ' →')

def doc_page(lang, rel, title, sidebar, cover, flow, head, foot):
    up = depth_up(lang, rel)
    t = T[lang]
    draft = ' (draft)' if DRAFT else ''
    return f'''{head_html(lang, f"{title} · {t['site']}", up)}
<body class="reader-layout">
{lang_switch(lang, rel, up)}
{sidebar}
<main class="doc" data-head="{esc(head)}" data-foot="{esc(foot)}" data-site="{esc(t['site'])}">
{cover}
<div class="flow">
{flow}
</div>
</main>
<script src="{up}assets/reader.js" defer></script>
</body>
</html>
'''

# ── Lesson pages ─────────────────────────────────────────────────────────────
def build_section(lang, part, sid, slug, am, en, prev, nxt):
    t = T[lang]
    raw = section_file(lang, part, sid, slug).read_text()
    meta, body = {}, raw
    if raw.startswith('---'):
        head, body = raw[3:].split('\n---', 1)
        meta = {k.strip(): v.strip() for k, v in (l.split(':', 1) for l in head.strip().splitlines())}
    rel = section_rel(part, sid, slug)
    up = depth_up(lang, rel)
    content, toc = render_blocks(body, {'up': up, 'lang': lang})
    key, pam, pen, _ = part_of(part)
    title = title_of(lang, am, en)
    qs = load_questions(lang, part).get(sid, [])
    nsigns = sum(len(load_signs(lang).get(c, [])) for c in re.findall(r'::signs (\w+)', body))

    # cover sheet
    stats = []
    if nsigns: stats.append(f'<div class="stat"><b>{nsigns}</b><span>{t["st_signs"]}</span></div>')
    if toc: stats.append(f'<div class="stat"><b>{len(toc)}</b><span>{t["st_parts"]}</span></div>')
    if qs: stats.append(f'<div class="stat amber"><b>{len(qs)}</b><span>{t["st_q"]}</span></div>')
    inside = ''.join(f'<li><a href="#{h}" data-target="{h}" style="color:inherit;text-decoration:none;display:contents">'
                     f'<span>{inline(lbl)}</span><span class="pg"></span></a></li>' for h, lbl in toc)
    helper = helper_span(lang, en)
    cover = f'''<section class="page cover fixed" id="page-1">
  <div class="band">
    <p class="kicker">{t["part"]} {PART_NO[part]} · {esc(title_of(lang, pam, pen))}</p>
    <div class="bigno">{sid}</div>
    <h1>{esc(title)}{helper}</h1>
    <div class="road"></div>
  </div>
  <div class="lower">
    <h2>{t["in_lesson"]}</h2>
    <ol class="inside">{inside}</ol>
    <div class="stats">{"".join(stats)}</div>
    <p class="tip">{t["cover_tip"]}</p>
  </div>
  <footer class="pg-foot"><span>{t["site"]}</span><span class="no">1</span></footer>
</section>'''

    # closing call to action
    if qs:
        cta = (f'<a class="next-up" href="../questions/{part}.html#{qid(sid)}"><span><small>{t["try_q"]}</small>'
               f'<strong>{t["try_q_line"].format(n=len(qs))}</strong></span><i>→</i></a>')
    elif nxt:
        cta = (f'<a class="next-up" href="../{section_rel(nxt[0], nxt[1], nxt[2])}"><span><small>{t["next_lesson"]}</small>'
               f'<strong>{nxt[1]} {esc(title_of(lang, nxt[3], nxt[4]))}</strong></span><i>→</i></a>')
    else: cta = ''
    src = f'<p class="source">{t["source"]}: {esc(meta["source"])}</p>' if DRAFT and meta.get('source') else ''

    practice = (f'../questions/{part}.html#{qid(sid)}', f'{t["practice"]} ({len(qs)})') if qs else None
    side = reader(lang, up, f'{t["lesson"]} {sid}', esc(title), toc, part, active_sid=sid,
                  practice=practice, turn=turn_links(lang, prev, nxt))
    html_out = doc_page(lang, rel, f'{sid} {title}', side, cover, content + cta + src,
                        head=f'{sid} · {title}', foot=title_of(lang, pam, pen))
    write(lang, rel, html_out)

# ── Practice pages ───────────────────────────────────────────────────────────
def build_questions(lang):
    t = T[lang]
    built = {s[1] for s in built_sections(lang)}
    for k, am, en, secs in PARTS:
        data = load_questions(lang, k)
        if not sum(len(v) for v in data.values()): continue
        rel = f'questions/{k}.html'
        up = depth_up(lang, rel)
        groups, total = [], 0
        for sid, slug, sam, sen in secs:
            qs = data.get(sid)
            if not qs: continue
            total += len(qs)
            items = ''.join(render_question(n + 1, q, lang) for n, q in enumerate(qs))
            back = f'<p class="back"><a href="../{section_rel(k, sid, slug)}">{t["back"]}</a></p>' if sid in built else ''
            groups.append(f'<h2 class="sec" id="{qid(sid)}"><span class="badge" style="width:auto;padding:0 2.5mm">{sid}</span>'
                          f'<span>{esc(title_of(lang, sam, sen))}{helper_span(lang, sen)}</span></h2>{back}'
                          f'<ol class="questions">{items}</ol>')
        part_name = title_of(lang, am, en)
        cover = f'''<section class="page cover fixed" id="page-1">
  <div class="band">
    <p class="kicker">{t["part"]} {PART_NO[k]} · {esc(part_name)}</p>
    <div class="bigno">?</div>
    <h1>{t["practice"]}{helper_span(lang, "Practice questions")}</h1>
    <div class="road"></div>
  </div>
  <div class="lower">
    <h2>{t["in_part"]}</h2>
    <ol class="inside">{"".join(f'<li><a href="#{qid(s)}" data-target="{qid(s)}" style="color:inherit;text-decoration:none;display:contents"><span>{esc(title_of(lang, sa, se))}</span><span class="pg"></span></a></li>' for s, _, sa, se in secs if data.get(s))}</ol>
    <div class="stats"><div class="stat amber"><b>{total}</b><span>{t["st_q"]}</span></div></div>
    <p class="tip">{t["q_note"]}</p>
  </div>
  <footer class="pg-foot"><span>{t["site"]}</span><span class="no">1</span></footer>
</section>'''
        side = reader(lang, up, f'{t["part"]} {PART_NO[k]}', t['practice'], [], k, mode='practice')
        write(lang, rel, doc_page(lang, rel, f'{t["practice"]} · {part_name}', side, cover, ''.join(groups),
                                  head=t['practice'], foot=f'{t["part"]} {PART_NO[k]} · {part_name}'))
    build_home(lang, practice=True)

# ── Home pages ───────────────────────────────────────────────────────────────
def build_home(lang, practice=False):
    t = T[lang]
    rel = 'questions/index.html' if practice else 'index.html'
    up = depth_up(lang, rel)
    home = up + PREFIX[lang]
    built = {s[1] for s in built_sections(lang)}
    parts_html = []
    for k, am, en, secs in PARTS:
        qdata = load_questions(lang, k)
        cards = []
        if practice:
            total = sum(len(v) for v in qdata.values())
            name = esc(title_of(lang, am, en))
            if total:
                cards.append(f'<li><a class="card" href="{k}.html"><span class="sec">{t["part"]} {PART_NO[k]}</span>'
                             f'<strong>{name}</strong><span class="meta"><span class="chip amber">{t["count"].format(n=total)}</span></span></a></li>')
            else:
                cards.append(f'<li><div class="card soon"><span class="badge">{t["soon"]}</span><span class="sec">{t["part"]} {PART_NO[k]}</span>'
                             f'<strong>{name}</strong></div></li>')
        else:
            for sid, slug, sam, sen in secs:
                blurb = esc(BLURBS.get(sid, ('', ''))[0 if lang == 'am' else 1])
                name = esc(title_of(lang, sam, sen))
                if sid in built:
                    raw = section_file(lang, k, sid, slug).read_text()
                    n_signs = sum(len(load_signs(lang).get(c, [])) for c in re.findall(r'::signs (\w+)', raw))
                    n_q = len(qdata.get(sid, []))
                    chips = (f'<span class="chip">{t["signs_count"].format(n=n_signs)}</span>' if n_signs else '') + \
                            (f'<span class="chip amber">{t["count"].format(n=n_q)}</span>' if n_q else '')
                    cards.append(f'<li><a class="card" href="{section_rel(k, sid, slug)}"><span class="sec">{t["lesson"]} {sid}</span>'
                                 f'<strong>{name}</strong><span class="blurb">{blurb}</span><span class="meta">{chips}</span></a></li>')
                else:
                    cards.append(f'<li><div class="card soon"><span class="badge">{t["soon"]}</span><span class="sec">{t["lesson"]} {sid}</span>'
                                 f'<strong>{name}</strong><span class="blurb">{blurb}</span></div></li>')
        if practice:
            parts_html.append(''.join(cards)); continue
        parts_html.append(f'<section id="part-{k}"><div class="part-head"><span class="no">{t["part"]} {PART_NO[k]}</span>'
                          f'<h2>{esc(title_of(lang, am, en))}{helper_span(lang, en)}</h2></div><ul class="cards">{"".join(cards)}</ul></section>')
    if practice:
        hero_title, hero_text = t['practice'] + helper_span(lang, 'Practice questions'), t['q_hero']
        main = f'<ul class="cards" style="margin-top:8px">{"".join(parts_html)}</ul><p class="home-foot">{t["q_note"]}</p>'
        steps = ''
        back = f'<p class="kicker"><a href="{home}index.html" style="color:inherit;text-decoration:none">{t["all_lessons"]}</a></p>'
    else:
        hero_title, hero_text = t['site'] + helper_span(lang, T['en']['site']), t['hero']
        def step(n, a, b):
            inner = f'<b>{n + 1}</b><strong>{a}</strong><span>{b}</span>'
            if n == 2: return f'<li class="go"><a href="questions/index.html">{inner}</a></li>'
            return f'<li>{inner}</li>'
        steps = '<ol class="steps">' + ''.join(step(n, a, b) for n, (a, b) in enumerate(t['steps'])) + '</ol>'
        main = ''.join(parts_html) + f'<p class="home-foot">{t["footer"]}</p>'
        back = f'<p class="kicker">{t["contents"]}</p>'
    body = f'''{head_html(lang, t["practice"] + " · " + t["site"] if practice else t["site"], up)}
<body>
{lang_switch(lang, rel, up)}
<header class="hero"><div class="hero-in">{back}<h1>{hero_title}</h1><p>{hero_text}</p></div><div class="road"></div></header>
<main class="home">{steps if steps else '<div style="height:28px"></div>'}{main}</main>
</body>
</html>
'''
    write(lang, rel, body)

def plan_pages(lang):
    pages = {'index.html', 'questions/index.html'}
    pages |= {section_rel(s[0], s[1], s[2]) for s in built_sections(lang)}
    pages |= {f'questions/{k}.html' for k, *_ in PARTS if load_questions(lang, k)}
    return pages

def main():
    if OUT.exists(): shutil.rmtree(OUT)
    shutil.copytree(ROOT / 'static', OUT / 'assets')
    for lang in LANGS: PAGES[lang] = plan_pages(lang)
    for lang in LANGS:
        secs = built_sections(lang)
        for i, s in enumerate(secs):
            build_section(lang, *s, secs[i - 1] if i else None, secs[i + 1] if i + 1 < len(secs) else None)
        build_home(lang); build_questions(lang)
    n = sum(1 for _ in OUT.rglob('*.html'))
    print(f'built {n} pages ({", ".join(LANGS)}) → {OUT}{"  (draft)" if DRAFT else ""}')

if __name__ == '__main__':
    main()
