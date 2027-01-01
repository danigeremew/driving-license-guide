"""Writes the checked answers into questions/{am,en}/*.txt. One letter per question, in file order; '-' = not confirmed.
Run once; after that, edit the '=' and 'note:' lines in the question files directly."""
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
KEY = {
 'signs': 'BBBCCCBBDABABBACBDCDDCDBBDCDACBDC',
 'rules': 'DDBAAABABBDAAAABAABBBDACCAABBBDBBCCABBDCBBBDBBAADCAD-BBBAAA-A-BBBCBDBADAAAAABAA-CBBADABAB',
 'safety': 'AAA-ABABABABCBBABABCBBAAABAABABADACBADAAADCDDBC-BDACBADAABBC-CAC-BCCDACAADAD-DADBBBBAAAAAABABAAAAABBCABBA-AABADBABDC-BAB-ADBAADDAABAAABAAAADDBBACDADDBBBCABDDCABAAAABBBBBBD-BBABDAADBAAACACCABBBAAACBABAAACACCACBDDACBBDABAAAABACBABBABBABDCDBD',
 'engine': 'CBDDBDBCDABCBABAABCAAADACDAAAAABCABBCCCCCBBBDABABBBBDACBA-BBBBABABBCBABBDBBBA-B-ABB-ABBBBABACBBDCDAABD',
 'systems': 'AAABABCBBBABDAABBBBA-DBCBABBDBAAAABBAC-BABBAAAACBAABBBB-BBA-BBBBBBBBAB-DCCAADBBBBBADABDBAABABA-BAABABAAACBAAAA-BBBABAAA-BBBDABDA-B',
}
AMH = dict(zip('ABCD', 'ሀለሐመ'))
NOTES = {  # (course, number): (am, en) — where the exam notes and Regulation 557/2024 differ
 ('rules', 57): ('ይህ በቆዩ የማስተማሪያ ጽሑፎች ያለው ደንብ ነው።', 'This is the rule as given in the older training notes.'),
 ('rules', 60): ('የቆዩ ጽሑፎች 6 ሰዓት ይላሉ። በደንብ ቁጥር 557/2024 ግን በከተማ ለከባድ ተሽከርካሪ 3 ሰዓት፣ ለቀላልና መካከለኛ 2 ሰዓት ነው።', 'Older notes say 6 hours. Under Regulation 557/2024 the limit in town is 3 hours for heavy and 2 hours for light and medium vehicles.'),
 ('rules', 65): ('በደንብ ቁጥር 557/2024 ቢያንስ 30 ሜትር ነው። የቆዩ ጽሑፎች 50 ሜትር ይላሉ።', 'Regulation 557/2024 says at least 30 metres. Older notes say 50 metres.'),
 ('rules', 84): ('ይህ የቆየው ደንብ ነው። በደንብ ቁጥር 557/2024 ርቀቱ 50 ሜትር ነው።', 'This is the older rule. Under Regulation 557/2024 the distance is 50 metres.'),
}
def main():
    for ck, key in KEY.items():
        for lang in ('am', 'en'):
            f = ROOT / 'questions' / lang / f'{ck}.txt'
            lines = [l for l in f.read_text().split('\n') if not l.startswith(('= ', 'note: '))]
            n = sum(l.startswith('? ') for l in lines)
            assert n == len(key), (ck, n, len(key))
            out, n, i = [], 0, 0
            while i < len(lines):
                l = lines[i]; out.append(l); i += 1
                if l.startswith('? '): n += 1
                if l.startswith('- ') and not (i < len(lines) and lines[i].startswith('- ')):
                    a = key[n - 1]
                    if a != '-': out.append('= ' + (a if lang == 'en' else AMH[a]))
                    if (ck, n) in NOTES: out.append('note: ' + NOTES[ck, n][lang == 'en'])
            f.write_text('\n'.join(out))
main()
