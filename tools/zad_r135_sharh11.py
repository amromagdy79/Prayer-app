import json, sys
from pathlib import Path
p = Path('index.html')
src = p.read_text(encoding='utf-8')
lines = src.split('\n')
new = json.loads(Path('tools/zad_r135_sharh11.json').read_text(encoding='utf-8'))
by = {(e['t'], e['src']): e for e in new}
dec = json.JSONDecoder()
hit = set()
changed_lines = []
for i, l in enumerate(lines):
    if 'HADITH_NEW' not in l:
        continue
    if l.lstrip().startswith('var HADITH_NEW = ['):
        pre = l[:l.index('[')]
    elif l.startswith('HADITH_NEW = HADITH_NEW.concat(['):
        pre = l[:l.index('[')]
    else:
        continue
    j = l.index('[')
    arr, end = dec.raw_decode(l[j:])
    tail = l[j + end:]
    touched = 0
    for o in arr:
        e = by.get((o['t'], o['src']))
        if not e:
            continue
        hs = [s['h'] for s in o['sections']]
        assert hs == ['نص الحديث', 'الراوي', 'التخريج', 'درجة الحديث'], hs
        old = json.dumps(o, ensure_ascii=False)
        text = o['sections'][0]
        rest = o['sections'][1:]
        add = [
            {'h': 'الموقف وسبب الورود', 'p': e['sabab']},
            {'h': 'الشرح', 'p': e['sharh']},
            {'h': 'مصدر الشرح', 'p': e['source']},
        ]
        o['sections'] = [text] + add + rest
        assert o['src'] == e['src']
        hit.add((e['t'], e['src']))
        touched += 1
    if touched:
        lines[i] = pre + json.dumps(arr, ensure_ascii=False) + tail
        changed_lines.append(i)
assert len(hit) == len(by), (len(hit), len(by))
p.write_text('\n'.join(lines), encoding='utf-8')
print('hadith sharh added for', len(hit), 'entries on lines', [x + 1 for x in changed_lines])
