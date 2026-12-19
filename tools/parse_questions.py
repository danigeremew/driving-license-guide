"""Parse practice-question slides (from `pdftohtml -xml` output) into the
questions/*.txt format. Usage: parse_questions.py XML FIRST LAST"""
import sys, re, xml.etree.ElementTree as ET
sys.path.insert(0, 'tools'); from textclean import clean

def page_lines(page):
    ts = sorted(((float(t.get('top')), float(t.get('left')), ''.join(t.itertext())) for t in page.iter('text')), key=lambda t: t[0])
    lines = []
    for t in ts:
        if lines and t[0] - lines[-1][0][0] < 18: lines[-1].append(t)
        else: lines.append([t])
    return [' '.join(x[2] for x in sorted(L, key=lambda x: x[1])) for L in lines]

OPT = r'(?:(?<![^\s/"“”(፡።?])|(?=ሀ\s*\.\s*እውነት))([ሀለሐመ])\s*(?:\.|/(?!\s*ቤት))'
def parse(xml, first, last):
    root = ET.parse(xml).getroot()
    text = ''
    for p in root.iter('page'):
        n = int(p.get('number'))
        if first <= n <= last:
            text += f' ⟦{n}⟧ ' + ' '.join(page_lines(p))
    text = re.sub(r'\s+', ' ', text)
    # question starts: a 1–2 digit number followed by '.' (or followed by a space and Ethiopic letter at line start)
    parts = re.split(r'(?:(?<=\s)|^)(\d{1,2})\s*\.(?!\d)', text)
    qs, page = [], first
    for i in range(1, len(parts), 2):
        num, body = int(parts[i]), parts[i + 1]
        pm = re.findall(r'⟦(\d+)⟧', parts[i - 1] + body)
        src_page = page
        if re.search(r'⟦(\d+)⟧', parts[i - 1]): src_page = int(re.findall(r'⟦(\d+)⟧', parts[i - 1])[-1])
        if pm: page = int(pm[-1])
        body = re.sub(r'⟦\d+⟧', ' ', body)
        segs = re.split(OPT, body)
        stem, opts = segs[0], []
        for j in range(1, len(segs), 2):
            opts.append((segs[j], clean(segs[j + 1])))
        order = 'ሀለሐመ'
        opts.sort(key=lambda o: order.index(o[0]))
        letters = ''.join(o[0] for o in opts)
        if letters and letters != order[:len(letters)]:
            sys.stderr.write(f'  ! page {src_page} #{num}: option letters {letters}\n')
        qs.append(dict(num=num, stem=clean(stem), opts=opts, page=src_page))
    return qs

def fmt(q, src):
    out = [f'? {q["stem"]}']
    out += [f'- {t}' for _, t in q['opts']]
    out.append(f'src: {src} {q["page"]} #{q["num"]}')
    return '\n'.join(out)

if __name__ == '__main__':
    xml, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    qs = parse(xml, a, b)
    nums = [q['num'] for q in qs]
    sys.stderr.write(f'{len(qs)} questions, numbers: {nums}\n')
    print('\n\n'.join(fmt(q, sys.argv[4] if len(sys.argv) > 4 else 'src') for q in qs))
