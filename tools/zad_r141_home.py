#!/usr/bin/env python3
# r141: the home shortcuts become a 4x2 grid. Row one (right to left): فرسان الفجر, سنن يومية,
# زاد المعرفة, مسار الختمة. Row two: القبلة, أثر آية, القرآن الكريم, يومك في زاد المؤمن.
# Ordering is done with CSS `order`, so the markup and every existing handler stay untouched.
import sys

CSS = """
/* r141: home shortcuts 4 x 2 (khatma + زاد المعرفة in the first row) */
.home-tiles{grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:8px}
.home-tiles .home-tile{grid-column:span 1!important;min-height:0}
.home-tiles .home-tile.home-tile-art{height:104px}
.home-tiles .home-tile .lbl{font-size:12.5px;padding:14px 6px 5px}
#tileFajr{order:1}
#tileSunnah{order:2}
#tileZm{order:3}
#tileKhatma{order:4}
#tileQibla{order:5}
#tileAthar{order:6}
#tileQuran{order:7}
#tileYomak{order:8}
#tileSira{order:9}
"""

def main(path):
    s = open(path, encoding="utf-8").read()
    assert "r141: home shortcuts 4 x 2" not in s, "r141 home already applied"
    assert s.count("</head>") == 1, "expected exactly one </head>"
    assert 'id="tileKhatma"' in s, "the khatma tile is missing: r140 must run before r141"
    assert 'id="tileAthar"' in s and 'id="tileZm"' in s and 'id="tileQuran"' in s, "home tiles missing"
    s = s.replace("</head>", "<style>" + CSS + "</style>\n</head>", 1)
    open(path, "w", encoding="utf-8").write(s)
    print("r141 home: 4x2 grid applied")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "index.html")
