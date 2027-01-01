#!/usr/bin/env python3
"""Build the static study-guide site (Amharic + English).

    python3 build.py            → site/  (publish build: review notes hidden)
    python3 build.py --draft    → site/  (shows "needs checking" notes)

Structure: 5 courses → one page per course holding all its topics, plus one practice page per course.
Old per-lesson URLs redirect to the matching part of those pages.

Inputs:  content/<lang>/<course>/<lesson id>-<slug>.md   lesson text
         content/<lang>/signs/signs.txt                  road-sign data
         questions/<lang>/<course>.txt                   practice questions (## <lesson id>, ## test)
         static/                                         CSS, JS, fonts, images
Output:  site/ (Amharic at the root, English under /en/). Deploy this folder.
Only the Python standard library is used.
"""
import html, json, math, re, shutil, sys
from pathlib import Path
from slide_art import ART

ROOT = Path(__file__).parent
OUT = ROOT / 'site'
DRAFT = '--draft' in sys.argv

LANGS = ['am', 'en']           # first = default language, served at the site root
PREFIX = {'am': '', 'en': 'en/'}

# ── Structure ────────────────────────────────────────────────────────────────
# course: key, number, Amharic, English, (blurb am, blurb en), lessons
# lesson: id, slug, Amharic, English, (blurb am, blurb en)
COURSES = [
    ('signs', 1, 'የመንገድ ዳር ምልክቶች', 'Road signs',
     ('የሚያስጠነቅቁ፣ የሚቆጣጠሩና መረጃ ሰጪ ምልክቶች በምስል።', 'All the road signs, with pictures.'), [
        ('1.1', 'warning', 'የምልክት ዓይነቶችና የሚያስጠነቅቁ ምልክቶች', 'Sign groups and warning signs',
         ('ሶስቱ የምልክት ዓይነቶችና 60 የሚያስጠነቅቁ ምልክቶች።', 'The three sign groups and 60 warning signs.')),
        ('1.2', 'prohibitory', 'የሚከለክሉ ምልክቶች', 'Prohibitory signs',
         ('ክብ፣ መደባቸው ነጭ የሆኑ 40 የሚከለክሉ ምልክቶች።', 'The 40 round, white signs that forbid something.')),
        ('1.3', 'mandatory-priority', 'የሚያስገድዱና ቅድሚያ የሚሰጡ ምልክቶች', 'Mandatory and priority signs',
         ('ሰማያዊ የሚያስገድዱ ምልክቶችና ቅድሚያ የሚሰጡ ምልክቶች።', 'Blue signs you must obey, and priority signs.')),
        ('1.4', 'information', 'መረጃ ሰጪና አቅጣጫ አመልካች ምልክቶች', 'Information and direction signs',
         ('አገልግሎት የት እንደሚገኝና መንገዱ የት እንደሚወስድ።', 'Where to find services, and where roads lead.')),
    ]),
    ('rules', 2, 'የመንገድ ህጎች', 'Road rules',
     ('የመንገድ መስመሮች፣ መብራቶች፣ ፍጥነትና ቅጣቶች።', 'Road markings, lights, police signals, speed limits and fines.'), [
        ('2.1', 'markings', 'የመንገድ ላይ መስመሮችና ቅቦች', 'Road markings',
         ('በመንገድ ላይ የሚሰመሩ መስመሮችና ቅቦች።', 'Lines and markings painted on the road.')),
        ('2.2', 'lights-signals', 'የትራፊክ መብራትና የፖሊስ የእጅ ምልክቶች', 'Traffic lights and police signals',
         ('የትራፊክ መብራቶችና የትራፊክ ፖሊስ የእጅ ምልክቶች።', "Traffic lights and the police officer's hand signals.")),
        ('2.3', 'speed-rules', 'የፍጥነት ወሰንና የመንገድ ስነ-ስርዓት', 'Speed limits and rules of the road',
         ('የተፈቀደ ፍጥነት፣ መቆም፣ መታጠፍና መጎተት።', 'Speed limits, stopping, turning, towing and more.')),
        ('2.4', 'fines', 'የጥፋት ዝርዝርና የገንዘብ ቅጣት', 'Offences and fines',
         ('የጉዳት ዓይነቶችና የቅጣት ሰንጠረዥ ማጣቀሻ።', 'Injury definitions and where to check penalties.')),
    ]),
    ('safety', 3, 'የማሽከርከር ስነ-ባህሪ', 'Safe driving',
     ('የአሽከርካሪ ባህሪ፣ ስነ-ምግባር፣ አልኮልና ጠንቃቃ አነዳድ።', 'Driver behavior, ethics, alcohol and defensive driving.'), [
        ('3.1', 'basics', 'የማሽከርከር ስነ-ባህሪ መሰረታዊ ሃሳቦች', 'Driver behavior basics',
         ('ባህሪ፣ ዝግጁነት፣ መነቃቃትና መረጃ የመሰብሰብ ሂደት።', 'Behavior, readiness, motivation and taking in information.')),
        ('3.2', 'ethics', 'ሙያዊ ስነ-ምግባርና መልካም ልምዶች', 'Ethics and good habits',
         ('ሙያዊ ስነ-ምግባር፣ ኃላፊነት፣ ደህንነትና ብቃት።', 'Professional ethics, responsibility, safety and skill.')),
        ('3.3', 'alcohol', 'አልኮልና ማሽከርከር', 'Alcohol and driving',
         ('አልኮል በአሽከርካሪ ላይ የሚያደርሰው ተጽዕኖና ህጉ።', 'How alcohol affects drivers, and the law.')),
        ('3.4', 'aggressive-defensive', 'ሞገደኝነትና በመከላከል ላይ የተመሰረተ አነዳድ', 'Aggressive and defensive driving',
         ('ሞገደኛ አሽከርካሪዎች፣ ጠንቃቃ አነዳድና የአደጋ መንስኤዎች።', 'Aggressive drivers, defensive driving and accident causes.')),
    ]),
    ('engine', 4, 'ሞተር', 'The engine',
     ('ሞተር እንዴት እንደሚሰራ፣ ነዳጅ፣ ማቀዝቀዣና ዘይት።', 'How the engine works: fuel, cooling and oil.'), [
        ('4.1', 'engine', 'የሞተር ክፍሎችና አሰራር', 'Engine parts and how it works',
         ('የሞተር ዋና ዋና ክፍሎች፣ ዓይነቶችና ጥንቃቄ።', 'Main engine parts, engine types and care.')),
        ('4.2', 'fuel', 'የነዳጅ አስተላላፊ ክፍሎች', 'Fuel system',
         ('የቤንዚንና የናፍጣ ነዳጅ አስተላላፊ ክፍሎች።', 'How petrol and diesel reach the engine.')),
        ('4.3', 'cooling-oil', 'የማቀዝቀዣና የማለስለሻ ክፍሎች', 'Cooling and oil',
         ('ራዲያተር፣ የውሃ ፓምፕ፣ የሞተር ዘይትና ጥንቃቄው።', 'Radiator, water pump, engine oil and their care.')),
    ]),
    ('systems', 5, 'የተሽከርካሪ ክፍሎች', 'Car systems',
     ('ኤሌክትሪክ፣ ክለችና ጊር ቦክስ፣ መሪ፣ ፍሬንና ጎማ።', 'Electrical, clutch and gearbox, steering, brakes and tires.'), [
        ('5.1', 'electrical', 'የኤሌክትሪክ ክፍሎች', 'Electrical system',
         ('አቀጣጣይ፣ ማስነሻ፣ ባትሪ መሙያና መብራት።', 'Ignition, starting, charging and lights.')),
        ('5.2', 'transmission', 'የሀይል አስተላላፊ ክፍሎች', 'Clutch, gearbox and drive',
         ('ክለች፣ ጊር ቦክስ፣ ደፍረንሻልና አክስል።', 'Clutch, gearbox, differential and axles.')),
        ('5.3', 'steering-brakes', 'መሪና ፍሬን', 'Steering and brakes',
         ('መሪ፣ የእግርና የእጅ ፍሬን፣ ፍሬና ሞተር።', 'Steering, foot and hand brakes, engine brake.')),
        ('5.4', 'suspension-body', 'ተሸካሚ ክፍሎች፣ ጎማና አካል', 'Suspension, tires and body',
         ('እስፕሪንጎች፣ ጎማዎችና የተሽከርካሪ አካል።', 'Springs, tires and the vehicle body.')),
    ]),
]

# ── Interface text ───────────────────────────────────────────────────────────
T = {
    'am': dict(
        site='የመንጃ ፈቃድ መማሪያ', lang_name='አማርኛ',
        course='ኮርስ', lesson='ትምህርት', soon='በቅርቡ', prev='ቀዳሚ', next='ቀጣይ',
        remember='ያስታውሱ', answer='መልስ', check='ማረጋገጥ ያስፈልጋል', sign='ምልክት', source='ምንጭ',
        true='እውነት', letters='ሀለሐመ', menu='ማውጫ', page='ገጽ', of='ከ',
        lessons_n='{n} ትምህርቶች', minutes='{n} ደቂቃ', q_n='{n} ጥያቄዎች', signs_n='{n} ምልክቶች',
        done='ተጠናቋል',
        all_courses='← ሁሉም ኮርሶች', in_lesson='በዚህ ትምህርት', in_course='በዚህ ኮርስ',
        st_signs='ምልክቶች', st_q='ጥያቄዎች', st_min='ደቂቃ',
        quiz='የልምምድ ጥያቄዎች', lesson_quiz='የትምህርቱ ጥያቄዎች', read_lesson='← ትምህርቱን ያንብቡ',
        course_test='ሙሉውን ኮርስ ይፈትኑ', course_test_line='የዚህ ኮርስ ሁሉም ጥያቄዎች በአንድ ገጽ',
        try_q='ራስዎን ይፈትኑ', try_q_line='የዚህን ኮርስ {n} ጥያቄዎች ይሞክሩ', read_course='← ኮርሱን ያንብቡ', next_course='ቀጣይ ኮርስ', courses='ኮርሶች',
        next_lesson='ቀጣይ ትምህርት', back_course='ወደ ኮርሱ ይመለሱ',
        cover_tip='ገጾቹን ወደ ታች ያንሸራትቱ፣ ወይም ከማውጫው ወደሚፈልጉት ርዕስ ይሂዱ።',
        q_note='መልሶች የተካተቱት በምንጩ ውስጥ ያሉት ብቻ ናቸው። ተጨማሪ ጥያቄዎችና መልሶች በቅርቡ ይጨመራሉ።',
        hero='ለመንጃ ፈቃድ ፈተና የሚያስፈልጉ ትምህርቶች በ5 ኮርሶች፣ በአጫጭር ትምህርቶችና በልምምድ ጥያቄዎች።',
        steps=['ኮርስ ይምረጡ', 'ኮርሱን ያንብቡ', 'ጥያቄዎቹን ይሞክሩ'],
        courses_label='ኮርሶች', course_hero='ትምህርቶቹን በቅደም ተከተል ያንብቡ፣ ከዚያም ጥያቄዎቹን ይሞክሩ።',
        no_answer='የዚህ ጥያቄ መልስ ገና አልተረጋገጠም።',
        mix='ፈተና', mix_go='ፈተና ይጀምሩ', mix_line='ከሁሉም ኮርሶች በዘፈቀደ የተመረጡ 50 ጥያቄዎች', sq='የምልክቶች ፈተና', sq_line='ምልክቱን አይተው ትርጉሙን ይምረጡ', sq_q='ይህ ምልክት ምን ማለት ነው?',
        score='ውጤት', time='ጊዜ', next_q='ቀጣይ ጥያቄ', finish='ውጤቱን አሳይ', again='አዲስ ፈተና', missed='የተሳሳቱትን እንደገና ይሞክሩ', result='ውጤትዎ', home='← መነሻ', and_='እና',
        footer='ህጎችና ቅጣቶች ሊለወጡ ስለሚችሉ ወቅታዊ መረጃ ያረጋግጡ።',
    ),
    'en': dict(
        site='Driving License Study Guide', lang_name='English',
        course='Course', lesson='Lesson', soon='Coming soon', prev='Previous', next='Next',
        remember='Remember', answer='Answer', check='Needs checking', sign='Sign', source='Source',
        true='True', letters='ABCD', menu='Menu', page='Page', of='of',
        lessons_n='{n} lessons', minutes='{n} min', q_n='{n} questions', signs_n='{n} signs',
        done='Done',
        all_courses='← All courses', in_lesson='In this lesson', in_course='In this course',
        st_signs='signs', st_q='questions', st_min='min',
        quiz='Practice questions', lesson_quiz='Lesson questions', read_lesson='← Read the lesson',
        course_test='Test the whole course', course_test_line='All the questions of this course on one page',
        try_q='Test yourself', try_q_line='Try the {n} questions for this course', read_course='← Read the course', next_course='Next course', courses='Courses',
        next_lesson='Next lesson', back_course='Back to the course',
        cover_tip='Scroll down through the pages, or jump to a topic from the menu.',
        q_note='Answers are included only where the original notes give them. More questions and answers will be added.',
        hero='Everything you need for the driving license exam, in 5 courses of short lessons with practice questions.',
        steps=['Pick a course', 'Read it', 'Try the questions'],
        courses_label='Courses', course_hero='Read the lessons in order, then try the questions.',
        no_answer='The answer to this question is not confirmed yet.',
        mix='Quiz mode', mix_go='Start the quiz', mix_line='50 random questions from all the courses', sq='Road sign quiz', sq_line='See a sign and pick its meaning', sq_q='What does this sign mean?',
        score='Score', time='Time', next_q='Next question', finish='See result', again='New quiz', missed='Retry the missed ones', result='Your score', home='← Home', and_='and',
        footer='Laws and fines can change. Check for current information.',
    ),
}

# Simple line icons for the courses (stroke = currentColor)
ICONS = {
    'signs': '<path d="M12 3 2.5 20h19L12 3Z"/><path d="M12 9.5v4.5"/><circle cx="12" cy="17" r=".6" fill="currentColor"/>',
    'rules': '<rect x="8" y="2.5" width="8" height="19" rx="2.5"/><circle cx="12" cy="7" r="1.6"/><circle cx="12" cy="12" r="1.6"/><circle cx="12" cy="17" r="1.6"/>',
    'safety': '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="2.5"/><path d="M12 3v6.5M3.8 15.5l6-2.3M20.2 15.5l-6-2.3"/>',
    'engine': '<path d="M4 10h3l2-3h6v3h3v8h-3l-2 2H9l-2-2H4z"/><path d="M1.5 12v4M22.5 11v6"/>',
    'systems': '<circle cx="12" cy="12" r="3"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1"/>',
}
def icon(key): return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[key]}</svg>'

def esc(s): return html.escape(s, quote=True)
def tr(lang, am, en): return am if lang == 'am' else en

# ── Paths and lookups ────────────────────────────────────────────────────────
def course_of(key): return next(c for c in COURSES if c[0] == key)
def lesson_file(lang, ck, lid, slug): return ROOT / 'content' / lang / ck / f'{lid}-{slug}.md'
def lesson_rel(ck, lid, slug): return f'{ck}/{lid}-{slug}.html'
def quiz_rel(ck, lid, slug): return f'{ck}/{lid}-{slug}-quiz.html'
def course_rel(ck): return f'{ck}/index.html'
def test_rel(ck): return f'{ck}/test.html'

def all_lessons():
    for ck, cno, cam, cen, _, lessons in COURSES:
        for l in lessons: yield (ck,) + l

def is_built(lang, ck, lid, slug): return lesson_file(lang, ck, lid, slug).exists()
def built_lessons(lang): return [l for l in all_lessons() if is_built(lang, l[0], l[1], l[2])]

# ── Inline + block markup ────────────────────────────────────────────────────
def inline(s):
    s = esc(s)
    s = re.sub(r'\{\{check: (.+?)\}\}', lambda m: f' <span class="check">{m.group(1)}</span>' if DRAFT else '', s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2">\1</a>', s)
    return s

def slugify(text, used):
    base = re.sub(r'[^\w]+', '-', text.lower()).strip('-') or 'sec'
    slug, i = base, 2
    while slug in used: slug, i = f'{base}-{i}', i + 1
    used.add(slug); return slug

def split_rows(lines):
    return [[c.strip() for c in re.sub(r'\s*\|\s*$', '', l[2:] if l.startswith('- ') else l).split(' | ')] for l in lines if l.strip()]

def read_md(path):
    raw = path.read_text()
    if raw.startswith('---'):
        head, body = raw[3:].split('\n---', 1)
        meta = {k.strip(): v.strip() for k, v in (l.split(':', 1) for l in head.strip().splitlines() if ':' in l)}
        return meta, body
    return {}, raw

def webp_size(path):
    b = path.read_bytes()[:32]
    if b[12:16] == b'VP8X': return int.from_bytes(b[24:27], 'little') + 1, int.from_bytes(b[27:30], 'little') + 1
    if b[12:16] == b'VP8L': v = int.from_bytes(b[21:25], 'little'); return (v & 0x3fff) + 1, (v >> 14 & 0x3fff) + 1
    return int.from_bytes(b[26:28], 'little') & 0x3fff, int.from_bytes(b[28:30], 'little') & 0x3fff

ANIM = Path(__file__).resolve().parent / 'anim'
def anim_svg(name, label):
    """Looping picture drawn by tools/draw_anims.py, placed in the page itself so its steps stay in time."""
    svg = (ANIM / f'{name}.svg').read_text(encoding='utf-8').strip()
    return svg.replace('role="img"', f'role="img" aria-label="{esc(label)}"', 1)

def render_blocks(text, ctx, used=None):
    """Markdown subset for lessons:
       ## 1. Title | English name       section heading (number becomes a badge)
       ### ሀ. Title | English name      sub-heading (letter becomes a circle)
           The English name only makes the link address. It is shown beside an Amharic title
           when it starts with *, for technical part names: ## 2. ክለች/ፍሪሲዮን | *Clutch
       paragraphs, - lists, 1. lists, ::signs <category>, ::fig <path> | caption
       ::anim <name> | caption | step | step …   looping picture from anim/, steps light up in turn
       ::: groups / ::: facts / ::: remember  blocks (rows: 'title | detail')"""
    t = T[ctx['lang']]
    out, toc = [], []
    used = set() if used is None else used
    lines = text.split('\n')
    i = 0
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
            elif kind == 'table':
                head, rest = rows[0], rows[1:]
                out.append('<div class="tbl"><table><thead><tr>' + ''.join(f'<th>{inline(c)}</th>' for c in head) + '</tr></thead><tbody>' +
                           ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>' for r in rest) + '</tbody></table></div>')
            elif kind == 'policesigns':
                out.append('<ul class="police">' + ''.join(
                    f'<li class="an an-police-{esc(r[0])}">{anim_svg("police-" + r[0], r[1])}<span><b>{esc(r[0])}</b>{inline(r[1])}</span></li>'
                    if (ANIM / f'police-{r[0]}.svg').exists() else
                    f'<li><img src="{ctx["up"]}assets/img/markings/police-{esc(r[0])}.webp" alt="{esc(r[0])}" loading="lazy">'
                    f'<span><b>{esc(r[0])}</b>{inline(r[1])}</span></li>' for r in rows) + '</ul>')
            elif kind == 'facts':
                out.append('<div class="facts">' + ''.join(
                    f'<div class="fact"><span>{inline(r[0])}</span><b>{inline(r[1] if len(r) > 1 else "")}</b></div>' for r in rows) + '</div>')
            elif kind in ('remember', 'summary'):
                items = ''.join(f'<li>{inline(" | ".join(r))}</li>' for r in rows)
                out.append(f'<aside class="remember"><p class="kicker">{t["remember"]}</p><ul>{items}</ul></aside>')
            continue
        m = re.match(r'::fig ([\w/-]+) \| ([^|]+)', ln)
        if m:
            w, h = webp_size(Path(__file__).resolve().parent / 'static' / 'img' / f'{m.group(1)}.webp')
            # the size is given up front, so pages break in the right place before the picture has loaded
            out.append(f'<figure class="fig"><img src="{ctx["up"]}assets/img/{m.group(1)}.webp" alt="{esc(m.group(2).strip())}" loading="lazy" '
                       f'width="{w}" height="{h}" style="width:min({w}px,{62 * w / h:.1f}mm)">'
                       f'<figcaption>{inline(m.group(2).strip())}</figcaption></figure>')
            i += 1; continue
        m = re.match(r'::anim ([\w-]+) \| (.+)', ln)
        if m:
            cap, *steps = [c.strip() for c in m.group(2).split(' | ')]
            out.append(f'<figure class="fig an an-{m.group(1)}">{anim_svg(m.group(1), cap)}'
                       + ('<ol class="an-steps">' + ''.join(f'<li>{inline(s)}</li>' for s in steps) + '</ol>' if steps else '')
                       + f'<figcaption>{inline(cap)}</figcaption></figure>')
            i += 1; continue
        m = re.match(r'::signs (\w+)', ln)
        if m: out.append(render_signs(m.group(1), ctx)); i += 1; continue
        m = re.match(r'(#{2,4}) (.+)', ln)
        if m:
            level = len(m.group(1))
            main, _, helper_txt = m.group(2).partition(' | ')
            main, helper_txt = main.strip(), helper_txt.strip()
            shown, helper_txt = helper_txt.startswith('*'), helper_txt.lstrip('*').strip()
            mm = re.match(r'^([0-9]+|[ሀለሐመA-D])\.\s+(.*)$', main)
            mark, label = (mm.group(1), mm.group(2)) if mm else ('', main)
            hid = slugify(helper_txt or label, used)
            h = f' <span class="en" lang="en">{esc(helper_txt)}</span>' if shown else ''
            if level == 2:
                toc.append((hid, label))
                badge = f'<span class="badge">{esc(mark)}</span>' if mark else ''
                out.append(f'<h2 class="sec" id="{hid}">{badge}<span>{inline(label)}{h}</span></h2>')
            elif level == 4:
                num = f'<span class="num">{esc(mark)}</span>' if mark else ''
                out.append(f'<h4 class="sub2" id="{hid}">{num}<span>{inline(label)}{h}</span></h4>')
            else:
                letter = f'<span class="letter">{esc(mark)}</span>' if mark else ''
                out.append(f'<h3 class="sub" id="{hid}">{letter}<span>{inline(label)}{h}</span></h3>')
            i += 1; continue
        if re.match(r'- ', ln):
            out.append('<ul class="dots">' + ''.join(f'<li>{inline(x)}</li>' for x in take(r'- ')) + '</ul>'); continue
        if re.match(r'\d+\. ', ln):
            out.append('<ol class="plain">' + ''.join(f'<li>{inline(x)}</li>' for x in take(r'\d+\. ')) + '</ol>'); continue
        para = []
        while i < len(lines) and lines[i].strip() and not re.match(r'(#{2,4} |- |\d+\. |::)', lines[i]):
            para.append(lines[i].strip()); i += 1
        cls = ' class="lede"' if not out else ''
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
        f = ROOT / 'content' / lang / 'signs' / 'signs.txt'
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

def count_signs(lang, body): return sum(len(load_signs(lang).get(c, [])) for c in re.findall(r'::signs (\w+)', body))

# ── Questions ────────────────────────────────────────────────────────────────
_qcache = {}
def load_questions(lang, ck):
    """→ {lesson id or 'test': [question, ...]}"""
    if (lang, ck) in _qcache: return _qcache[(lang, ck)]
    f = ROOT / 'questions' / lang / f'{ck}.txt'
    secs, cur, q = {}, None, None
    def flush():
        nonlocal q
        if q and cur is not None: secs.setdefault(cur, []).append(q)
        q = None
    for ln in (f.read_text().splitlines() if f.exists() else []) + ['']:
        if ln.startswith('#') and not ln.startswith('## '): continue
        if ln.startswith('## '): flush(); cur = ln[3:].strip(); secs.setdefault(cur, []); continue
        if ln.startswith('? '): flush(); q = {'q': ln[2:].strip(), 'opts': [], 'ans': None}; continue
        if q is None: continue
        if ln.startswith('- '): q['opts'].append(ln[2:].strip())
        elif ln.startswith('= '): q['ans'] = ln[2:].strip()
        elif ln.startswith('note: '): q['note'] = ln[6:].strip()
        elif not ln.strip(): flush()
    _qcache[(lang, ck)] = secs
    return secs

def lesson_questions(lang, ck, lid): return load_questions(lang, ck).get(lid, [])
def course_q_total(lang, ck): return sum(len(v) for v in load_questions(lang, ck).values())

def answer_index(q, lang):
    k = T[lang]['letters'].find(q['ans']) if q['ans'] and len(q['ans']) == 1 else -1
    return k if 0 <= k < len(q['opts']) else None

def render_question(n, q, lang, qid=None):
    """With qid (practice pages) the options can be clicked to check them (quiz.js); without it (slides) the answer is revealed."""
    t, opts = T[lang], q['opts']
    L = t['letters']
    tf = len(opts) == 2 and opts[0] == t['true']
    body = ''
    if opts:
        body = f'<ol class="opts{" tf" if tf else ""}">' + ''.join(
            f'<li><span class="l">{L[k]}</span><span>{inline(o)}</span></li>' for k, o in enumerate(opts)) + '</ol>'
    ans = ''
    k, attr, note = answer_index(q, lang), '', ''
    if qid:
        attr = f' data-q="{qid}"' + (f' data-a="{k}"' if k is not None else '')
        if q.get('note'): note = f'<p class="q-note"{" hidden" if k is not None else ""}>{inline(q["note"])}</p>'
        if k is None: note = f'<p class="q-none">{t["no_answer"]}</p>' + note
    elif k is not None:
        ans = f'<details><summary>{t["answer"]}</summary><p>{q["ans"]}. {inline(opts[k])}</p></details>'
    return f'<li class="q"{attr}><span class="qn">{n}</span><div><p class="stem">{inline(q["q"])}</p>{body}{note}</div>{ans}</li>'

def questions_list(lang, qs, lid=None):
    return '<ol class="questions">' + ''.join(
        render_question(n + 1, q, lang, f'{lid}-{n + 1}' if lid else None) for n, q in enumerate(qs)) + '</ol>'

# ── Reading time ─────────────────────────────────────────────────────────────
def lesson_minutes(ck, lid, slug):
    """From the English text when available, so both languages show the same number."""
    for lang in ['en', 'am']:
        f = lesson_file(lang, ck, lid, slug)
        if f.exists():
            _, body = read_md(f)
            words = len(re.sub(r'[#:*|\-]', ' ', body).split())
            return max(4, math.ceil(words / 130 + count_signs(lang, body) * 6 / 60))
    return None

# ── Shared pieces ────────────────────────────────────────────────────────────
PAGES = {l: set() for l in LANGS}

# A page opened at a place (after changing language, or from a topic link) stays unpainted until reader.js
# has put it there, so the start of the course never flashes by. Shown after 3 s whatever happens.
PLACING = "if(location.hash){var h=document.documentElement;h.classList.add('placing');setTimeout(function(){h.classList.remove('placing')},3000)}"

def head_html(lang, title, up):
    return f'''<!doctype html>
<html lang="{lang}" translate="no">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="google" content="notranslate">
<title>{esc(title)}</title>
<style>.placing body{{visibility:hidden}}</style><script>{PLACING}</script>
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
    label = tr(lang, 'ስላይድ አሳይ', 'Present slide')
    here = [c for c in COURSES if rel == course_rel(c[0])] or (COURSES if rel == 'index.html' else [])
    decks = ''.join(f'<a class="m-whole" href="{up}{PREFIX[lang]}present/{ck}.html">▶ {label}'
                    f'<small>{T[lang]["course"]} {cno} · {esc(tr(lang, cam, cen))}</small></a>'
                    for ck, cno, cam, cen, _, _ in here if any(l[0] == ck for l in built_lessons(lang)))
    if decks: decks = f'<div class="m-present">{decks}</div>'
    return (f'<details class="menu"><summary aria-label="{T[lang]["menu"]}"><span></span></summary><div class="m-panel">{decks}'
            f'<nav class="lang-switch" aria-label="Language">{"".join(out)}</nav></div></details>')

def depth_up(lang, rel): return '../' * (PREFIX[lang] + rel).count('/')

def write(lang, rel, content):
    p = OUT / (PREFIX[lang] + rel); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(content)

def reader(lang, up, ck, kicker, title, toc, practice=None, extra=None):
    """Left sidebar on course and practice pages. toc rows: (anchor, number, label)."""
    t = T[lang]
    home = up + PREFIX[lang]
    toc_html = ''.join(
        f'<li><a href="#{h}" data-target="{h}"><span class="n">{n}</span><span>{inline(lbl)}</span><span class="pg"></span></a></li>'
        for h, n, lbl in toc)
    rows = ''.join(
        f'<li><a{" class=\'on\'" if key == ck else ""} href="{home}{course_rel(key)}"><span class="n">{no}</span><span>{esc(tr(lang, am, en))}</span></a></li>'
        for key, no, am, en, _, _ in COURSES)
    practice_html = ''.join(f'<a class="r-practice" href="{x[0]}"><span>{x[1]}</span><span>→</span></a>' for x in (practice, extra) if x)
    keys = [c[0] for c in COURSES]
    i = keys.index(ck)
    def turn(k, cls, label):
        if not 0 <= k < len(COURSES): return '<span></span>'
        key, no, am, en, _, _ = COURSES[k]
        return f'<a class="{cls}" href="{home}{course_rel(key)}"><small>{label}</small>{no} {esc(tr(lang, am, en))}</a>'
    return f'''<aside class="reader" aria-label="{t["menu"]}">
  <div class="r-head">
    <a class="r-brand" href="{home}index.html"><i></i><span>{t["site"]}</span></a>
    <div class="r-current"><p class="kicker">{kicker}</p><strong>{title}</strong></div>
  </div>
  <nav class="r-scroll"><p class="r-label">{t["in_course"]}</p><ol class="r-list r-toc">{toc_html}</ol>{practice_html}
    <p class="r-label">{t["courses"]}</p><ol class="r-list">{rows}</ol>
    <p class="r-label"><a href="{home}index.html">{t["all_courses"]}</a></p>
  </nav>
  <div class="r-foot">
    <div class="r-progress"><i></i></div>
    <div class="r-page">{t["page"]} <b class="r-now">1</b> {t["of"]} <span class="r-total">1</span></div>
    <div class="r-turn">{turn(i - 1, "prev", "← " + t["prev"])}{turn(i + 1, "next", t["next"] + " →")}</div>
  </div>
</aside>
<button class="reader-toggle" type="button" aria-label="{t["menu"]}">☰ {t["menu"]}</button>
<div class="scrim"></div>'''

def cover_sheet(lang, kicker, bigno, title, inside_label, inside, stats, tip, art=''):
    t = T[lang]
    inside_html = ''.join(f'<li><a href="#{h}" data-target="{h}" class="ins"><span>{inline(lbl)}</span><span class="pg"></span></a></li>'
                          for h, lbl in inside)
    inside_block = f'<h2>{inside_label}</h2><ol class="inside">{inside_html}</ol>' if inside else ''
    return f'''<section class="page cover fixed" id="page-1">
  <div class="band">
    {art}<p class="kicker">{kicker}</p>
    <div class="bigno">{bigno}</div>
    <h1>{esc(title)}</h1>
    <div class="road"></div>
  </div>
  <div class="lower">
    {inside_block}
    <div class="stats">{"".join(stats)}</div>
    <p class="tip">{tip}</p>
  </div>
  <footer class="pg-foot"><span>{t["site"]}</span><span class="no">1</span></footer>
</section>'''

def stat(n, label, cls=''): return f'<div class="stat {cls}"><b>{n}</b><span>{label}</span></div>'

def doc_page(lang, rel, ck, title, sidebar, cover, flow, head, foot, lesson_key='', quiz=False):
    up = depth_up(lang, rel)
    t = T[lang]
    return f'''{head_html(lang, f"{title} · {t['site']}", up)}
<body class="reader-layout c-{ck}">
{lang_switch(lang, rel, up)}
{sidebar}
<main class="doc" data-head="{esc(head)}" data-foot="{esc(foot)}" data-site="{esc(t['site'])}" data-lesson="{lesson_key}">
{cover}
<div class="flow">
{flow}
</div>
</main>
{f'<script src="{up}assets/quiz.js" defer></script>' if quiz else ''}
<script src="{up}assets/reader.js" defer></script>
</body>
</html>
'''

def cta(href, small, strong, cls=''):
    return f'<a class="next-up {cls}" href="{href}"><span><small>{small}</small><strong>{strong}</strong></span><i>→</i></a>'

# ── Course page: every topic in one document ─────────────────────────────────
def anchor(lid): return 'l-' + lid.replace('.', '-')

def build_course(lang, ck):
    t = T[lang]
    rel = course_rel(ck)
    up = depth_up(lang, rel)
    _, cno, cam, cen, _, lessons = course_of(ck)
    cname = tr(lang, cam, cen)
    parts, toc, used, minutes, nsigns, sources = [], [], set(), 0, 0, []
    for lid, slug, lam, len_, _ in lessons:
        if not is_built(lang, ck, lid, slug): continue
        meta, body = read_md(lesson_file(lang, ck, lid, slug))
        content, _ = render_blocks(body, {'up': up, 'lang': lang}, used)
        name = tr(lang, lam, len_)
        toc.append((anchor(lid), lid, name))
        parts.append(f'<h2 class="sec topic" id="{anchor(lid)}"><span class="badge wide">{lid}</span>'
                     f'<span>{esc(name)}</span></h2>\n{content}')
        minutes += lesson_minutes(ck, lid, slug)
        nsigns += count_signs(lang, body)
        if meta.get('source'): sources.append(f'{lid}: {meta["source"]}')
    total = course_q_total(lang, ck)
    stats = [stat(minutes, t['st_min'])]
    if nsigns: stats.append(stat(nsigns, t['st_signs']))
    if total: stats.append(stat(total, t['st_q'], 'amber'))
    cover = cover_sheet(lang, f'{t["course"]} {cno}', cno, cname, t['in_course'],
                        [(h, lbl) for h, _, lbl in toc], stats, t['cover_tip'],
                        # the course's own picture, drawn by tools/draw_banners.py
                        f'<div class="banner" aria-hidden="true">{anim_svg(f"banner-{ck}", "")}</div>')
    end = cta('test.html', t['try_q'], t['try_q_line'].format(n=total)) if total else ''
    if ck == 'signs': end = '<div class="next-row">' + end + cta(f'{up}{PREFIX[lang]}sign-quiz.html', t['sq'], t['sq_line'], 'sign-quiz') + '</div>'
    src = f'<p class="source">{t["source"]}: {esc(" · ".join(sources))}</p>' if DRAFT else ''
    side = reader(lang, up, ck, f'{t["course"]} {cno}', esc(cname), toc,
                  practice=('test.html', f'{t["quiz"]} ({total})') if total else None,
                  extra=(f'{up}{PREFIX[lang]}sign-quiz.html', t['sq']) if ck == 'signs' else None)
    write(lang, rel, doc_page(lang, rel, ck, cname, side, cover, ''.join(parts) + end + src,
                              head=cname, foot=f'{t["course"]} {cno} · {cname}', lesson_key=f'{ck}/all'))

# ── Practice page: all the course's questions, grouped by topic ──────────────
def build_test(lang, ck):
    t = T[lang]
    data = load_questions(lang, ck)
    total = course_q_total(lang, ck)
    if not total: return
    rel = test_rel(ck)
    up = depth_up(lang, rel)
    home = up + PREFIX[lang]
    keys = [c[0] for c in COURSES]
    _, cno, cam, cen, _, lessons = course_of(ck)
    cname = tr(lang, cam, cen)
    groups, toc, used = [], [], set()
    for lid, slug, lam, len_, _ in lessons + [('test', '', 'ተጨማሪ ጥያቄዎች', 'More questions', None)]:
        qs = data.get(lid)
        if not qs: continue
        hid = slugify(f'q-{lid}', used)
        name = tr(lang, lam, len_)
        num = lid if lid != 'test' else '★'
        toc.append((hid, num, name))
        badge = f'<span class="badge wide">{lid}</span>' if lid != 'test' else '<span class="badge">★</span>'
        groups.append(f'<h2 class="sec" id="{hid}">{badge}<span>{esc(name)}</span></h2>{questions_list(lang, qs, lid)}')
    i = keys.index(ck)
    end = ''
    if i + 1 < len(COURSES):
        key, no, am, en, _, _ = COURSES[i + 1]
        end = cta(f'{home}{course_rel(key)}', t['next_course'], f'{no} {esc(tr(lang, am, en))}')
    cover = cover_sheet(lang, f'{t["course"]} {cno} · {esc(cname)}', '?', t['quiz'],
                        t['in_course'], [(h, lbl) for h, _, lbl in toc], [stat(total, t['st_q'], 'amber')], t['q_note'])
    side = reader(lang, up, ck, f'{t["course"]} {cno}', t['quiz'], toc, practice=('index.html', t['read_course']))
    back = f'<p class="back"><a href="index.html">{t["read_course"]}</a></p>'
    write(lang, rel, doc_page(lang, rel, ck, f'{t["quiz"]} · {cname}', side, cover, back + ''.join(groups) + end,
                              head=t['quiz'], foot=f'{t["course"]} {cno} · {cname}', quiz=True))

# ── Redirects for the old per-lesson URLs ────────────────────────────────────
def redirect(lang, rel, target):
    write(lang, rel, f'''<!doctype html>
<html lang="{lang}">
<head><meta charset="utf-8"><meta http-equiv="refresh" content="0; url={target}"><title>{T[lang]["site"]}</title></head>
<body><p><a href="{target}">{T[lang]["site"]} →</a></p></body>
</html>
''')

# ── Slides (16:9) ────────────────────────────────────────────────────────────
def build_deck(lang, ck):
    """present/<course>.html: every lesson of the course, then all its practice questions."""
    t = T[lang]
    lessons = [l for l in built_lessons(lang) if l[0] == ck]
    if not lessons: return
    rel = f'present/{ck}.html'
    up = depth_up(lang, rel)
    _, cno, cam, cen, _, _ = course_of(ck)
    cname = tr(lang, cam, cen)
    parts, used, names = [], set(), dict.fromkeys(['sl-quiz', 'sl-remember'])
    for _, lid, slug, lam, len_, *_ in lessons:
        for entry in ART.get(lid, {}).values(): names.update(dict.fromkeys(n.split('@')[0] for n in entry))
        _, body = read_md(lesson_file(lang, ck, lid, slug))
        content, _ = render_blocks(body, {'up': up, 'lang': lang}, used)
        parts.append(f'<div data-lid="{lid}" data-title="{esc(tr(lang, lam, len_))}" data-art="{esc(json.dumps(ART.get(lid, {})))}">{content}</div>')
    qs = [q for lid in [l[1] for l in lessons] + ['test'] for q in lesson_questions(lang, ck, lid)]
    if qs: parts.append(f'<div data-lid="" data-title="{esc(t["quiz"])}" data-quiz>{questions_list(lang, qs)}</div>')
    art = ''.join(f'<template data-art="{n}">{anim_svg(n, "")}</template>' for n in names)
    other = next(o for o in LANGS if o != lang)
    words = {'quiz': t['quiz'], 'answer': t['answer'], 'slides': tr(lang, 'ርዕሶች', 'Topics'),
             'full': tr(lang, 'ሙሉ ማያ', 'Full screen'), 'exit': tr(lang, 'ውጣ', 'Exit')}
    data = ''.join(f' data-{k}="{esc(v)}"' for k, v in words.items())
    write(lang, rel, f'''{head_html(lang, f"{cname} · {t['site']}", up)}
<link rel="stylesheet" href="{up}assets/present.css">
<body class="present c-{ck}"{data} data-course="{esc(cname)}" data-kicker="{esc(f"{t['course']} {cno}")}"
 data-exit-to="{up}{PREFIX[lang]}{course_rel(ck)}" data-other="{up}{PREFIX[other]}{rel}" data-other-name="{T[other]['lang_name']}">
<div id="stage"></div>
<template data-art="banner">{anim_svg(f"banner-{ck}", "")}</template>
<template id="src">{''.join(parts)}</template>
{art}
<script src="{up}assets/present.js" defer></script>
</body>
</html>
''')

# ── Quizzes ──────────────────────────────────────────────────────────────────
QUIZ_SIZE, SIGN_QUIZ_SIZE = 50, 30
PINNED = re.compile(r'(?i)^(all|all of the above|all are correct|none is correct|there is no answer|no answer( (was )?given)?)$')
COMBO = re.compile(r'^"?([A-D])"? and "?([A-D])"?(?: are(?: both)? correct)?$')

def quiz_pool(lang):
    """Every question with a confirmed answer, once. An option naming other options ("A and B") is kept as
    the positions it names, so quiz.js can write the right letters after shuffling."""
    pool, seen = [], set()
    for ck, *_ in COURSES:
        en = load_questions('en', ck)
        for sec, qs in load_questions(lang, ck).items():
            for i, q in enumerate(qs):
                k = answer_index(q, lang)
                key = (q['q'], tuple(q['opts']))
                if k is None or key in seen: continue
                seen.add(key)
                opts = []
                for j, text in enumerate(q['opts']):
                    ref = en[sec][i]['opts'][j]
                    m = COMBO.match(ref)
                    if m: opts.append({'r': ['ABCD'.index(m[1]), 'ABCD'.index(m[2])]})
                    elif PINNED.match(ref): opts.append({'t': text, 'p': 1})
                    else: opts.append({'t': text})
                item = {'q': q['q'], 'o': opts, 'a': k}
                if q.get('note'): item['n'] = q['note']
                pool.append(item)
    return pool

def sign_pool(lang):
    """Signs with a sure meaning. g = category: wrong choices are drawn from the same one."""
    pool, seen = [], set()
    for cat, items in load_signs(lang).items():
        for num, img, desc, note in items:
            if desc and not note and (img, cat) not in seen and img not in {p['i'] for p in pool if p['g'] == 'prohibitory' and cat == 'prohibitory'}:
                seen.add((img, cat)); pool.append({'i': img, 't': desc, 'g': cat})
    return pool

def build_quiz(lang, kind):
    t = T[lang]
    rel = 'quiz.html' if kind == 'mix' else 'sign-quiz.html'
    up = depth_up(lang, rel)
    data = {'kind': kind, 'pool': quiz_pool(lang) if kind == 'mix' else sign_pool(lang),
            'size': QUIZ_SIZE if kind == 'mix' else SIGN_QUIZ_SIZE, 'letters': t['letters'], 'img': f'{up}assets/img/signs/',
            'words': {k: t[k] for k in ('score', 'time', 'next_q', 'finish', 'again', 'missed', 'result', 'and_', 'sq_q', 'sign')}}
    blob = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')
    title = t['mix' if kind == 'mix' else 'sq']
    write(lang, rel, f"""{head_html(lang, f"{title} · {t['site']}", up)}
<body class="quiz-layout">
{lang_switch(lang, rel, up)}
<main class="quiz">
<p class="quiz-home"><a href="{'index.html' if kind == 'mix' else course_rel('signs')}">{t['home'] if kind == 'mix' else '← ' + tr(lang, *course_of('signs')[2:4])}</a></p>
<h1>{title}</h1>
<div id="quiz"><noscript>JavaScript</noscript></div>
</main>
<script type="application/json" id="quiz-data">{blob}</script>
<script src="{up}assets/quiz.js" defer></script>
<script src="{up}assets/reader.js" defer></script>
</body>
</html>
""")

# ── Home page (course picker) ────────────────────────────────────────────────
def build_home(lang):
    t = T[lang]
    rel = 'index.html'
    up = depth_up(lang, rel)
    cards = []
    for ck, cno, cam, cen, cblurb, lessons in COURSES:
        n_built = sum(1 for l in lessons if is_built(lang, ck, l[0], l[1]))
        nq = course_q_total(lang, ck)
        chips = f'<span class="chip">{t["lessons_n"].format(n=len(lessons))}</span>'
        if nq: chips += f'<span class="chip amber">{t["q_n"].format(n=nq)}</span>'
        if not n_built: chips += f'<span class="chip grey">{t["soon"]}</span>'
        cards.append(f'''<li><a class="course-card c-{ck}" href="{course_rel(ck)}">
  <span class="cicon">{icon(ck)}</span>
  <span class="ctext"><span class="sec">{t["course"]} {cno}</span><strong>{esc(tr(lang, cam, cen))}</strong>
  <span class="blurb">{esc(tr(lang, *cblurb))}</span><span class="meta">{chips}</span>
  <span class="course-progress" data-course="{ck}" data-total="1"><i></i></span></span></a></li>''')
    steps = '<ol class="how">' + ''.join(f'<li><b>{n + 1}</b>{a}</li>' for n, a in enumerate(t['steps'])) + '</ol>'
    body = f'''{head_html(lang, t["site"], up)}
<body>
{lang_switch(lang, rel, up)}
<header class="hero home-hero"><div class="hero-in"><h1>{t["site"]}</h1><p>{t["hero"]}</p>{steps}
<p class="quiz-go"><a href="quiz.html">{t["mix_go"]} <i aria-hidden="true">→</i></a><span>{t["mix_line"]}</span></p></div><div class="road"></div></header>
<main class="home">
<h2 class="list-title sr">{t["courses_label"]}</h2>
<ol class="course-cards">{"".join(cards)}</ol>
<p class="home-foot">{t["footer"]}</p>
</main>
<script src="{up}assets/reader.js" defer></script>
</body>
</html>
'''
    write(lang, rel, body)

def plan_pages(lang):
    pages = {'index.html', 'quiz.html', 'sign-quiz.html'}
    for ck, *_ in COURSES:
        pages.add(course_rel(ck))
        if course_q_total(lang, ck): pages.add(test_rel(ck))
    return pages

def main():
    if OUT.exists(): shutil.rmtree(OUT)
    shutil.copytree(ROOT / 'static', OUT / 'assets')
    # fonts never change: keep them in the browser, so the next page does not wait for them again
    (OUT / '_headers').write_text('/assets/fonts/*\n  ! Cache-Control\n  Cache-Control: public, max-age=2592000\n')
    for lang in LANGS: PAGES[lang] = plan_pages(lang)
    for lang in LANGS:
        build_home(lang)
        build_quiz(lang, 'mix'); build_quiz(lang, 'signs')
        for ck, *_ in COURSES:
            build_course(lang, ck); build_test(lang, ck)
        for ck, *_ in COURSES: build_deck(lang, ck)
        for ck, lid, slug, *_ in built_lessons(lang):
            redirect(lang, lesson_rel(ck, lid, slug), f'index.html#{anchor(lid)}')
            if lesson_questions(lang, ck, lid):
                redirect(lang, quiz_rel(ck, lid, slug), f'test.html#q-{lid.replace(".", "-")}')
    n = sum(1 for _ in OUT.rglob('*.html'))
    print(f'built {n} pages ({", ".join(LANGS)}) → {OUT}{"  (draft)" if DRAFT else ""}')

if __name__ == '__main__':
    main()
