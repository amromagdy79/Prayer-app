#!/usr/bin/env python3
"""r145: show الشروق as its own chip after الفجر in the home prayer strip (user request 2026-12-04: so people see when
Fajr time ends). Home screen only: الشروق never becomes the 'next prayer', never gets an adhan, and settings/reminders
are untouched. The chip is styled as a marker (amber, dashed) so it does not read as a sixth prayer."""
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "index.html"
s = open(p, encoding="utf-8").read()
n = 0
def rep(old, new, cnt=1):
    global s, n
    assert s.count(old) == cnt, "r145: expected %d of %r, found %d" % (cnt, old[:70], s.count(old))
    s = s.replace(old, new); n += 1

# 1) 6 columns + sunrise chip style (marker look, not a prayer)
rep(".pstrip{ display:grid; grid-template-columns:repeat(5,minmax(0,1fr)); gap:6px; margin:10px 0 2px; }",
    ".pstrip{ display:grid; grid-template-columns:repeat(6,minmax(0,1fr)); gap:6px; margin:10px 0 2px; }\n"
    ".pstrip .pc.sun{ background:rgb(245 158 11 / .12); border:1px dashed rgb(245 158 11 / .55); }\n"
    ".pstrip .pc.sun .pi{ color:#f59e0b; }")

# 2) sunrise icon in the strip icon map (same sunrise glyph the app already uses)
anchor_icon = """    isha: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12.5A7.5 7.5 0 1 1 11.5 5 6 6 0 0 0 19 12.5z"/><path d="M17.5 4.5l.5 1.4 1.4.5-1.4.5-.5 1.4-.5-1.4-1.4-.5 1.4-.5z"/></svg>'
  };"""
rep(anchor_icon, anchor_icon[:-4] + """,
    sunrise: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M3 18.5h18"/><path d="M7 18.5a5 5 0 0 1 10 0"/><path d="M12 7.5v-2.5"/><path d="M9.5 8l-1.5-1.5M14.5 8l1.5-1.5"/></svg>'
  };""")

# 3) home strip: include الشروق as a marker chip (never "next", dims once passed)
old_loop = """      todays.forEach(function (p) {
        if (p.k === "الشروق") return;
        var isNextP = nextP && nextP.k === p.k && nextP.t === p.t;
        var isPastP = p.t <= now.getTime() && !isNextP;
        sh += '<div class="pc' + (isNextP ? " on" : "") + (isPastP ? " past" : "") + '"><span class="pi">' + (PSTRIP_ICON[p.i] || "") + '</span><b>' + p.k + '</b><span>' + fmtHM(p.t).replace(/\\s*([صم])$/, '<em>$1</em>') + '</span></div>';
      });"""
new_loop = """      todays.forEach(function (p) {
        var isSun = p.k === "الشروق";
        var isNextP = !isSun && nextP && nextP.k === p.k && nextP.t === p.t;
        var isPastP = p.t <= now.getTime() && !isNextP;
        sh += '<div class="pc' + (isSun ? " sun" : "") + (isNextP ? " on" : "") + (isPastP ? " past" : "") + '"><span class="pi">' + (PSTRIP_ICON[p.i] || "") + '</span><b>' + p.k + '</b><span>' + fmtHM(p.t).replace(/\\s*([صم])$/, '<em>$1</em>') + '</span></div>';
      });"""
rep(old_loop, new_loop)

open(p, "w", encoding="utf-8").write(s)
print("r145: %d replacements (shuruq chip on home strip)" % n)
