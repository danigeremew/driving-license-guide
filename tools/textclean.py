"""Shared text cleanup for Amharic source text. Only spacing/punctuation —
wording fixes must go through explicit, logged replacement tables."""
import re

def clean(s: str) -> str:
    s = s.replace(' ', ' ')
    s = re.sub(r'\s*(፡\s*፡|::|：：)\s*', '። ', s)          # double colon → full stop
    s = re.sub(r'\s+([።፣፤፥፦!?])', r'\1', s)              # no space before punctuation
    s = re.sub(r'([።፣፤])(?=\S)', r'\1 ', s)               # space after
    s = re.sub(r'«\s*', '«', s); s = re.sub(r'\s*»', '»', s)
    s = re.sub(r'(\d)\s*ዐ', r'\g<1>0', s); s = re.sub(r'(\d)\s*ዐ', r'\g<1>0', s)  # Ethiopic ዐ used as zero
    s = re.sub(r'ዐ(?=\d)', '0', s)
    s = re.sub(r'(?<=\d)\s+(?=0)', '', s)
    s = s.replace('መ / ቤት', 'መ/ቤት').replace('መ /ቤት', 'መ/ቤት')
    s = re.sub(r'\b([ሀለሐመ])\s*\.\s*', r'\1. ', s)       # ሀ . → ሀ.
    s = re.sub(r'\b([ሀለሐመ])\s*/\s*', r'\1/ ', s)        # ሀ / → ሀ/
    s = re.sub(r'መ\s*/\s*ቤት', 'መ\u2215ቤት', s)   # protect abbreviation
    s = _slashes(s)
    s = s.replace('\u2215', '/')
    s = re.sub(r'\s+', ' ', s).strip()
    s = re.sub(r'\s+([።፣፤፥፦!?])', r'\1', s)
    return s

def _slashes(s):
    """'a / b / c' (slash pairs used as parentheses) → 'a /b/ c'."""
    marks = [m.start() for m in re.finditer(r'(?<![ሀለሐመ\d])/(?!\s*ቤት)', s)]
    if len(marks) % 2 or not marks: return s
    out, last = [], 0
    for i in range(0, len(marks), 2):
        a, b = marks[i], marks[i+1]
        out.append(s[last:a].rstrip() + ' /' + s[a+1:b].strip() + '/ ')
        last = b + 1
    out.append(s[last:].lstrip())
    return ''.join(out)
