#!/usr/bin/env python3
"""r149: what Amro reported on b168, built the way he asked for it.

1. The permanent notification's colour row ran outside its card (and off the screen): let it wrap.
2. The «الإشعار الدائم» settings card held too much: the whole body collapses behind one compact row.
3. The adhkar reminder time used the phone's own time widget, which renders washed out inside the app:
   the app's own picker instead (hour / minute / am-pm).
4. The «صلاحيات التنبيه في وقته» card is gone (he does not want it). The app asks for the exact-alarm
   permission itself the first time it schedules, and if it is refused the prayer-times screen shows
   one row that opens the system screen again.
5. A native adhan opens the adhan screen through a full-screen intent: the route "adhan:<name>" shows it.
"""
import re
import sys

p = sys.argv[1] if len(sys.argv) > 1 else "index.html"
s = open(p, encoding="utf-8").read()
n = 0


def rep(old, new, why, count=1):
    global s, n
    got = s.count(old)
    assert got == count, "r149 %s: expected %d occurrence(s), found %d" % (why, count, got)
    s = s.replace(old, new)
    n += 1


# ---------- 1. the colour row stays inside the card ----------
rep(
    "#pnCard .chips-grid { display: flex; flex-wrap: nowrap; gap: 4px; align-items: center; overflow: visible; }",
    "#pnCard .chips-grid { display: flex; flex-wrap: wrap; gap: 6px 4px; align-items: center; justify-content: flex-start; max-width: 100%; overflow: visible; }",
    "colour row wrap",
)

# ---------- 1b. the two buttons on the adhan screen swap sides ----------
# He asked for the − and the ✕ the other way round: the ✕ (stop) is the outer one now.
_old_btns = (
    '    <button class="as-btn" id="asMin" type="button" aria-label="\u0625\u062e\u0641\u0627\u0621 \u0627\u0644\u0634\u0627\u0634\u0629 \u0648\u0627\u0644\u0623\u0630\u0627\u0646 \u0634\u063a\u0651\u0627\u0644">\u2212</button>\n'
    '    <button class="as-btn as-x" id="asClose" type="button" aria-label="\u0625\u064a\u0642\u0627\u0641 \u0627\u0644\u0623\u0630\u0627\u0646">\u2715</button>'
)
_new_btns = (
    '    <button class="as-btn as-x" id="asClose" type="button" aria-label="\u0625\u064a\u0642\u0627\u0641 \u0627\u0644\u0623\u0630\u0627\u0646">\u2715</button>\n'
    '    <button class="as-btn" id="asMin" type="button" aria-label="\u0625\u062e\u0641\u0627\u0621 \u0627\u0644\u0634\u0627\u0634\u0629 \u0648\u0627\u0644\u0623\u0630\u0627\u0646 \u0634\u063a\u0651\u0627\u0644">\u2212</button>'
)
rep(_old_btns, _new_btns, "adhan screen buttons swapped")

# ---------- 2. the notification card collapses to one row ----------
rep(
    """  <section class="card" data-sg="alerts" id="pnCard">
    <h2 class="h">الإشعار الدائم</h2>
    <p class="muted" style="margin-bottom:10px">الإشعار اللي بيفضل ظاهر فوق بالوقت المتبقي للصلاة القادمة.</p>
    <div class="row" style="margin-bottom:10px"><span class="lbl">الشكل</span>""",
    """  <section class="card" data-sg="alerts" id="pnCard">
    <button class="z-row pn-head" id="pnHead" type="button" aria-expanded="false" aria-controls="pnBody">
      <span class="z-k">الإشعار الدائم</span>
      <span class="z-v" id="pnSummary"></span>
      <span class="z-ch" id="pnChev" aria-hidden="true">‹</span>
    </button>
    <div id="pnBody" hidden>
    <div class="row" style="margin-bottom:10px"><span class="lbl">الشكل</span>""",
    "notification card head",
)
rep(
    """<label class="pn-custom">لون مخصص <input type="color" id="pnCustom" value="#0F766E" aria-label="لون مخصص للإشعار"></label></div></div>""",
    """<label class="pn-custom">لون مخصص <input type="color" id="pnCustom" value="#0F766E" aria-label="لون مخصص للإشعار"></label></div></div>
    </div>""",
    "notification card body close",
)

# ---------- 3. our own time picker instead of the phone's time widget ----------
rep(
    '<input class="field" type="time" id="morningRemTime" value="06:30" aria-label="وقت أذكار الصباح">',
    '<button class="field tpick" type="button" id="morningRemTime" data-time="06:30" aria-label="وقت أذكار الصباح">6:30 ص</button>',
    "morning time field",
)
rep(
    '<input class="field" type="time" id="eveningRemTime" value="17:00" aria-label="وقت أذكار المساء">',
    '<button class="field tpick" type="button" id="eveningRemTime" data-time="17:00" aria-label="وقت أذكار المساء">5:00 م</button>',
    "evening time field",
)
rep(
    """  [["morningRemOn", "morningRemTime", "morningRemOn", "morningRemTime"], ["eveningRemOn", "eveningRemTime", "eveningRemOn", "eveningRemTime"]].forEach(function (k) {
    var on = document.getElementById(k[0]), tm = document.getElementById(k[1]);
    on.checked = !!state[k[2]]; tm.value = state[k[3]];
    on.addEventListener("change", function () { state[k[2]] = on.checked; save(); scheduleSync(); if (on.checked) askPerm(); });
    tm.addEventListener("change", function () { state[k[3]] = tm.value || state[k[3]]; save(); scheduleSync(); });
  });""",
    """  [["morningRemOn", "morningRemTime", "morningRemOn", "morningRemTime"], ["eveningRemOn", "eveningRemTime", "eveningRemOn", "eveningRemTime"]].forEach(function (k) {
    var on = document.getElementById(k[0]), tm = document.getElementById(k[1]);
    on.checked = !!state[k[2]];
    tpickSet(tm, state[k[3]]);
    on.addEventListener("change", function () { state[k[2]] = on.checked; save(); scheduleSync(); if (on.checked) askPerm(); });
    tm.addEventListener("click", function () {
      tpickOpen(tm, function (v) { state[k[3]] = v; tpickSet(tm, v); save(); scheduleSync(); });
    });
  });""",
    "morning/evening wiring",
)

# ---------- 4. no permission card: one row in the prayer-times screen instead ----------
rep(
    """    <div class="card" style="margin-bottom:12px">
      <button class="btn ghost" id="remExactBtn" type="button" style="width:100%;margin-top:10px">صلاحيات التنبيه في وقته</button>
      <p class="muted" id="remState" style="margin-top:10px;font-size:0.85rem"></p>
    </div>
""",
    "",
    "permission card removed",
)
rep(
    """    <p class="muted" id="zMethod" style="margin-top:10px"></p>""",
    """    <p class="muted" id="zMethod" style="margin-top:10px"></p>
    <button class="z-row" id="exactLine" type="button" hidden>
      <span class="z-k">التنبيه في وقته</span>
      <span class="z-v" id="exactTxt">مش مسموح — التنبيهات ممكن تتأخر</span>
      <span class="z-ch" aria-hidden="true">‹</span>
    </button>""",
    "exact-alarm row in prayer times",
)
rep(
    """  (function () {
    var st = document.getElementById("remState");
    function line() {
      if (!st) return;
      var AN = anPlugin();
      if (!AN || !AN.reminderState) { st.textContent = "التنبيهات دي شغالة في نسخة الأندرويد بس."; return; }
      AN.reminderState().then(function (r) {
        var bad = [];
        if (!r.notif) bad.push("الإشعارات مقفولة من إعدادات الموبايل");
        if (!r.exact) bad.push("التنبيه في وقته مقفول من إعدادات الموبايل");
        if (!r.battery) bad.push("التطبيق مش مستثنى من توفير الطاقة");
        st.textContent = bad.length ? "محتاج تظبيط: " + bad.join(" · ") : "التنبيهات مظبوطة على الجهاز ✓";
        st.style.color = bad.length ? "#b3261e" : "";
      }).catch(function () {});
    }
    var ex = document.getElementById("remExactBtn");
    if (ex) ex.addEventListener("click", function () { var AN = anPlugin(); if (AN && AN.openExactAlarms) AN.openExactAlarms().catch(function () {}); });
    var sv = document.getElementById("settings");
    if (sv) sv.addEventListener("pointerdown", function () { setTimeout(line, 600); });
    document.addEventListener("visibilitychange", function () { if (!document.hidden) line(); });
    setTimeout(line, 1200);
  })();""",
    """  // r149: the app asks for "التنبيه في وقته" itself once, and only the prayer-times screen mentions it
  function zadOpenExact() {
    var AN = anPlugin();
    if (AN && AN.openExactAlarms) { try { AN.openExactAlarms().catch(function () {}); } catch (e) {} }
  }
  function zadExactLine() {
    var AN = anPlugin(), row = document.getElementById("exactLine"), txt = document.getElementById("exactTxt");
    if (!AN || !AN.reminderState || !row) return;
    AN.reminderState().then(function (r) {
      row.hidden = !!r.exact;
      if (txt && !r.exact) txt.textContent = r.notif ? "مش مسموح — التنبيهات ممكن تتأخر" : "الإشعارات مقفولة من إعدادات الموبايل";
    }).catch(function () {});
  }
  function zadAskExactOnce() {
    try { if (localStorage.getItem("zadExactAsked") === "1") return; } catch (e) { return; }
    var AN = anPlugin();
    if (!AN || !AN.reminderState || !state.welcomed) return;
    AN.reminderState().then(function (r) {
      try { localStorage.setItem("zadExactAsked", "1"); } catch (e) {}
      if (!r.exact) zadOpenExact();
    }).catch(function () {});
  }
  (function () {
    var row = document.getElementById("exactLine");
    if (row) row.addEventListener("click", zadOpenExact);
    var sv = document.getElementById("settings");
    if (sv) sv.addEventListener("pointerdown", function () { setTimeout(zadExactLine, 600); });
    document.addEventListener("visibilitychange", function () { if (!document.hidden) zadExactLine(); });
    setTimeout(zadExactLine, 1200);
  })();""",
    "permission wiring",
)

# ---------- 5. the adhan screen opens from the native adhan too ----------
rep(
    """      } else if (r === "mushaf:kahf") {
        showView("mushaf");
        goPage(293);                   // سورة الكهف — page 293 in the app's own mushaf index
      }""",
    """      } else if (r === "mushaf:kahf") {
        showView("mushaf");
        goPage(293);                   // سورة الكهف — page 293 in the app's own mushaf index
      } else if (r.indexOf("adhan:") === 0) {
        // r149: a real adhan opened the app through the full-screen notification
        adhanScreenShow(r.slice(6) || "الأذان", Date.now(), "native");
      }""",
    "adhan route",
)

# ---------- 6. ask for the exact-alarm permission from the scheduling path ----------
rep(
    """  function scheduleSync() {
    clearTimeout(syncTimer);
    syncTimer = setTimeout(function () { syncNative(); updatePersistent(); }, 800);
  }""",
    """  function scheduleSync() {
    clearTimeout(syncTimer);
    try { if (typeof zadAskExactOnce === "function") zadAskExactOnce(); } catch (e) {}
    syncTimer = setTimeout(function () { syncNative(); updatePersistent(); }, 800);
  }""",
    "scheduleSync exact ask",
)

# ---------- early block: picker engine + styles (before the main script) ----------
early = """<style id="r149css">
.pn-head { width: 100%; }
.iv { flex-wrap: wrap; }
.iv .ivc { flex-wrap: wrap; min-width: 0; row-gap: 6px; justify-content: flex-start; }
.iv .ivstep { flex: 0 0 auto; }
.iv .ivstep input { min-width: 0; }
.iv .ivseg { flex: 0 1 auto; min-width: 0; }
.iv .ivseg button { padding: 0 8px; }
.iv .ivdd { flex: 0 0 auto; }
#pnBody { margin-top: 10px; }
#pnSummary { font-size: 0.82rem; font-weight: 600; color: var(--muted); text-align: end; min-width: 0; }
#pnCard .chips-grid { gap: 6px 4px; }
button.field.tpick { display: inline-flex; align-items: center; justify-content: center; gap: 6px; min-width: 104px; max-width: 132px; padding: 10px 12px; font-weight: 700; font-variant-numeric: tabular-nums; color: var(--ink); background: var(--surface-2); border: 1px solid var(--line); border-radius: 12px; cursor: pointer; }
.tpick-wrap { position: fixed; inset: 0; z-index: 9999; background: rgb(0 0 0 / 0.55); display: flex; align-items: center; justify-content: center; padding: 18px; }
.tpick-wrap[hidden] { display: none; }
.tpick-card { width: 100%; max-width: 330px; background: var(--surface); color: var(--ink); border: 1px solid var(--line); border-radius: 18px; padding: 16px; box-shadow: 0 18px 50px rgb(0 0 0 / 0.35); }
.tpick-t { font-weight: 700; margin-bottom: 12px; text-align: center; }
.tpick-cols { display: grid; grid-template-columns: 1fr 1fr 0.9fr; gap: 8px; margin-bottom: 14px; }
.tpick-col { display: flex; flex-direction: column; gap: 6px; font-size: 0.8rem; color: var(--muted); min-width: 0; }
.tpick-col select { width: 100%; min-width: 0; text-align: center; padding: 10px 4px; background: var(--surface-2); color: var(--ink); border: 1px solid var(--line); border-radius: 12px; font: inherit; font-size: 1rem; }
.tpick-btns { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
.tpick-btns .btn { min-width: 0; }
</style>
<script>
/* r149: the app's own time picker — the phone's time widget renders washed out inside the app */
var tpickEl = null, tpickCb = null;
function tpickFmt(v) {
  var p = String(v || "06:30").split(":");
  var h = parseInt(p[0], 10) || 0, m = parseInt(p[1], 10) || 0;
  var h12 = h % 12; if (h12 === 0) h12 = 12;
  return h12 + ":" + (m < 10 ? "0" + m : m) + " " + (h >= 12 ? "م" : "ص");
}
function tpickSet(btn, v) {
  if (!btn) return;
  btn.setAttribute("data-time", v || "06:30");
  btn.textContent = tpickFmt(v);
}
function tpickClose() { if (tpickEl) tpickEl.hidden = true; tpickCb = null; }
function tpickBuild() {
  if (tpickEl) return tpickEl;
  var d = document.createElement("div");
  d.id = "tpickWrap"; d.className = "tpick-wrap"; d.hidden = true;
  d.innerHTML = '<div class="tpick-card" role="dialog" aria-modal="true" aria-label="اختر الوقت">'
    + '<div class="tpick-t">اختر الوقت</div>'
    + '<div class="tpick-cols">'
    + '<label class="tpick-col"><span>الساعة</span><select id="tpickH"></select></label>'
    + '<label class="tpick-col"><span>الدقيقة</span><select id="tpickM"></select></label>'
    + '<label class="tpick-col"><span>الفترة</span><select id="tpickA"><option value="am">ص</option><option value="pm">م</option></select></label>'
    + '</div>'
    + '<div class="tpick-btns"><button class="btn" type="button" id="tpickOk">تم</button><button class="btn ghost" type="button" id="tpickNo">إلغاء</button></div>'
    + '</div>';
  document.body.appendChild(d);
  var h = d.querySelector("#tpickH"), m = d.querySelector("#tpickM"), a = d.querySelector("#tpickA");
  var i, j;
  for (i = 1; i <= 12; i++) h.insertAdjacentHTML("beforeend", '<option value="' + i + '">' + i + '</option>');
  for (j = 0; j < 60; j += 5) m.insertAdjacentHTML("beforeend", '<option value="' + j + '">' + (j < 10 ? "0" + j : j) + '</option>');
  d.querySelector("#tpickNo").addEventListener("click", tpickClose);
  d.addEventListener("click", function (e) { if (e.target === d) tpickClose(); });
  d.querySelector("#tpickOk").addEventListener("click", function () {
    var hh = parseInt(h.value, 10) % 12;
    if (a.value === "pm") hh += 12;
    var mm = parseInt(m.value, 10) || 0;
    var v = (hh < 10 ? "0" + hh : hh) + ":" + (mm < 10 ? "0" + mm : mm);
    var cb = tpickCb;
    tpickClose();
    if (cb) cb(v);
  });
  tpickEl = d;
  return d;
}
function tpickOpen(btn, cb) {
  var d = tpickBuild();
  var v = (btn && btn.getAttribute("data-time")) || "06:30";
  var p = v.split(":"), h = parseInt(p[0], 10) || 0, m = parseInt(p[1], 10) || 0;
  var h12 = h % 12; if (h12 === 0) h12 = 12;
  var hs = d.querySelector("#tpickH"), ms = d.querySelector("#tpickM"), as = d.querySelector("#tpickA");
  var found = false, k;
  for (k = 0; k < ms.options.length; k++) { if (parseInt(ms.options[k].value, 10) === m) found = true; }
  if (!found) ms.insertAdjacentHTML("beforeend", '<option value="' + m + '">' + (m < 10 ? "0" + m : m) + '</option>');
  hs.value = String(h12); ms.value = String(m); as.value = h >= 12 ? "pm" : "am";
  tpickCb = cb;
  d.hidden = false;
}
</script>
"""
m = re.search(r"<body[^>]*>", s)
assert m, "r149: no <body> tag"
s = s[: m.end()] + "\n" + early + s[m.end():]
n += 1

# ---------- late block: the collapsed card's behaviour ----------
late = """<script>
/* r149: «الإشعار الدائم» opens only when asked for, and shows its current setting in one line */
(function () {
  var head = document.getElementById("pnHead"), body = document.getElementById("pnBody"), sum = document.getElementById("pnSummary"), chev = document.getElementById("pnChev");
  function label() {
    try {
      function on(id) {
        var box = document.getElementById(id);
        if (!box) return "";
        var b = box.querySelector('[aria-pressed="true"]');
        if (!b) return "";
        return (b.getAttribute("aria-label") || b.textContent || "").trim();
      }
      var parts = [on("pnStyle"), on("pnPos")].filter(function (x) { return x; });
      if (sum) sum.textContent = parts.join(" · ");
    } catch (e) {}
  }
  function paint() {
    var open = body && !body.hidden;
    if (head) head.setAttribute("aria-expanded", open ? "true" : "false");
    if (chev) chev.style.transform = open ? "rotate(-90deg)" : "";
  }
  if (head && body) {
    head.addEventListener("click", function () { body.hidden = !body.hidden; paint(); });
    label(); paint();
    document.addEventListener("click", function () { setTimeout(label, 60); });
  }
})();
</script>
"""
m = re.search(r"</body>", s)
assert m, "r149: no </body>"
s = s[: m.start()] + late + s[m.start():]
n += 1

open(p, "w", encoding="utf-8").write(s)
print("r149: %d edits applied" % n)
