# -*- coding: utf-8 -*-
"""r155: fixes for the 33-point UI/UX audit (2026-12-06).
Pure HTML/CSS/JS edits on index.html. No build, no native changes."""
import sys, io

path = sys.argv[1] if len(sys.argv) > 1 else "index.html"
src = io.open(path, encoding="utf-8").read()
applied, missed = [], []

def rep(tag, old, new, count=1):
    global src
    n = src.count(old)
    if n != count:
        missed.append("%s (found %d, want %d)" % (tag, n, count))
        return
    src = src.replace(old, new)
    applied.append(tag)

# ---------------- CSS ----------------
CSS = u"""
/* ===== r155: audit fixes ===== */
/* 1) prayer strip: the time never leaves its tile, all six tiles equal */
.pstrip{gap:5px}
.pstrip .pc{padding:7px 2px;min-width:0;overflow:hidden;box-sizing:border-box}
.pstrip .pc b{font-size:.64rem;letter-spacing:-.1px}
.pstrip .pc span{font-size:.76rem;letter-spacing:-.3px}
.pstrip .pc span em{font-size:.56rem;margin-inline-start:1px}
/* 2) next-prayer card: readable text on the light accent gradient */
#view-prayer .card.next .k{opacity:1;color:#04211c;font-weight:800}
#view-prayer .card.next .name,#view-prayer .card.next .time{color:#04211c}
#view-prayer .card.next .left{background:rgb(0 0 0 / .26);color:#fff;font-weight:800}
/* 3) home tiles: captions readable over the artwork (same treatment as فرسان الفجر) */
.home-tiles .home-tile.home-tile-art::after{content:"";position:absolute;left:0;right:0;bottom:0;height:64%;
  background:linear-gradient(to top,rgb(2 12 10 / .96) 0%,rgb(2 12 10 / .88) 42%,rgb(2 12 10 / 0) 100%);pointer-events:none;z-index:0}
.home-tiles .home-tile.home-tile-art{height:110px}
.home-tiles .home-tile.home-tile-art .lbl{
  position:absolute;left:0;right:0;bottom:0;z-index:1;padding:6px 4px 8px;font-size:11.5px;font-weight:800;line-height:1.35;color:#fff;
  text-shadow:0 1px 2px rgb(0 0 0 / .95),0 0 6px rgb(0 0 0 / .6);background:none;
  white-space:normal;overflow-wrap:anywhere;display:block;
}
/* 4) radio card: play button stays inside the card */
.rr-card{gap:8px;padding:10px 10px}
.rr-btn{width:42px;height:42px;margin-inline-end:2px}
.rr-live{font-size:9px;letter-spacing:.3px}
/* 5+6) sunnah card: chips in their own spaced row, source never glued to the badge */
.sn-card{display:flex;flex-wrap:wrap;gap:8px}
.sn-card > .sn-text,.sn-card > .sn-meta,.sn-card > .sn-btn,.sn-card > .sn-row{flex:0 0 100%}
.sn-chip{margin:0}
.sn-badge{display:inline-block;margin-inline-start:8px;vertical-align:middle}
/* 8) tasbeeh: left exactly as it is in the current build (his instruction) */
/* 10) qibla: north reads like the other directions */
.compass .n{color:var(--gold);font-size:.78rem;letter-spacing:0}
/* 13) settings action buttons look like buttons */
#openBattery,#openAppSet{display:flex;align-items:center;gap:10px;justify-content:flex-start;
  border:1.5px solid var(--gold);background:rgb(212 175 106 / .14);border-radius:14px;padding:12px 14px;font-weight:800}
#openBattery svg,#openAppSet svg{width:20px;height:20px;flex:0 0 auto;color:var(--gold)}
#openBattery span,#openAppSet span{flex:1 1 auto;text-align:right;line-height:1.45}
#view-settings p.muted{text-align:right}
/* 14) wear row: one tidy row, switch aligned to the first line */
#watchRow{align-items:flex-start}
#watchRow .lbl{flex:1 1 auto;min-width:0;line-height:1.5}
#watchRow .switch{flex:0 0 auto;margin-top:2px}
/* 27) settings rows: label then value then chevron, all reading in one direction */
.z-row{gap:8px}
.z-row .z-k{order:1;flex:0 0 auto}
.z-row .z-v{order:2;flex:1 1 auto;text-align:start;min-width:0}
.z-row .z-ch{order:3;flex:0 0 auto;margin-inline-start:auto}
.sg-btn > span:not(.sg-ico):not(.sg-chev){flex:1 1 auto;text-align:start}
/* 28) header: one frame, not a frame inside a frame; the mushaf button is labelled */
.frame{box-shadow:none!important;border-width:1px!important}
.frame-quran{width:30px;height:30px;border:0;background:rgb(255 255 255 / .12)}
.frame-quran svg{width:17px;height:17px}
/* 29) adhkar tabs: same height whatever the label length */
.chips-grid .chip-btn{min-height:46px;display:flex;align-items:center;justify-content:center;text-align:center;line-height:1.25;padding:6px 10px}
/* 30) progress bars: visible track and fill */
#view-adhkar .bar,.sira-tools .bar,#view-fajr .bar{background:rgb(255 255 255 / .16)}
#view-adhkar .bar > span,.sira-tools .bar > span,#view-fajr .bar > span{background:linear-gradient(90deg,var(--gold-2,#e8cd8a),var(--gold,#d4af6a))}
/* 31) fully-vocalised source lines get room to breathe */
.adh-note,.fc-src,.rs-src{font-family:Tajawal,system-ui,sans-serif;font-weight:500;line-height:1.95;font-size:13.5px;display:block;letter-spacing:0}
/* 32) tasbeeh: left as it is (his instruction) */
/* 33) vocalised text: Amiri wraps and floats the harakat at these sizes; Tajawal keeps them on their letters */
.sn-hero h2,#view-sunnah .sn-hero h2{font-family:Tajawal,system-ui,sans-serif;font-weight:700;font-size:26px;line-height:1.45;letter-spacing:0;white-space:nowrap}
.sn-home .h{font-family:Tajawal,system-ui,sans-serif;font-weight:700;font-size:12.5px;line-height:1.5;letter-spacing:0;white-space:nowrap}
.sn-home .t{font-family:Tajawal,system-ui,sans-serif;font-weight:700;font-size:19px;line-height:1.6;letter-spacing:0}
.sn-text{font-family:Tajawal,system-ui,sans-serif;font-weight:500;font-size:21px;line-height:2}
.sn-meta,.sn-chip{letter-spacing:0}
/* Quran text keeps its original mushaf face exactly as before: no font override on .verse */
/* 4b) radio cover: badge on top, level bars below, nothing on top of anything */
.rr-cover{display:block;position:relative;width:56px;height:56px}
.rr-live{position:absolute;top:4px;left:50%;transform:translateX(-50%);font-size:8px;line-height:1.5;padding:0 5px;border-radius:6px;background:rgb(0 0 0 / .42);white-space:nowrap}
.rr-eq{position:absolute;bottom:8px;left:50%;transform:translateX(-50%);height:16px}
.rr-eq i{width:4px}
/* 24) sira timeline chips: full titles, wrapped instead of cut */
.sira-tl button{white-space:normal;text-align:center;line-height:1.35;padding:8px 10px;min-height:44px;height:auto}
/* 12/25) podcast covers: the show name appears once, on the card, not twice */
.pd-card .pd-cov span{display:none}
"""
rep("css-append", u"</head>", u"<style>" + CSS + u"</style>\n</head>")

# ---------------- JS / HTML ----------------
# 7) achievements calendar showed the 15th of the month, not today
rep("hijri-date",
    u'document.getElementById("calHijri").textContent = fmtHijri.format(new Date(Date.UTC(y, m, 15, 12) + state.hijriShift * 86400000));',
    u'var _hN = new Date(); var _hB = (_hN.getFullYear() === y && _hN.getMonth() === m) ? _hN : new Date(Date.UTC(y, m, 15, 12));\n'
    u'    document.getElementById("calHijri").textContent = fmtHijri.format(new Date(_hB.getTime() + state.hijriShift * 86400000));')

# 15) genitive after «في» in the adhkar counter
rep("adhkar-gen-1",
    u'el.adhkarProgress.textContent = "اكتمل " + doneCount + " من " + N + " ذكر في " + cat.label;',
    u'el.adhkarProgress.textContent = "اكتمل " + arNum(doneCount) + " من " + arNum(N) + " ذكر في " + adhGen(cat.label);')
rep("adhkar-gen-2",
    u'el.adhkarProgress.textContent = "اكتمل " + doneCount + " من " + cat.items.length + " ذكر في " + cat.label;',
    u'el.adhkarProgress.textContent = "اكتمل " + arNum(doneCount) + " من " + arNum(cat.items.length) + " ذكر في " + adhGen(cat.label);')

# 16) imperative of صلّى
rep("fajr-salli", u"40 يوم · صلّ الفجر في الجماعة", u"٤٠ يوم · صلِّ الفجر في الجماعة")

# 17) athar: spacing + a real plus icon
rep("athar-empty", u'mk("p", "", "لسه ماكتبتش أي أثر.")', u'mk("p", "", "لسه ما كتبتش أي أثر.")')
rep("athar-add",
    u'var add = mk("button", "at-add", "＋ أثر جديد");',
    u'var add = mk("button", "at-add"); add.innerHTML = \'<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true" style="vertical-align:-3px;margin-inline-end:6px"><path d="M12 5v14M5 12h14"/></svg>أثر جديد\';')

# 18) kashida inside words
rep("kashida-method", u'"طريقة الحساب لـ" + k.n', u'"طريقة الحساب في " + k.n')
rep("kashida-sira", u'السيرة مقسّمة لـ <span id="siraCount">18</span> فصل', u'السيرة مقسّمة إلى <span id="siraCount">18</span> فصلًا')

# 19) arabic-indic digits in dynamic strings
rep("digits-prayleft", u'("باقي " + h + " ساعة و " + m + " دقيقة") : ("باقي " + m + " دقيقة")',
    u'("باقي " + arNum(h) + " ساعة و " + arNum(m) + " دقيقة") : ("باقي " + arNum(m) + " دقيقة")')
rep("digits-praytrk", u'"صلّيت " + doneN + " من 5" + (missedN ? "  •  فاتتك " + missedN : "")',
    u'"صلّيت " + arNum(doneN) + " من " + arNum(5) + (missedN ? "  •  فاتتك " + arNum(missedN) : "")')

# 20) missing accusative singular
rep("tanween-sira1", u'"قرأت " + arN(n) + " من " + arN(TOTAL) + " فصل"', u'"قرأت " + arN(n) + " من " + arN(TOTAL) + " فصلًا"')
rep("tanween-sira2", u'"قرأت " + arN(SR.read.length) + " من " + arN(TOTAL) + " فصل"', u'"قرأت " + arN(SR.read.length) + " من " + arN(TOTAL) + " فصلًا"')
rep("tanween-pod", u'ar(list.length) + " برامج"', u'ar(list.length) + " برنامجًا"')

# 21) one form for the quick-value chips (three identical lists)
rep("chips-quick",
    u'<option value="5">٥ دقايق</option><option value="10">١٠ دقايق</option><option value="15">١٥ دقيقة</option>',
    u'<option value="5">٥ دقائق</option><option value="10">١٠ دقائق</option><option value="15">١٥ دقيقة</option>', 3)
rep("chips-unit", u'<button type="button" data-u="m">دقايق</button>', u'<button type="button" data-u="m">دقائق</button>', 3)

# 22) broken sentence
rep("alerts-sentence",
    u'التذكير كل أقل من ساعة ممكن يستهلك بطارية أكتر، وأندرويد ساعات بيأخّره دقيقتين تلاتة.',
    u'التذكير بأقل من ساعة قد يستهلك بطارية أكثر، وأندرويد ساعات بيأخّره دقيقتين تلاتة.')

# 24) sira timeline labels were cut at 26 characters
rep("sira-tl-slice",
    u'b.textContent = d.querySelector("summary").textContent.replace(/^[^.]*\\.\\s*/, "").slice(0, 26);',
    u'b.textContent = d.querySelector("summary").textContent.replace(/^[^.]*\\.\\s*/, "");')

# 26) library row: icon instead of an emoji
rep("lib-emoji",
    u'var pl = mk("span", "lib-l"); pl.appendChild(mk("b", "", "🎧 بودكاست زاد"));',
    u'var pl = mk("span", "lib-l"); var _pb = mk("b", ""); _pb.innerHTML = `<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" style="vertical-align:-2px;margin-inline-end:5px" aria-hidden="true"><path d="M4 13a8 8 0 0 1 16 0"/><rect x="3" y="13" width="4" height="7" rx="1.6"/><rect x="17" y="13" width="4" height="7" rx="1.6"/></svg>بودكاست زاد`; pl.appendChild(_pb);')

# 11) search placeholder was cut mid-word
rep("search-ph", u'inp.placeholder = "ابحث في التطبيق: إعدادات، قرآن، أذكار، بودكاست…";',
    u'inp.placeholder = "ابحث في التطبيق…";')

# 13) the two settings buttons get an icon and Arabic quotes in the paragraph
rep("btn-battery",
    u'<button class="btn ghost block" id="openBattery" type="button">إعدادات البطارية (عشان الأذان يشتغل والتطبيق مقفول)</button>',
    u'<button class="btn ghost block" id="openBattery" type="button"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M4 8a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2z"/><path d="M20 10v4"/><path d="M7 10v4M10.5 10v4M14 10v4"/></svg><span>إعدادات البطارية — عشان الأذان يشتغل والتطبيق مقفول</span></button>')
rep("btn-appset",
    u'<button class="btn ghost block" id="openAppSet" type="button" style="margin-top:8px">إعدادات التطبيق (الإشعارات والصلاحيات)</button>',
    u'<button class="btn ghost block" id="openAppSet" type="button" style="margin-top:8px"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09a1.65 1.65 0 0 0-1-1.51 1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09a1.65 1.65 0 0 0 1.51-1 1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg><span>إعدادات التطبيق — الإشعارات والصلاحيات</span></button>')
rep("quotes-latin",
    u'ابحث عن "التشغيل التلقائي" أو "الخلفية" أو "تحسين البطارية"، وخلّيه "بدون قيود" أو "مسموح".',
    u'ابحث عن «التشغيل التلقائي» أو «الخلفية» أو «تحسين البطارية»، وخلّيه «بدون قيود» أو «مسموح».')

# 14) wear row: shorter line so the switch sits beside it
rep("wear-text",
    u'<span class="lbl">ساعة اليد الذكية (Wear OS)<br><small class="muted" style="font-size:11.5px">تنبيه الأذان يظهر على الساعة المقترنة مع زر «إيقاف»</small></span>',
    u'<span class="lbl">ساعة اليد الذكية (Wear OS)<br><small class="muted" style="font-size:11.5px">الأذان يظهر على الساعة المقترنة بزرار «إيقاف»</small></span>')

# 10) qibla north marker spelled out
rep("qibla-north", u'<span class="n">ش</span>', u'<span class="n">شمال</span>')

# 28) label the header mushaf button
rep("hdr-btn-label",
    u'<button class="frame-quran" id="quranBtn" type="button" aria-label="فتح المصحف">',
    u'<button class="frame-quran" id="quranBtn" type="button" aria-label="فتح المصحف" title="فتح المصحف">')

# 3) the two tiles that carried a star on top of the book artwork
rep("tile-zm-star",
    u'<path d="M80.0 22.0 L82.8 27.1 L88.5 25.5 L86.9 31.2 L92.0 34.0 L86.9 36.8 L88.5 42.5 L82.8 40.9 L80.0 46.0 L77.2 40.9 L71.5 42.5 L73.1 36.8 L68.0 34.0 L73.1 31.2 L71.5 25.5 L77.2 27.1Z" fill="none" stroke="#f3e2b0" stroke-width="1.5" stroke-linejoin="round"/>', u'')
rep("tile-athar-star",
    u'<path d="M80.0 13.0 L83.1 18.6 L89.2 16.8 L87.4 22.9 L93.0 26.0 L87.4 29.1 L89.2 35.2 L83.1 33.4 L80.0 39.0 L76.9 33.4 L70.8 35.2 L72.6 29.1 L67.0 26.0 L72.6 22.9 L70.8 16.8 L76.9 18.6 Z" fill="none" stroke="#f3e2b0" stroke-width="1.6" stroke-linejoin="round"/>', u'')

# 9) empty tasbeeh state: no fake goal

# helper used by 15
rep("adhgen-helper", u"</head>", u'<script>function adhGen(l){var m={"الصَّبَاحُ":"الصَّبَاحِ","الْمَسَاءُ":"الْمَسَاءِ","النَّوْمُ":"النَّوْمِ","الْأَدْعِيَةُ":"الْأَدْعِيَةِ"};return m[l]||l;}</script>\n</head>', 1)

# 19b) calendar day numbers and the monthly summary in arabic-indic digits
rep("digits-calday", u'btn.textContent = String(d);', u'btn.textContent = arNum(d);')
rep("digits-calsum",
    u'document.getElementById("calSum").textContent = "أيام صلّيت فيها الخمس هذا الشهر: " + perfect + "  •  سلسلة الخمس صلوات الحالية: " + perfectStreak() + " يوم";',
    u'document.getElementById("calSum").textContent = "أيام صلّيت فيها الخمس هذا الشهر: " + arNum(perfect) + "  •  سلسلة الخمس صلوات الحالية: " + arNum(perfectStreak()) + " يوم";')
rep("digits-morning-time", u'data-time="06:30" aria-label="وقت أذكار الصباح">6:30 ص</button>', u'data-time="06:30" aria-label="وقت أذكار الصباح">٦:٣٠ ص</button>')

# 20b) fajr screen: accusative after the number, arabic-indic digits in the fixed sentence
rep("fajr-body", u'40 يوم هدف تتابع اخترناه عشان تنتظم، مش أجر مذكور لعدد الأيام ده. سجّل كل يوم وشوف تقدمك.',
    u'٤٠ يومًا هدف تتابع اخترناه عشان تنتظم، مش أجر مذكور لعدد الأيام ده. سجّل كل يوم وشوف تقدمك.')
rep("fajr-count", u'" من " + arNum(TOTAL) + " يوم" + (st ? " · متتالي: " + arNum(st) : "")',
    u'" من " + arNum(TOTAL) + " يومًا" + (st ? " · متتالي: " + arNum(st) : "")')

# 19c) two fixed labels still carried latin digits
rep("digits-friday-rem", u'<span class="lbl">تذكير يوم الجمعة 8 الصبح</span>', u'<span class="lbl">تذكير يوم الجمعة ٨ الصبح</span>')
rep("digits-makkah", u'name: "أذان الحرم المكي 1"', u'name: "أذان الحرم المكي ١"')
rep("digits-makkah2", u'name: "أذان الحرم المكي 2"', u'name: "أذان الحرم المكي ٢"')

io.open(path, "w", encoding="utf-8").write(src)
print("r155: %d edits applied" % len(applied))
if missed:
    print("MISSED:")
    for m in missed: print("  - " + m)
    sys.exit(1)
