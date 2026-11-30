from pathlib import Path
p = Path('index.html'); s = p.read_text(encoding='utf-8')
old = "var zfAnchor=document.getElementById('mqHome');zfAnchor.parentNode.parentNode.insertBefore(zfHome,zfAnchor.parentNode);"
assert s.count(old) == 1, 'r134 anchor not found'
js = Path('tools/zad_r137_yomak_move.js').read_text(encoding='utf-8')
s = s.replace(old, js)
assert s.count('</style>') >= 1
s = s.replace('</style>', '\n' + Path('tools/zad_r137_yomak_move.css').read_text(encoding='utf-8') + '\n</style>', 1)
p.write_text(s, encoding='utf-8')
print('five feature buttons moved into yomak')
