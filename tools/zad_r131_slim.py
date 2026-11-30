#!/usr/bin/env python3
"""r131: the in-app update card is one slim pill in every phase (downloading / ready / error / permission / installing),
same look as the "available" pill: one-line title, small subtitle, thin progress line at the bottom. Runs after r130."""
def edit(path, pairs):
    s = open(path, encoding="utf8").read()
    for old, new in pairs:
        assert s.count(old) == 1, (path, old[:70], s.count(old))
        s = s.replace(old, new)
    open(path, "w", encoding="utf8", newline="").write(s)

edit("index.html", [
 ('u.b.classList.toggle("upd-pill", phase === "available");', 'u.b.classList.add("upd-pill");'),
 ('u.later.textContent = phase === "available" ? "×" : "بعدين";', 'u.later.textContent = "×";'),
 ('u.later.setAttribute("aria-label", phase === "available" ? "إغلاق" : "بعدين");', 'u.later.setAttribute("aria-label", "إغلاق");'),
 ('updShow("downloading", { text: "بنحمّل التحديث… " + (st.total > 0 ? p + "٪" : "") + mb + ". كمّل استخدام التطبيق عادي.", pct: p });',
  'updShow("downloading", { title: "بنحمّل التحديث…", sub: (st.total > 0 ? updAr(st.done > 0 ? Math.round(st.done / 1048576) : 0) + " من " + updAr(Math.round(st.total / 1048576)) + " ميجا · " + updAr(p) + "٪" : "كمّل عادي"), pct: p });'),
 ('updShow("downloading", { text: "بنبدأ التحميل…", pct: 0 });', 'updShow("downloading", { title: "بنبدأ التحميل…", sub: "كمّل استخدام التطبيق عادي", pct: 0 });'),
 ('updShow("ready", { text: "التحديث نزل وجاهز. اضغط «ثبّت الآن» وبعدها اضغط «تثبيت» في الشاشة اللي هتظهر.", btn:',
  'updShow("ready", { title: "التحديث جاهز", sub: "اضغط «ثبّت الآن»", btn:'),
 ('updShow("error", { text: msg || "مقدرناش نحمّل التحديث. اتأكد من النت وحاول تاني.", btn:',
  'updShow("error", { title: "فشل التحميل", sub: msg || "اتأكد من النت وحاول تاني", btn:'),
 ('updShow("perm", { text: "الموبايل محتاج إذن عشان التطبيق يثبّت التحديث. اضغط «افتح الإعدادات» وفعّل «السماح من هذا المصدر»، وبعدين ارجع للتطبيق. التحديث متنزّل وهيفضل جاهز.", btn:',
  'updShow("perm", { title: "محتاجين إذن التثبيت", sub: "فعّل «السماح» وارجع للتطبيق", btn:'),
 ('updShow("installing", { text: "اضغط «تثبيت» في الشاشة اللي ظهرت. لو ما ظهرتش أو اتقفلت، اضغط الزرار تاني.", btn:',
  'updShow("installing", { title: "اضغط «تثبيت» في الشاشة", sub: "لو اختفت اضغط الزرار تاني", btn:'),
 ('updShow("available", { title: "إصدار جديد من زاد المؤمن", sub: (updSizeMB ? "حوالي " + updAr(updSizeMB) + " ميجا · " : "") + "هيتحمّل في الخلفية"',
  'updShow("available", { title: "تحديث جديد لزاد", sub: (updSizeMB ? "~" + updAr(updSizeMB) + " ميجا · " : "") + "في الخلفية"'),
 ('.upd-banner.upd-pill .upd-txt small { font-size: 10.5px; opacity: .8; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }',
  '.upd-banner.upd-pill .upd-txt small { font-size: 10.5px; opacity: .8; font-weight: 600; white-space: normal; overflow: hidden; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; }'),
 ('.upd-banner.upd-pill .upd-later {', '.upd-banner.upd-pill { position: fixed; overflow: hidden; }\n.upd-banner.upd-pill .upd-bar { position: absolute; left: 0; right: 0; bottom: 0; height: 3px; border-radius: 0; flex: none; }\n.upd-banner.upd-pill .upd-later {'),
])
print("r131 slim update card applied")
