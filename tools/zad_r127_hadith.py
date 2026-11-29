import json, base64, sys
p = sys.argv[1]
new = json.loads(base64.b64decode(open('tools/zad_r127_hadith.b64').read()).decode('utf-8'))
src = open(p, encoding='utf-8').read().split('\n')
pre = '<script>window.ZAID_LIB='
i = [k for k, l in enumerate(src) if l.startswith(pre)]
assert len(i) == 1
l = src[i[0]]
o, end = json.JSONDecoder().raw_decode(l[len(pre):])
tail = l[len(pre) + end:]
h = o['hadith']
olds = [x for x in h if not x['id'].startswith('arb')]
arbs = [x for x in h if x['id'].startswith('arb')]
have = {x['id'] for x in arbs}
add = [e for e in new if e['id'] not in have]
arbs += add
arbs.sort(key=lambda x: int(x['id'][3:]))
o['hadith'] = arbs + olds
src[i[0]] = pre + json.dumps(o, ensure_ascii=False, separators=(',', ':')) + tail
open(p, 'w', encoding='utf-8').write('\n'.join(src))
print('hadith merged: added', len(add), 'total', len(o['hadith']))
assert len(o['hadith']) == 44
