import json
from pathlib import Path
p = Path('index.html'); s = p.read_text(encoding='utf-8')
data = Path('tools/zad_r136_sunnah.json').read_text(encoding='utf-8')
star = Path('tools/zad_r136_star.txt').read_text().strip()
js = Path('tools/zad_r136_sunnah.js').read_text(encoding='utf-8').replace('__SUNNAH_DATA__', data).replace('__STAR__', star)
css = Path('tools/zad_r136_sunnah.css').read_text(encoding='utf-8')
# css
assert s.count('</style>') >= 1
s = s.replace('</style>', '\n' + css + '\n</style>', 1)
# view container
a = '<main class="wrap float" id="view-pod" hidden></main>'
assert s.count(a) == 1
s = s.replace(a, '<main class="wrap float" id="view-sunnah" hidden></main>\n' + a)
# home tile + card
a = '<div class="home-tiles" role="group" aria-label="اختصارات">'
assert s.count(a) == 1
tile = ('<button class="home-tile home-tile-art" id="tileSunnah" type="button" aria-controls="view-sunnah">'
        '<svg class="art" viewBox="0 0 160 130" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><defs><linearGradient id="hSn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#14473d"/><stop offset="1" stop-color="#061c18"/></linearGradient></defs>'
        '<rect width="160" height="130" fill="url(#hSn)"/><path d="' + star + '" fill="none" stroke="#e5c766" stroke-width="3" stroke-linejoin="round"/><path d="' + star + '" fill="#e5c766" opacity=".3" transform="translate(80 60) scale(.55) translate(-80 -60)"/><circle cx="80" cy="60" r="5" fill="#e5c766"/></svg>'
        '<span class="lbl">سنن يومية</span></button>')
card = ('<button class="card sn-home" id="snHomeCard" type="button" aria-label="سنة اليوم">'
        '<svg viewBox="0 0 160 120" width="52" height="52" aria-hidden="true"><path d="' + star + '" fill="none" stroke="#d6b85a" stroke-width="3" stroke-linejoin="round"/><circle cx="80" cy="60" r="6" fill="#d6b85a"/></svg>'
        '<span><span class="h">سُنَّةُ الْيَوْمِ</span><span class="t"></span><span class="s"></span></span></button>\n  ')
s = s.replace(a, a + '\n    ' + tile, 1)
v = '<section class="card verse-card" aria-label="آية">'
assert s.count(v) == 1
s = s.replace(v, card + v, 1)
# register view, titles, render hook
mark = '  window.__showView = function (n) { showView(n); };'
assert s.count(mark) == 1
s = s.replace(mark, "  views.sunnah = document.getElementById('view-sunnah');\n" + js + '\n' + mark)
a = 'zfScreens.forEach(function(a){ titles[a[0]]=a[1]; });'
assert s.count(a) == 1
s = s.replace(a, a + ' titles.sunnah = "سنن يومية";')
a = '    if (name.indexOf("zf-")===0) zfRender(name);'
assert s.count(a) == 1
s = s.replace(a, a + '\n    if (name === "sunnah" && window.__sunnahRender) window.__sunnahRender();\n    if (name === "prayer" && window.__sunnahHome) window.__sunnahHome();')
if '"zad-features-v1"];' in s:
    s = s.replace('"zad-features-v1"];', '"zad-features-v1", "zad-sunnah-v1"];', 1)
p.write_text(s, encoding='utf-8')
print('sunnah v3 installed')
