from pathlib import Path
p=Path('index.html');s=p.read_text();mark='  // ---------- Welcome, prayer adjustments, backup ----------'
assert s.count(mark)==1
s=s.replace(mark,Path('tools/zad_r133_web.js').read_text()+'\n'+mark);p.write_text(s)
