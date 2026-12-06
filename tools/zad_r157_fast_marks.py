# -*- coding: utf-8 -*-
# r157: fasting marks and season starts on the achievements calendar.
# fasting: Mon/Thu, the white days 13-15, Tasua and Ashura, Arafah, the six of Shawwal.
# season: 1 Ramadan and 1 Rajab. No fasting mark on the two Eids or the days of Tashreeq.
import io, sys

p = sys.argv[1] if len(sys.argv) > 1 else "index.html"
src = io.open(p, encoding="utf-8").read()
missed = []
n_edit = [0]


def rep(tag, old, new, count=1):
    global src
    n = src.count(old)
    if n != count:
        missed.append("%s (found %d, want %d)" % (tag, n, count))
        return
    src = src.replace(old, new)
    n_edit[0] += 1


CSS = u"""
/* r157: quiet marks on the calendar cells, they never fill the cell */
.cal-grid .cal-day{position:relative}
.cal-grid .cal-day.fast::after{content:"";position:absolute;left:50%;transform:translateX(-50%);bottom:3px;width:4px;height:4px;border-radius:50%;background:var(--gold,#d4af6a);opacity:.95}
.cal-grid .cal-day.season::before{content:"";position:absolute;inset-inline-start:4px;top:4px;width:6px;height:6px;border-radius:50%;border:1.5px solid var(--accent-2,#7fd7c4);background:transparent}
.cal-grid .cal-day.fast i{margin-bottom:6px}
.cal-keys{display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center;font-size:.74rem;margin:8px 0 0;color:var(--muted)}
.cal-keys span{display:inline-flex;align-items:center;gap:5px}
.cal-keys i{width:7px;height:7px;border-radius:50%;display:inline-block;font-style:normal}
.cal-keys .k-fast{background:var(--gold,#d4af6a)}
.cal-keys .k-season{border:1.5px solid var(--accent-2,#7fd7c4);width:6px;height:6px;background:transparent}
"""

MARK_JS = u"""      var dow = cellDate.getUTCDay();
      var eid = (hm === 10 && d === 1) || (hm === 12 && d >= 10 && d <= 13);
      var isFast = !eid && (dow === 1 || dow === 4 || (d >= 13 && d <= 15) || (hm === 1 && (d === 9 || d === 10)) || (hm === 12 && d === 9) || (hm === 10 && d >= 2 && d <= 7));
      var isSeason = (hm === 9 && d === 1) || (hm === 7 && d === 1);
"""

CLS_OLD = u'      btn.className = "cal-day l" + dayLevel(v) + (key === todayKey ? " today" : "") + (key > todayKey ? " future" : "") + (key === selDay ? " sel" : "");'
CLS_NEW = MARK_JS + u'      btn.className = "cal-day l" + dayLevel(v) + (key === todayKey ? " today" : "") + (key > todayKey ? " future" : "") + (key === selDay ? " sel" : "") + (isFast ? " fast" : "") + (isSeason ? " season" : "");'

KEYS_ANCHOR = u'    <p class="muted" id="calSum" style="margin-top:10px"></p>'
KEYS_NEW = u'''    <p class="cal-keys" id="calKeys"><span><i class="k-fast"></i> صيام سُنّة</span><span><i class="k-season"></i> بداية شهر (رمضان · رجب)</span></p>
    <p class="muted" id="calSum" style="margin-top:10px"></p>'''

rep("cal-mark-js", CLS_OLD, CLS_NEW)
rep("cal-keys-markup", KEYS_ANCHOR, KEYS_NEW)
rep("cal-mark-css", u"</head>", u"<style>" + CSS + u"</style>\n</head>")

io.open(p, "w", encoding="utf-8").write(src)
if missed:
    print("r157: FAILED -> " + "; ".join(missed))
    sys.exit(1)
print("r157: %d edits applied" % n_edit[0])
