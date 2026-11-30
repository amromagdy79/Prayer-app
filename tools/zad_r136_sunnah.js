/* سنن يومية: seven Bukhari sunnahs, texts verbatim from sunnah.com (see tools/zad_r136_sunnah.json). Local only: localStorage zad-sunnah-v1. No punitive reset. */
(function () {
  var KEY = "zad-sunnah-v1";
  var DATA = __SUNNAH_DATA__;
  var DN = ["سبت", "أحد", "اثنين", "ثلاثاء", "أربعاء", "خميس", "جمعة"];
  function ar(n) { return String(n).replace(/[0-9]/g, function (d) { return "٠١٢٣٤٥٦٧٨٩"[+d]; }); }
  function mk(tag, cls, txt) { var e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }
  function key(d) { return d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2); }
  function dayNum(k) { var p = k.split("-"); return Math.round(Date.UTC(+p[0], +p[1] - 1, +p[2]) / 86400000); }
  function load() { var s = null; try { s = JSON.parse(localStorage.getItem(KEY) || "null"); } catch (e) {} if (!s || typeof s !== "object") s = {}; s.cnt = s.cnt || {}; s.last = s.last || {}; s.days = s.days || {}; s.open = s.open || {}; return s; }
  function save(s) { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) {} }
  function toast(m) { var t = document.getElementById("appToast"); if (!t) return; t.textContent = m; t.classList.add("show"); clearTimeout(window.__toastT); window.__toastT = setTimeout(function () { t.classList.remove("show"); }, 2200); }
  var viewing = null;
  function state() {
    var s = load(), today = key(new Date());
    if (!s.first) s.first = today;
    s.open[today] = 1; save(s);
    var diff = Math.max(0, dayNum(today) - dayNum(s.first));
    return { s: s, today: today, diff: diff, unlocked: Math.min(7, diff + 1), todayIdx: diff % 7 };
  }
  function starSvg(w) { return '<svg viewBox="0 0 160 120" width="' + w + '" height="' + w + '" aria-hidden="true"><path d="__STAR__" fill="none" stroke="#d6b85a" stroke-width="3" stroke-linejoin="round"/><path d="__STAR__" fill="#d6b85a" opacity=".25" transform="translate(80 60) scale(.55) translate(-80 -60)"/><circle cx="80" cy="60" r="5" fill="#d6b85a"/></svg>'; }
  function longText(t) { return t.length > 150; }
  function shareText(d) { return "«" + d.text + "»\nالراوي: " + d.narrator + "\nرواه البخاري · حديث " + ar(d.n) + "\n(سنن يومية · زاد المؤمن)"; }
  function share(d) {
    var tx = shareText(d), P = window.Capacitor && window.Capacitor.Plugins;
    try {
      if (P && P.Share && P.Share.share) { P.Share.share({ text: tx }); return; }
      if (navigator.share) { navigator.share({ text: tx }); return; }
      if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(tx); toast("تم نسخ السنة"); return; }
    } catch (e) {}
    toast("المشاركة غير متاحة هنا");
  }
  function render() {
    var root = document.getElementById("view-sunnah"); if (!root) return;
    var st = state(), s = st.s;
    if (viewing === null || viewing >= st.unlocked) viewing = st.todayIdx < st.unlocked ? st.todayIdx : 0;
    var d = DATA[viewing], isToday = viewing === st.todayIdx;
    var done = s.last[d.n] === st.today;
    root.textContent = "";
    var w = mk("div", "sn-wrap");
    var hero = mk("div", "sn-hero"); hero.innerHTML = starSvg(70);
    hero.appendChild(mk("h2", null, "سُنَنٌ يَوْمِيَّةٌ")); hero.appendChild(mk("p", null, "سُنَّةٌ جَدِيدَةٌ كُلَّ يَوْمٍ، بِرَاحَتِك"));
    w.appendChild(hero);
    var c = mk("div", "sn-card");
    c.appendChild(mk("span", "sn-chip g", isToday ? "سُنَّةُ الْيَوْمِ" : "سُنَّةٌ سَابِقَةٌ"));
    c.appendChild(mk("span", "sn-chip", d.title));
    c.appendChild(mk("span", "sn-chip", "رقم " + ar(viewing + 1)));
    c.appendChild(mk("div", "sn-text" + (longText(d.text) ? " long" : ""), d.text));
    var meta = mk("div", "sn-meta"); var b = mk("b", null, "الراوي: "); meta.appendChild(b); meta.appendChild(document.createTextNode(d.narrator)); meta.appendChild(mk("br"));
    meta.appendChild(document.createTextNode("رواه البخاري · حديث " + ar(d.n))); meta.appendChild(mk("span", "sn-badge", "صحيح البخاري"));
    c.appendChild(meta);
    var bt = mk("button", "sn-btn p" + (done ? " done" : ""), done ? "✓ عملتها اليوم (اضغط للتراجع)" : "عملتها اليوم ✓"); bt.type = "button";
    bt.addEventListener("click", function () {
      var s2 = load(), t = key(new Date());
      if (s2.last[d.n] === t) { s2.last[d.n] = ""; s2.cnt[d.n] = Math.max(0, (s2.cnt[d.n] || 1) - 1); var any = false; DATA.forEach(function (x) { if (s2.last[x.n] === t) any = true; }); if (!any) delete s2.days[t]; }
      else { s2.last[d.n] = t; s2.cnt[d.n] = (s2.cnt[d.n] || 0) + 1; s2.days[t] = 1; }
      save(s2); render(); if (window.__sunnahHome) window.__sunnahHome();
    });
    c.appendChild(bt);
    var sh = mk("button", "sn-btn s", "شارك السنة"); sh.type = "button"; sh.addEventListener("click", function () { share(d); }); c.appendChild(sh);
    w.appendChild(c);
    var m = mk("div", "sn-sec"); m.appendChild(mk("h3", null, "معنى السنة بالبساطة")); m.appendChild(mk("div", null, d.meaning));
    m.appendChild(mk("div", "sn-flag", "الشرح المبسّط تحت المراجعة: النص والمصدر أعلاه من sunnah.com كما هو، والمعنى بصياغة مبسّطة لنفس الكلام."));
    m.appendChild(mk("div", "sn-flag", "تطبيق السنة اختياري. مفيش حد بيتحاسب هنا على يوم فاتك."));
    w.appendChild(m);
    var wk = mk("div", "sn-sec"), now = new Date(), dow = (now.getDay() + 1) % 7, cnt = 0, row = mk("div", "sn-week");
    for (var i = 0; i < 7; i++) {
      var dt = new Date(now.getFullYear(), now.getMonth(), now.getDate() - dow + i), k = key(dt), on = !!s.days[k]; if (on) cnt++;
      var cell = mk("div", "sn-day"); cell.appendChild(mk("div", "sn-dot" + (on ? " on" : "") + (i === dow ? " today" : ""), on ? "✓" : ar(i + 1))); cell.appendChild(mk("div", null, DN[i])); row.appendChild(cell);
    }
    wk.appendChild(mk("h3", null, "رحلتك هذا الأسبوع: " + ar(cnt) + " أيام")); wk.appendChild(row); w.appendChild(wk);
    var tot = 0; DATA.forEach(function (x) { tot += s.cnt[x.n] || 0; });
    var stats = mk("div", "sn-stats");
    [[ar(cnt), "هذا الأسبوع"], [ar(Object.keys(s.open).length), "أيام التطبيق"], [ar(tot), "مرات التطبيق"]].forEach(function (a) { var e = mk("div", "sn-stat"); e.appendChild(mk("b", null, a[0])); e.appendChild(mk("span", null, a[1])); stats.appendChild(e); });
    w.appendChild(stats);
    w.appendChild(mk("div", "sn-note", "الأرقام بتزيد بس، ومفيش تصفير لو فاتك يوم."));
    var lib = mk("div", "sn-sec"); lib.appendChild(mk("h3", null, "مكتبة السنن"));
    DATA.forEach(function (x, j) {
      var r = mk("button", "sn-row" + (j === viewing ? " cur" : "")); r.type = "button";
      var locked = j >= st.unlocked; if (locked) r.disabled = true;
      r.appendChild(mk("span", "sn-num", ar(j + 1)));
      var box = mk("span"); box.appendChild(mk("span", "t", x.title));
      var n = s.cnt[x.n] || 0;
      box.appendChild(mk("span", "m", "البخاري " + ar(x.n) + " · " + (locked ? "قادمة" : (j === st.todayIdx ? "اليوم" : "") + (n ? (j === st.todayIdx ? " · " : "") + "✓ طبّقتها " + ar(n) + " مرة" : (j === st.todayIdx ? "" : "متاحة")))));
      r.appendChild(box);
      if (!locked) r.addEventListener("click", function () { viewing = j; render(); window.scrollTo(0, 0); });
      lib.appendChild(r);
    });
    w.appendChild(lib);
    w.appendChild(mk("div", "sn-note", "كل نص مأخوذ من sunnah.com بتشكيله كما هو."));
    root.appendChild(w);
  }
  function home() {
    var b = document.getElementById("snHomeCard"); if (!b) return;
    var st = state(), d = DATA[st.todayIdx], done = st.s.last[d.n] === st.today;
    b.querySelector(".t").textContent = d.title;
    b.querySelector(".s").textContent = done ? "✓ طبّقتها اليوم" : "افتح سنة اليوم";
  }
  window.__sunnahRender = function () { viewing = null; render(); };
  window.__sunnahHome = home;
  function go() { viewing = null; window.__showView("sunnah"); }
  var t1 = document.getElementById("tileSunnah"); if (t1) t1.addEventListener("click", go);
  var t2 = document.getElementById("snHomeCard"); if (t2) t2.addEventListener("click", go);
  home();
})();
