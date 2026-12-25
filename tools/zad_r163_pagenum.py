# r163: the Mushaf page-number strip 26px -> 18px, with the freed 8px kept as
# bottom space inside the text column. The printed page keeps its text block at
# exactly 42 -> 772 and the glyph size never changes: the strip is a flex
# sibling, so shrinking it alone would stretch the text block to 738.
# The medallion is drawn at a true 17px (not a scaled 24px) so the gold ring
# stays crisp.
import sys

path = sys.argv[1] if len(sys.argv) > 1 else "index.html"
s = open(path, encoding="utf-8").read()

EDITS = [
    ("body.mq-px #mqText .pxf { flex: none; height: 26px;",
     "body.mq-px #mqText .pxf { flex: none; height: 18px;",
     "strip 26 -> 18"),
    ("body.mq-px #mqText .pxf b { min-width: 24px; height: 24px;",
     "body.mq-px #mqText .pxf b { width: 17px; min-width: 17px; height: 17px; font-size: 9px; padding: 0;",
     "medallion 24 -> 17 (true size)"),
    ("body.mq-px #mqText { display: flex; flex-direction: column; height: 100%; "
     "font-size: 16px; line-height: 1; font-weight: 400; padding: 0; text-align: start; }",
     "body.mq-px #mqText { display: flex; flex-direction: column; height: 100%; "
     "font-size: 16px; line-height: 1; font-weight: 400; padding: 0 0 8px; text-align: start; }",
     "8px bottom space in the text column"),
]

for old, new, why in EDITS:
    n = s.count(old)
    assert n == 1, "r163 %s: expected 1 occurrence, found %d" % (why, n)
    s = s.replace(old, new)

open(path, "w", encoding="utf-8").write(s)
print("r163 ok: page-number strip 18px, medallion 17px, 8px bottom space")
