# -*- coding: utf-8 -*-
# r156: the achievements calendar reads hijri first and gregorian second.
# Hijri month and year in the heading, gregorian range underneath, hijri day
# as the main number in every cell with the gregorian day small under it.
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


def cut(tag, start_marker, end_marker, new):
    global src
    i = src.find(start_marker)
    if i < 0:
        missed.append(tag + " (start not found)")
        return
    j = src.find(end_marker, i)
    if j < 0:
        missed.append(tag + " (end not found)")
        return
    j += len(end_marker)
    src = src[:i] + new + src[j:]
    n_edit[0] += 1


CSS = u"""
/* r156: achievements calendar reads hijri first, gregorian second */
.cal-title{font-size:1.3rem;font-weight:800;line-height:1.35}
.cal-sub{font-size:.8rem;margin-top:3px}
.cal-grid .cal-day{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:0;line-height:1.05;padding:4px 0}
.cal-grid .cal-day b{font-size:.95rem;font-weight:800}
.cal-grid .cal-day i{font-style:normal;font-size:.56rem;font-weight:600;opacity:.62;margin-top:2px}
.cal-grid .cal-day.l3 i,.cal-grid .cal-day.l4 i{opacity:.85}
"""

CAL_STATE_OLD = u"  var calCur = null;      // { y, m } month shown in the calendar box"

CAL_STATE_NEW = u"""  var calCur = null;      // { hy, hm } hijri month shown in the calendar box
  var HIJRI_PARTS = new Intl.DateTimeFormat("en-u-ca-islamic-umalqura", { day: "numeric", month: "numeric", year: "numeric", timeZone: "UTC" });
  var HIJRI_TITLE = new Intl.DateTimeFormat("ar-SA-u-ca-islamic-umalqura", { month: "long", year: "numeric", timeZone: "UTC" });
  var HIJRI_FULL = new Intl.DateTimeFormat("ar-SA-u-ca-islamic-umalqura", { weekday: "long", day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
  function hijriYMD(dt) {
    var o = {}, p = HIJRI_PARTS.formatToParts(new Date(dt.getTime() + state.hijriShift * 86400000));
    for (var i = 0; i < p.length; i++) o[p[i].type] = p[i].value;
    return { y: +o.year, m: +o.month, d: +o.day };
  }
  function utcNoon(dt) { return new Date(Date.UTC(dt.getUTCFullYear(), dt.getUTCMonth(), dt.getUTCDate(), 12)); }
  function hijriMonthStart(hy, hm) {
    var base = utcNoon(new Date());
    var h0 = hijriYMD(base);
    var months = (hy - h0.y) * 12 + (hm - h0.m);
    var guess = new Date(base.getTime() + Math.round(months * 29.530588) * 86400000 - (h0.d - 1) * 86400000);
    for (var k = -9; k <= 9; k++) {
      var t = utcNoon(new Date(guess.getTime() + k * 86400000));
      var h = hijriYMD(t);
      if (h.y === hy && h.m === hm && h.d === 1) return t;
    }
    return utcNoon(guess);
  }
  function hijriMonthLen(hy, hm, start) {
    for (var i = 29; i <= 31; i++) {
      var h = hijriYMD(new Date(start.getTime() + i * 86400000));
      if (h.y !== hy || h.m !== hm) return i;
    }
    return 30;
  }"""

HEAD_NEW = u"""    var hToday = hijriYMD(utcNoon(nowC));
    if (!calCur) calCur = { hy: hToday.y, hm: hToday.m };
    var hy = calCur.hy, hm = calCur.hm;
    var hStart = hijriMonthStart(hy, hm);
    var hLen = hijriMonthLen(hy, hm, hStart);
    var hEnd = new Date(hStart.getTime() + (hLen - 1) * 86400000);

    document.getElementById("calTitle").textContent = HIJRI_TITLE.format(new Date(hStart.getTime() + state.hijriShift * 86400000));
    var gDay = new Intl.DateTimeFormat("ar-EG", { day: "numeric", month: "long", timeZone: "UTC" });
    var gYear = new Intl.DateTimeFormat("ar-EG", { year: "numeric", timeZone: "UTC" });
    document.getElementById("calHijri").textContent = gDay.format(hStart) + " – " + gDay.format(hEnd) + " " + gYear.format(hEnd);"""

GRID_NEW = u"""    var grid = document.getElementById("calGrid");
    grid.innerHTML = "";
    var perfect = 0;
    var firstDow = hStart.getUTCDay();
    for (var b = 0; b < firstDow; b++) {
      var blank = document.createElement("span");
      blank.className = "cal-blank";
      grid.appendChild(blank);
    }
    for (var d = 1; d <= hLen; d++) {
      var cellDate = new Date(hStart.getTime() + (d - 1) * 86400000);
      var key = cairoDayKey(cellDate);
      var v = stats[key];
      if (v && v.p === 5) perfect++;
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "cal-day l" + dayLevel(v) + (key === todayKey ? " today" : "") + (key > todayKey ? " future" : "") + (key === selDay ? " sel" : "");
      var bH = document.createElement("b");
      bH.textContent = arNum(d);
      var bG = document.createElement("i");
      bG.textContent = arNum(cellDate.getUTCDate());
      btn.appendChild(bH);
      btn.appendChild(bG);
      btn.setAttribute("aria-label", key);
      btn.addEventListener("click", function (k) { return function () { selDay = k; renderStats(); }; }(key));
      grid.appendChild(btn);
    }"""

STEP_NEW = u"""    var t = calCur.hm + delta;
    calCur = { hy: calCur.hy + Math.floor((t - 1) / 12), hm: ((t - 1) % 12 + 12) % 12 + 1 };"""

DETAIL_NEW = u"""    var title = document.createElement("h3");
    title.textContent = HIJRI_FULL.format(new Date(dt.getTime() + state.hijriShift * 86400000));
    box.appendChild(title);
    var hj = document.createElement("p");
    hj.className = "muted";
    hj.textContent = new Intl.DateTimeFormat("ar-EG", { weekday: "long", day: "numeric", month: "long", year: "numeric", timeZone: "UTC" }).format(dt);
    box.appendChild(hj);"""

# 1) hijri helpers and the hijri month cursor
rep("cal-state", CAL_STATE_OLD, CAL_STATE_NEW)

# 2) heading: hijri month and year large, gregorian range small
cut("cal-head",
    u'    if (!calCur) calCur = { y: +todayKey.slice(0, 4), m: +todayKey.slice(5, 7) - 1 };',
    u'    document.getElementById("calHijri").textContent = fmtHijri.format(new Date(_hB.getTime() + state.hijriShift * 86400000));',
    HEAD_NEW)

# 3) grid: hijri days, gregorian day small under each number
cut("cal-grid",
    u'    var grid = document.getElementById("calGrid");',
    u'      grid.appendChild(btn);\n    }',
    GRID_NEW)

# 4) month arrows step hijri months
cut("cal-step",
    u'    var t = calCur.m + delta;',
    u'    calCur = { y: calCur.y + Math.floor(t / 12), m: ((t % 12) + 12) % 12 };',
    STEP_NEW)

# 5) day detail: hijri first, gregorian underneath
cut("cal-detail",
    u'    var title = document.createElement("h3");\n    title.textContent = new Intl.DateTimeFormat("ar-EG"',
    u'    box.appendChild(hj);',
    DETAIL_NEW)

# 6) styles
rep("css", u"</head>", u"<style>" + CSS + u"</style>\n</head>")

# 7) the month arrows had no click handler at all: wire them to the hijri step
rep("cal-arrows",
    u'  function renderDay(key) {',
    u'  document.getElementById("calNext").addEventListener("click", function () { shiftMonth(1); });\n'
    u'  document.getElementById("calPrev").addEventListener("click", function () { shiftMonth(-1); });\n'
    u'  function renderDay(key) {')

io.open(p, "w", encoding="utf-8").write(src)
if missed:
    print("r156: FAILED -> " + "; ".join(missed))
    sys.exit(1)
print("r156: %d edits applied" % n_edit[0])
