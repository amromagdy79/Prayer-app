#!/usr/bin/env python3
"""r143: slim interval picker (minutes|hours) for dua / salawat / floating reminders, compact persistent-notification settings card."""
import re, sys
p = sys.argv[1] if len(sys.argv) > 1 else "index.html"
s = open(p, encoding="utf-8").read()
n = 0
def rep(old, new, cnt=1):
    global s, n
    assert s.count(old) == cnt, "r143: expected %d of %r, found %d" % (cnt, old[:70], s.count(old))
    s = s.replace(old, new); n += 1

# ---------- CSS ----------
CSS = """
/* r143: slim interval picker */
.iv { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin: 0 0 12px; }
.iv .ivc { display: flex; align-items: center; gap: 6px; direction: rtl; }
.iv .ivstep { display: inline-flex; align-items: center; height: 34px; background: var(--card, #fff); border: 1px solid var(--line); border-radius: 10px; overflow: hidden; direction: ltr; }
.iv .ivstep button { width: 30px; height: 34px; border: 0; background: none; font-size: 18px; line-height: 1; color: var(--accent); cursor: pointer; padding: 0; }
.iv .ivstep input { width: 44px; height: 34px; border: 0; border-inline: 1px solid var(--line); text-align: center; font-size: 15px; font-weight: 800; background: none; color: inherit; padding: 0; -moz-appearance: textfield; }
.iv .ivstep input::-webkit-outer-spin-button, .iv .ivstep input::-webkit-inner-spin-button { -webkit-appearance: none; margin: 0; }
.iv .ivseg { display: inline-flex; height: 34px; box-sizing: border-box; padding: 2px; border-radius: 10px; background: rgb(15 118 110 / 0.09); }
.iv .ivseg button { border: 0; background: none; padding: 0 10px; border-radius: 8px; font-size: 12px; font-weight: 700; color: var(--accent); cursor: pointer; }
.iv .ivseg button[aria-pressed="true"] { background: var(--accent); color: #fff; }
.iv .ivdd { position: relative; width: 34px; height: 34px; border-radius: 10px; border: 1px solid var(--line); background: var(--card, #fff); color: var(--accent); font-size: 12px; text-align: center; line-height: 32px; overflow: hidden; }
.iv .ivdd select { position: absolute; inset: 0; width: 100%; height: 100%; opacity: 0; cursor: pointer; font-size: 16px; }
.iv-note { margin: -6px 0 12px; font-size: 0.75rem; color: var(--muted, #667); }
/* r143: compact persistent-notification settings card */
#pnCard { padding: 10px 14px; }
#pnCard h2 { margin: 0 0 6px; }
#pnCard > p.muted { font-size: 11px; margin: 0 0 8px; }
#pnCard .row { display: flex; align-items: center; justify-content: space-between; flex-wrap: nowrap; gap: 8px; margin: 0 0 6px !important; padding-top: 6px; border-top: 1px solid var(--line); }
#pnCard .lbl { font-size: 13px; flex: 0 0 auto; }
#pnCard .chips-grid { display: flex; flex-wrap: nowrap; gap: 4px; align-items: center; overflow: visible; }
#pnCard .chips-grid .chip-btn { flex: 0 0 auto; width: auto; min-width: 0; min-height: 0; white-space: nowrap; padding: 3px 9px; font-size: 12px; border-radius: 999px; }
#pnCard #pnColor .chip-btn.sw { width: 22px; height: 22px; padding: 0; font-size: 0; border-radius: 50%; background: var(--sw); border: 2px solid #fff; box-shadow: 0 0 0 1px rgb(0 0 0 / 0.25); }
#pnCard #pnColor .chip-btn.sw::before, #pnCard #pnColor .chip-btn.sw::after { display: none; }
#pnCard #pnColor .chip-btn.sw[aria-pressed="true"] { box-shadow: 0 0 0 2px var(--accent); }
#pnCard label.pn-custom { position: relative; width: 22px; height: 22px; padding: 0; margin: 0; flex: 0 0 auto; border-radius: 50%; overflow: hidden; font-size: 0; border: 2px solid #fff; box-shadow: 0 0 0 1px rgb(0 0 0 / 0.25); background: conic-gradient(red, yellow, lime, cyan, blue, magenta, red); }
#pnCard label.pn-custom input { position: absolute; inset: 0; width: 100%; height: 100%; opacity: 0; cursor: pointer; }
"""
rep("</style>", CSS + "</style>", s.count("</style>")) if s.count("</style>") == 1 else None
if s.count("</style>") != 1:
    i = s.index("</style>"); s = s[:i] + CSS + s[i:]; n += 1

# ---------- HTML: slim picker rows ----------
def iv(key):
    return ('<div class="iv" id="iv_%s"><span class="lbl">كل</span><div class="ivc">'
            '<div class="ivstep"><button type="button" data-d="-1" aria-label="نقصان">−</button>'
            '<input type="number" inputmode="numeric" min="1" aria-label="الفاصل بين التذكيرات"><button type="button" data-d="1" aria-label="زيادة">+</button></div>'
            '<div class="ivseg" role="group" aria-label="الوحدة"><button type="button" data-u="m">دقايق</button><button type="button" data-u="h">ساعات</button></div>'
            '<span class="ivdd" aria-hidden="false">▾<select aria-label="قيم سريعة">'
            '<option value="">قيم سريعة</option><option value="5">٥ دقايق</option><option value="10">١٠ دقايق</option><option value="15">١٥ دقيقة</option>'
            '<option value="30">٣٠ دقيقة</option><option value="45">٤٥ دقيقة</option><option value="60">ساعة</option><option value="120">ساعتين</option>'
            '<option value="180">٣ ساعات</option><option value="360">٦ ساعات</option><option value="720">١٢ ساعة</option></select></span>'
            '</div></div>') % key if False else (
            '<div class="iv" id="iv_' + key + '"><span class="lbl">كل</span><div class="ivc">'
            '<div class="ivstep"><button type="button" data-d="-1" aria-label="نقصان">−</button>'
            '<input type="number" inputmode="numeric" min="1" aria-label="الفاصل بين التذكيرات"><button type="button" data-d="1" aria-label="زيادة">+</button></div>'
            '<div class="ivseg" role="group" aria-label="الوحدة"><button type="button" data-u="m">دقايق</button><button type="button" data-u="h">ساعات</button></div>'
            '<span class="ivdd">▾<select aria-label="قيم سريعة">'
            '<option value="">قيم سريعة</option><option value="5">٥ دقايق</option><option value="10">١٠ دقايق</option><option value="15">١٥ دقيقة</option>'
            '<option value="30">٣٠ دقيقة</option><option value="45">٤٥ دقيقة</option><option value="60">ساعة</option><option value="120">ساعتين</option>'
            '<option value="180">٣ ساعات</option><option value="360">٦ ساعات</option><option value="720">١٢ ساعة</option></select></span>'
            '</div></div>')

# dua row (select) -> picker
m = re.search(r'    <div class="row" style="margin-bottom:12px">\s*<span class="lbl">كل كام ساعة</span>\s*<select class="field" id="duaHours".*?</select>\s*</div>\n', s, re.S)
assert m, "r143: duaHours row not found"
s = s[:m.start()] + "    " + iv("dua") + "\n" + s[m.end():]; n += 1
# salawat row (hidden select) -> picker
m = re.search(r'    <div class="row" hidden style="display:none" style="margin-bottom:12px">\s*<span class="lbl">كل كام دقيقة</span>\s*<select class="field" id="salMin".*?</select>\s*</div>\n', s, re.S)
assert m, "r143: salMin row not found"
s = s[:m.start()] + "    " + iv("sal") + "\n" + s[m.end():]; n += 1
# floating: picker right under the section switch
anchor = '''<input type="checkbox" id="floatOn" aria-label="تذكيرات عائمة">
        <span></span>
      </label>
    </div>
'''
rep(anchor, anchor + "    " + iv("float") + '\n    <p class="iv-note">التذكير كل أقل من ساعة ممكن يستهلك بطارية أكتر، وأندرويد ساعات بيأخّره دقيقتين تلاتة.</p>\n')

# persistent notification card id + accessible names for colour dots
rep('<section class="card" data-sg="alerts">\n    <h2 class="h">الإشعار الدائم</h2>', '<section class="card" data-sg="alerts" id="pnCard">\n    <h2 class="h">الإشعار الدائم</h2>')
def _aria(mo):
    return mo.group(1) + ' aria-label="' + mo.group(3) + '"' + mo.group(2) + mo.group(3) + '</button>'
s2 = re.sub(r'(<button class="chip-btn sw" data-v="#[0-9A-Fa-f]{6}" style="--sw:#[0-9A-Fa-f]{6}")( type="button">)([^<]+)</button>', _aria, s)
assert s2 != s, "r143: colour chips not found"
s = s2; n += 1

# ---------- state / load ----------
rep("duaOn: false, duaHours: 3,", "duaOn: false, duaHours: 3, duaMin: 180, floatMin: 60,")
rep("      if (s && [10, 15, 20, 30, 45, 60].indexOf(s.salMin) >= 0) state.salMin = s.salMin;",
    "      if (s && typeof s.salMin === \"number\" && s.salMin >= 5 && s.salMin <= 1440 && Math.floor(s.salMin) === s.salMin) state.salMin = s.salMin;")
rep("      if (s && [1, 2, 3, 6].indexOf(s.duaHours) >= 0) state.duaHours = s.duaHours;",
    "      if (s && [1, 2, 3, 6].indexOf(s.duaHours) >= 0) { state.duaHours = s.duaHours; state.duaMin = s.duaHours * 60; }\n"
    "      if (s && typeof s.duaMin === \"number\" && s.duaMin >= 5 && s.duaMin <= 1440 && Math.floor(s.duaMin) === s.duaMin) state.duaMin = s.duaMin;\n"
    "      if (s && [30, 60, 120].indexOf(s.floatEvery) >= 0) state.floatMin = s.floatEvery;\n"
    "      if (s && typeof s.floatMin === \"number\" && s.floatMin >= 5 && s.floatMin <= 1440 && Math.floor(s.floatMin) === s.floatMin) state.floatMin = s.floatMin;")

# ---------- dua logic uses minutes ----------
rep("var slot = Math.floor(nowMs / (state.duaHours * 3600000));", "var slot = Math.floor(nowMs / ((state.duaMin || 180) * 60000));")
rep("      var H = state.duaHours * 3600000;\n      var first = Math.ceil(now / H) * H;\n      for (var k = 0; k < 48 / state.duaHours; k++) {",
    "      var H = (state.duaMin || 180) * 60000;\n      var first = Math.ceil(now / H) * H;\n      for (var k = 0; k < Math.max(1, Math.min(48, Math.floor(172800000 / H))); k++) {")

# ---------- salawat / dua handlers ----------
rep('var salOnEl = document.getElementById("salOn"), salMinEl = document.getElementById("salMin");', 'var salOnEl = document.getElementById("salOn");')
rep('salOnEl.checked = state.salOn; salMinEl.value = String(state.salMin);', 'salOnEl.checked = state.salOn;')
rep('  salMinEl.addEventListener("change", function () { state.salMin = +salMinEl.value || 30; save(); render(); });\n', '')
rep('  var duaHours = document.getElementById("duaHours");\n', '')
rep('  duaHours.value = String(state.duaHours);\n', '')
rep('  duaHours.addEventListener("change", function () { state.duaHours = +duaHours.value; save(); lastDuaSlot = null; });\n', '')

# ---------- floating: interval is the user's ----------
rep("p.set({ enabled: !!state.floatOn, everyMin: 60,", "p.set({ enabled: !!state.floatOn, everyMin: Math.max(5, state.floatMin || 60),")

# ---------- picker widget ----------
WIDGET = r"""
  // ---------- r143: slim interval pickers (minutes | hours) ----------
  function ivInit(key, get, set) {
    var root = document.getElementById("iv_" + key);
    if (!root) return;
    var inp = root.querySelector("input"), segB = root.querySelectorAll(".ivseg button"), sel = root.querySelector("select");
    var unit = (get() % 60 === 0 && get() >= 60) ? "h" : "m";
    function show() {
      var v = get();
      if (unit === "h" && v % 60 !== 0) unit = "m";
      inp.value = unit === "h" ? v / 60 : v;
      segB.forEach(function (b) { b.setAttribute("aria-pressed", b.getAttribute("data-u") === unit ? "true" : "false"); });
    }
    function commit(mins) {
      mins = Math.round(mins);
      if (!(mins >= 5)) mins = 5;
      if (mins > 1440) mins = 1440;
      set(mins); show();
    }
    function fromInput() {
      var n = parseFloat(inp.value);
      if (!(n > 0)) { show(); return; }
      commit(unit === "h" ? n * 60 : n);
    }
    root.querySelectorAll(".ivstep button").forEach(function (b) {
      b.addEventListener("click", function () {
        var d = +b.getAttribute("data-d"), step = unit === "h" ? 60 : 5;
        commit(get() + d * step);
      });
    });
    inp.addEventListener("change", fromInput);
    segB.forEach(function (b) {
      b.addEventListener("click", function () {
        var u = b.getAttribute("data-u");
        if (u === unit) return;
        unit = u;
        if (unit === "h" && get() % 60 !== 0) commit(Math.max(60, Math.round(get() / 60) * 60)); else show();
      });
    });
    sel.addEventListener("change", function () {
      var v = +sel.value; sel.value = "";
      if (!v) return;
      unit = (v >= 60 && v % 60 === 0) ? "h" : "m";
      commit(v);
    });
    show();
  }
  ivInit("dua", function () { return state.duaMin || 180; }, function (m) { state.duaMin = m; state.duaHours = Math.max(1, Math.round(m / 60)); save(); lastDuaSlot = null; });
  ivInit("sal", function () { return state.salMin || 30; }, function (m) { state.salMin = m; save(); lastSalSlot = null; render(); });
  ivInit("float", function () { return state.floatMin || 60; }, function (m) { state.floatMin = m; save(); syncFloat(); });
"""
rep("  syncFloat();\n\n  // ---------- Other events ----------", "  syncFloat();\n" + WIDGET + "\n  // ---------- Other events ----------")
open(p, "w", encoding="utf-8").write(s)
print("[r143] wrote %s (%d change group(s))" % (p, n))
