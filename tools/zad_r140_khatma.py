#!/usr/bin/env python3
# r140: مسار الختمة — khatma tile on the home grid (home otherwise unchanged), a distinctive dark
# khatma screen (hero ring, wird card, daily-hadith slot, juz track, stats), setup by days
# (604/days) or juz range, juz milestones, finish celebration, and the approved khatm-dua screen
# (Quranic duas byte-exact from MUSHAF_DATA + 2 sahih duas + the famous salaf dua with a clear
# non-attribution caveat). Quran text is never retyped: dua snippets were extracted byte-exact
# from MUSHAF_DATA itself. Daily-hadith content list ships EMPTY until the owner approves texts.
import io, sys, json

def splice(s, start, end, new):
    assert s.count(start) == 1 and s.count(end) == 1, (start[:50], s.count(start), end[:50], s.count(end))
    i = s.index(start); j = s.index(end) + len(end)
    return s[:i] + new + s[j:]

def rep(s, old, new):
    assert s.count(old) == 1, (old[:70], s.count(old))
    return s.replace(old, new)

def insert_after(s, anchor, new):
    assert s.count(anchor) == 1, (anchor[:70], s.count(anchor))
    i = s.index(anchor) + len(anchor)
    return s[:i] + new + s[i:]

def insert_before(s, anchor, new):
    assert s.count(anchor) == 1, (anchor[:70], s.count(anchor))
    i = s.index(anchor)
    return s[:i] + new + s[i:]

CSS = r"""
/* ---------- r140: مسار الختمة ---------- */
#view-khatma { background: linear-gradient(175deg,#03130e 0%,#082a1f 45%,#0b3527 100%); border-radius: 22px; padding: 14px 14px 18px; color: #eef6f0; min-height: 60vh; }
#view-khatma .kh-bar { display: flex; align-items: center; gap: 10px; margin-bottom: 10px; }
#view-khatma .kh-chip { margin-inline-start: auto; font-size: .72rem; font-weight: 700; color: #d9c58a; background: rgb(232 205 138 / .12); border: 1px solid rgb(232 205 138 / .3); border-radius: 999px; padding: 4px 11px; }
#view-khatma .kh-hero { display: flex; justify-content: center; padding: 4px 0 0; }
#view-khatma .kh-hero svg { width: min(78vw, 300px); height: auto; display: block; }
#view-khatma .kh-card { background: rgb(255 255 255 / .055); border: 1px solid rgb(232 205 138 / .22); border-radius: 16px; padding: 10px 14px; display: grid; gap: 8px; margin-top: 10px; }
#view-khatma .kh-card .r1 { display: flex; justify-content: space-between; font-size: .86rem; font-weight: 700; color: #f0e6c8; }
#view-khatma .kh-card .r1 b { color: #e8cd8a; }
#view-khatma .kh-wbar { height: 7px; border-radius: 99px; background: rgb(255 255 255 / .14); overflow: hidden; }
#view-khatma .kh-wbar i { display: block; height: 100%; background: linear-gradient(90deg,#b48a2c,#f0d68e); border-radius: 99px; transition: width .4s; }
#view-khatma .kh-cta { display: block; width: 100%; margin-top: 12px; background: linear-gradient(135deg,#c49a3a,#e8cd8a); color: #241a04; font: inherit; font-weight: 800; font-size: 1.05rem; text-align: center; border: 0; border-radius: 16px; padding: 13px; box-shadow: 0 10px 22px rgb(196 154 58 / .35), inset 0 1px 0 rgb(255 255 255 / .5); cursor: pointer; }
#view-khatma .kh-cta small { display: block; font-size: .72rem; font-weight: 700; opacity: .75; margin-top: 2px; }
#view-khatma .kh-hcard { position: relative; margin-top: 12px; border-radius: 18px; padding: 14px 16px 10px; background: linear-gradient(160deg, rgb(232 205 138 / .13), rgb(232 205 138 / .05)); border: 1px solid rgb(232 205 138 / .45); text-align: center; }
#view-khatma .kh-hcard .ht { font-family: "Amiri", serif; font-size: 1.25rem; color: #f7ecd0; line-height: 1.9; }
#view-khatma .kh-hcard .hs { margin-top: 6px; font-size: .72rem; font-weight: 700; color: #cdb877; }
#view-khatma .kh-track { margin-top: 14px; }
#view-khatma .kh-track .tt { font-size: .82rem; font-weight: 800; color: #e8d9ae; margin-bottom: 8px; display: flex; justify-content: space-between; align-items: center; }
#view-khatma .kh-track .tt small { font-weight: 500; color: #9db4a8; font-size: .7rem; }
#view-khatma .kh-dots { display: flex; flex-wrap: wrap; gap: 5px; }
#view-khatma .kh-jd { width: 24px; height: 24px; padding: 0; box-sizing: border-box; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: .66rem; font-weight: 800; }
#view-khatma .kh-jd.kh-done { background: linear-gradient(135deg,#c49a3a,#e8cd8a); color: #241a04; box-shadow: 0 0 9px rgb(232 205 138 / .5); }
#view-khatma .kh-jd.kh-cur { background: #0b3527; border: 2px solid #e8cd8a; color: #e8cd8a; box-shadow: 0 0 0 3px rgb(232 205 138 / .18); }
#view-khatma .kh-jd.kh-pending { background: #0a2e24; border: 1px solid rgb(255 255 255 / .10); color: #6f8a7d; padding: 0; overflow: visible; }
#view-khatma .kh-stats { display: flex; gap: 8px; margin-top: 14px; }
#view-khatma .kh-fchip { flex: 1; background: rgb(255 255 255 / .05); border: 1px solid rgb(255 255 255 / .12); border-radius: 13px; padding: 8px 6px; text-align: center; font-size: .72rem; font-weight: 700; color: #cfdcd2; }
#view-khatma .kh-fchip b { display: block; font-size: .92rem; color: #e8cd8a; }
#view-khatma .kh-setupbtn { margin-top: 12px; width: 100%; }
#view-khatma .kh-empty { text-align: center; color: #cfe0d4; font-size: .9rem; font-weight: 700; padding: 18px 10px 4px; line-height: 2; }
#view-khatma .kh-empty b { color: #e8cd8a; }
/* tile band */
#tileKhatma .kh-tile-band { position: absolute; inset-inline: 8px; bottom: 24px; z-index: 2; display: grid; gap: 3px; }
#tileKhatma .kh-tile-band .tb { height: 5px; border-radius: 99px; background: rgb(255 255 255 / .18); overflow: hidden; }
#tileKhatma .kh-tile-band .tb i { display: block; height: 100%; background: #e8cd8a; border-radius: 99px; transition: width .4s; }
#tileKhatma .kh-tile-band b { font-size: .66rem; font-weight: 800; color: #f3e0ad; text-align: center; }
/* overlays: milestone + finish */
.kh-ovl { position: fixed; inset: 0; z-index: 75; background: rgb(3 15 11 / .8); display: flex; align-items: center; justify-content: center; padding: 26px; }
.kh-ovl[hidden] { display: none; }
.kh-ovl .kh-modal { width: 100%; max-width: 420px; border-radius: 26px; padding: 26px 20px 20px; text-align: center; background: linear-gradient(170deg,#0d3a2b,#071f17); border: 1.5px solid rgb(232 205 138 / .55); box-shadow: 0 0 60px rgb(232 205 138 / .16), 0 24px 50px rgb(0 0 0 / .5); color: #eef6f0; }
.kh-ovl .kh-modal .ms { font-size: .92rem; font-weight: 700; color: #cfe0d4; margin-top: 12px; }
.kh-ovl .kh-modal .mt { font-family: "Amiri", serif; font-size: 1.7rem; color: #f7ecd0; margin-top: 2px; }
.kh-ovl .kh-modal .mu { font-size: .82rem; font-weight: 700; color: #d9c58a; margin-top: 8px; }
.kh-ovl .kh-modal .mb { margin-top: 16px; width: 100%; background: linear-gradient(135deg,#c49a3a,#e8cd8a); color: #241a04; font: inherit; font-weight: 800; font-size: .98rem; border: 0; border-radius: 14px; padding: 12px; cursor: pointer; }
.kh-ovl .kh-modal .mb2 { margin-top: 9px; width: 100%; background: rgb(255 255 255 / .08); border: 1px solid rgb(232 205 138 / .4); color: #e8cd8a; font: inherit; font-weight: 800; font-size: .98rem; border-radius: 14px; padding: 12px; cursor: pointer; }
.kh-fin { position: fixed; inset: 0; z-index: 80; background: linear-gradient(175deg,#03130e,#0b3527); display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 0; padding: 22px; overflow: hidden; }
.kh-fin[hidden] { display: none; }
.kh-fin .rays { position: absolute; inset: -40%; background: conic-gradient(from 0deg at 50% 42%, rgb(240 214 142 / .16) 0deg 9deg, transparent 9deg 24deg, rgb(240 214 142 / .16) 24deg 33deg, transparent 33deg 48deg, rgb(240 214 142 / .16) 48deg 57deg, transparent 57deg 72deg, rgb(240 214 142 / .16) 72deg 81deg, transparent 81deg 96deg, rgb(240 214 142 / .16) 96deg 105deg, transparent 105deg 120deg, rgb(240 214 142 / .16) 120deg 129deg, transparent 129deg 144deg, rgb(240 214 142 / .16) 144deg 153deg, transparent 153deg 168deg, rgb(240 214 142 / .16) 168deg 177deg, transparent 177deg 192deg, rgb(240 214 142 / .16) 192deg 201deg, transparent 201deg 216deg, rgb(240 214 142 / .16) 216deg 225deg, transparent 225deg 240deg, rgb(240 214 142 / .16) 240deg 249deg, transparent 249deg 264deg, rgb(240 214 142 / .16) 264deg 273deg, transparent 273deg 288deg, rgb(240 214 142 / .16) 288deg 297deg, transparent 297deg 312deg, rgb(240 214 142 / .16) 312deg 321deg, transparent 321deg 336deg, rgb(240 214 142 / .16) 336deg 345deg, transparent 345deg 360deg); opacity: .32; pointer-events: none; }
.kh-fin .big { position: relative; font-family: "Amiri", serif; font-weight: 700; line-height: 1.75; font-size: 2.1rem; letter-spacing: 0; color: #f9efd6; text-shadow: 0 0 34px rgb(240 214 142 / .45); margin-top: 12px; }
.kh-fin .tq { position: relative; font-size: 1rem; font-weight: 800; color: #e8cd8a; margin-top: 6px; text-align: center; }
.kh-fin .stats { position: relative; display: flex; gap: 8px; margin-top: 20px; width: 100%; max-width: 420px; }
.kh-fin .b3 { position: relative; margin-top: 10px; width: 100%; max-width: 420px; background: rgb(255 255 255 / .07); border: 1px solid rgb(232 205 138 / .35); color: #e8cd8a; font: inherit; font-weight: 800; font-size: .95rem; border-radius: 14px; padding: 11px; cursor: pointer; }
#khFinish .kh-fchip { background: rgb(0 0 0 / .32); border: 1px solid rgb(232 205 138 / .32); border-radius: 13px; padding: 8px 6px; text-align: center; font-size: .72rem; font-weight: 700; color: #cfdcd2; }
#khFinish .kh-fchip b { display: block; font-size: .95rem; color: #e8cd8a; }
.kh-fin .dua { position: relative; width: 100%; max-width: 420px; margin-top: 14px; border-radius: 18px; border: 1px solid rgb(232 205 138 / .45); background: linear-gradient(160deg, rgb(232 205 138 / .13), rgb(232 205 138 / .05)); padding: 12px 15px; text-align: center; }
.kh-fin .dua .d1 { font-family: "Amiri", serif; font-size: 1.1rem; color: #f4e8ca; line-height: 1.85; }
.kh-fin .dua .d2 { font-size: .68rem; font-weight: 700; color: #cdb877; margin-top: 5px; line-height: 1.8; text-align: center; word-spacing: 0; }
.kh-fin .btns { position: relative; display: flex; gap: 9px; width: 100%; max-width: 420px; margin-top: 14px; }
.kh-fin .b1 { flex: 1.4; background: linear-gradient(135deg,#c49a3a,#e8cd8a); color: #241a04; font: inherit; font-weight: 800; font-size: .98rem; border: 0; text-align: center; border-radius: 14px; padding: 12px; cursor: pointer; }
.kh-fin .b2 { flex: 1; background: rgb(255 255 255 / .08); border: 1px solid rgb(232 205 138 / .4); color: #e8cd8a; font: inherit; font-weight: 800; font-size: .98rem; border-radius: 14px; padding: 12px; cursor: pointer; }
/* dua sheet text */
#khDua .kh-q { font-family: "Amiri Quran", "Amiri", serif; font-size: 1.3rem; line-height: 2.1; color: var(--ink); text-align: right; }
#khDua .kh-h { font-family: "Amiri", serif; font-size: 1.12rem; line-height: 2.1; color: var(--ink); text-align: right; }
#khDua .kh-ref { font-size: .74rem; color: var(--muted); font-weight: 700; margin-top: 2px; }
#khDua .kh-dua-item { border: 1px solid var(--line); background: var(--surface-2); border-radius: 14px; padding: 10px 12px; }
#khDua .kh-sec { font-size: .95rem; font-weight: 800; color: var(--accent); margin-top: 6px; }
#khDua .kh-caveat { font-size: .72rem; font-weight: 800; color: #8a6a2b; background: #f7efdc; border: 1px solid #d8c99e; border-radius: 999px; padding: 3px 11px; display: inline-block; }
/* setup sheet */
#khSetup .kh-tabs { display: flex; background: var(--surface-2); border: 1px solid var(--line); border-radius: 14px; padding: 4px; gap: 4px; }
#khSetup .kh-tabs button { flex: 1; font: inherit; font-weight: 700; font-size: .9rem; padding: 9px; border-radius: 11px; border: 0; background: transparent; color: var(--muted); cursor: pointer; }
#khSetup .kh-tabs button.on { color: #fff; background: linear-gradient(160deg,#0e5b50,#2e8a79); box-shadow: 0 4px 10px rgb(14 91 80 / .3); }
#khSetup .kh-stepper { display: flex; align-items: center; justify-content: center; gap: 18px; }
#khSetup .kh-stepper button { width: 42px; height: 42px; border-radius: 13px; border: 1px solid var(--line); background: var(--surface-2); font: inherit; font-size: 1.3rem; font-weight: 800; color: var(--accent); cursor: pointer; }
#khSetup .kh-stepper b { font-size: 1.15rem; color: var(--ink); min-width: 96px; text-align: center; }
#khSetup .kh-calc { background: linear-gradient(135deg,#f7efdc,#f2e5c4); border: 1px solid #d8c99e; border-radius: 14px; padding: 10px 14px; font-size: .9rem; font-weight: 700; color: #6b5320; text-align: center; }
#khSetup .kh-row2 { display: flex; gap: 8px; align-items: center; }
#khSetup .kh-row2 select { flex: 1; }
#khSetup .kh-note { font-size: .74rem; color: var(--muted); line-height: 1.9; }
"""

# ---------- HTML pieces ----------
TILE_HTML = r"""
    <button class="home-tile home-tile-art" id="tileKhatma" type="button" aria-controls="view-khatma">
      <svg class="art" viewBox="0 0 160 130" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><defs><linearGradient id="hKs" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#07271f"/><stop offset=".55" stop-color="#0d4a3c"/><stop offset="1" stop-color="#12755c"/></linearGradient><radialGradient id="hKr" cx=".5" cy=".52" r=".55"><stop offset="0" stop-color="#ffe9a8" stop-opacity=".5"/><stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/></radialGradient></defs><rect width="160" height="130" fill="url(#hKs)"/><circle cx="18" cy="16" r="1.2" fill="#fff" opacity=".8"/><circle cx="140" cy="14" r="1.2" fill="#fff" opacity=".8"/><circle cx="148" cy="40" r="1" fill="#fff" opacity=".7"/><circle cx="30" cy="44" r="1" fill="#fff" opacity=".7"/><ellipse cx="80" cy="62" rx="60" ry="40" fill="url(#hKr)"/><path d="M80.0 12.0 L83.1 17.6 L89.2 15.8 L87.4 21.9 L93.0 25.0 L87.4 28.1 L89.2 34.2 L83.1 32.4 L80.0 38.0 L76.9 32.4 L70.8 34.2 L72.6 28.1 L67.0 25.0 L72.6 21.9 L70.8 15.8 L76.9 17.6 Z" fill="none" stroke="#f3e2b0" stroke-width="1.5" stroke-linejoin="round"/><circle cx="80" cy="46" r="20" fill="none" stroke="rgba(255,255,255,.18)" stroke-width="4.2"/><circle id="khTileRing" cx="80" cy="46" r="20" fill="none" stroke="#e8cd8a" stroke-width="4.2" stroke-linecap="round" stroke-dasharray="0 125.7" transform="rotate(-90 80 46)"/><path d="M80 37C74.5 33.5 67 33.5 62 35v17c5.5-1.5 12.5-1.5 18 1.5z" fill="#f6ecd2"/><path d="M80 37C85.5 33.5 93 33.5 98 35v17c-5.5-1.5-12.5-1.5-18 1.5z" fill="#eadcb8"/><path d="M80 37v16.5" stroke="#b79a5a" stroke-width="1.3"/></svg>
      <span class="kh-tile-band"><span class="tb"><i id="khTileBar" style="width:0%"></i></span><b id="khTileTxt">مسار الختمة</b></span>
      <span class="lbl">مسار الختمة</span>
    </button>"""

VIEW_HTML = r"""
<main class="wrap float" id="view-khatma" hidden>
  <div class="kh-bar">
    <span class="kh-chip" id="khPlanChip" hidden></span>
  </div>
  <div class="kh-hero">
    <svg viewBox="0 0 362 252" aria-hidden="true">
      <defs><linearGradient id="khAu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c49a3a"/><stop offset="1" stop-color="#e8cd8a"/></linearGradient><radialGradient id="khHr" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffe9a8" stop-opacity=".34"/><stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/></radialGradient></defs>
      <path d="M181 12 C120 12 71 66 71 138 L71 236 L291 236 L291 138 C291 66 242 12 181 12 Z" fill="none" stroke="rgba(232,205,138,.5)" stroke-width="2"/>
      <path d="M181 26 C130 26 87 74 87 138 L87 236 L275 236 L275 138 C275 74 232 26 181 26 Z" fill="rgba(232,205,138,.05)" stroke="rgba(232,205,138,.28)" stroke-width="1.4"/>
      <circle cx="181" cy="150" r="86" fill="url(#khHr)"/>
      <path d="M181.0 2.0 L183.1 6.4 L187.8 5.0 L186.4 9.7 L190.8 11.8 L186.4 13.9 L187.8 18.6 L183.1 17.2 L181.0 21.6 L178.9 17.2 L174.2 18.6 L175.6 13.9 L171.2 11.8 L175.6 9.7 L174.2 5.0 L178.9 6.4 Z" fill="#e8cd8a" opacity=".95"/>
      <circle cx="181" cy="150" r="58" fill="none" stroke="rgba(255,255,255,.13)" stroke-width="9"/>
      <circle id="khRing" cx="181" cy="150" r="58" fill="none" stroke="url(#khAu)" stroke-width="9" stroke-linecap="round" stroke-dasharray="0 364.4" transform="rotate(-90 181 150)"/>
      <g transform="translate(0,-13)"><path d="M181 122 C168 114.5 150 114.5 139 118 v34 c12-3.5 29-3.5 42 3.5z" fill="#f6ecd2"/>
      <path d="M181 122 C194 114.5 212 114.5 223 118 v34 c-12-3.5-29-3.5-42 3.5z" fill="#eadcb8"/>
      <path d="M181 122 v33.5" stroke="#b79a5a" stroke-width="1.6"/></g>
      <text id="khRingT1" x="181" y="192" text-anchor="middle" font-size="25" font-weight="800" fill="#f9efd6"></text>
      <text id="khRingT2" x="181" y="222" text-anchor="middle" font-size="12.5" font-weight="700" fill="#cdb877"></text>
    </svg>
  </div>
  <div class="kh-empty" id="khEmpty" hidden>لسه مفيش ختمة شغالة.<br><b>ابدأ مسارك</b> وخلي ليك ورد ثابت من كتاب الله.</div>
  <div class="kh-card" id="khWirdCard" hidden>
    <div class="r1"><span>ورد اليوم: <b id="khWirdGoal"></b></span><span>قرأت <b id="khWirdRead"></b></span></div>
    <div class="kh-wbar"><i id="khWirdBar" style="width:0%"></i></div>
  </div>
  <button class="kh-cta" id="khCta" type="button">ابدأ ختمتك<small id="khCtaSub">حدد خطتك في أقل من دقيقة</small></button>
  <div class="kh-hcard" id="khHadith" hidden>
    <div class="ht" id="khHadithTxt"></div>
    <div class="hs" id="khHadithSrc"></div>
  </div>
  <div class="kh-track" id="khTrackWrap" hidden>
    <div class="tt"><span>مسار الأجزاء</span><small id="khTrackCnt"></small></div>
    <div class="kh-dots" id="khDots"></div>
  </div>
  <div class="kh-stats" id="khStats" hidden>
    <div class="kh-fchip"><b id="khStPrev">٠</b>ختمات سابقة</div>
    <div class="kh-fchip"><b id="khStDays">—</b>يوم متبقٍّ</div>
    <div class="kh-fchip"><b id="khStPages">—</b>صفحة متبقية</div>
  </div>
  <button class="btn kh-setupbtn" id="khSetupBtn" type="button">إعداد الختمة</button>
</main>
"""

SHEETS_HTML = r"""
<div class="m-sheet" id="khSetup" hidden role="dialog" aria-modal="true" aria-label="إعداد الختمة">
  <div class="m-sheet-panel">
    <div class="m-sheet-head"><strong>خطة الختمة</strong><button class="btn ghost" id="khSetupClose" type="button">إغلاق</button></div>
    <div class="kh-tabs">
      <button type="button" id="khModeFull" class="on">ختمة كاملة</button>
      <button type="button" id="khModeRange">ختمة مخصصة</button>
    </div>
    <div class="kh-row2" id="khRangeRow" hidden>
      <select id="khFrom" class="mq-search-in" aria-label="من جزء"></select>
      <span class="muted">إلى</span>
      <select id="khTo" class="mq-search-in" aria-label="إلى جزء"></select>
    </div>
    <div style="text-align:center;font-size:.82rem;color:var(--muted);font-weight:500" id="khDaysQ">عاوز تختم في قد إيه؟</div>
    <div class="kh-stepper">
      <button type="button" id="khDaysUp" aria-label="زيادة الأيام">+</button>
      <b id="khDaysVal">٤٥ يوم</b>
      <button type="button" id="khDaysDn" aria-label="إنقاص الأيام">−</button>
    </div>
    <div class="kh-calc" id="khCalc"></div>
    <div class="kh-note">اختار أي عدد أيام، مش بس ٣٠/٦٠/٩٠. ولو فاتك يوم، الصفحات الباقية بتتوزع على الأيام الفاضلة لوحدها زي ما هو معمول حالياً.</div>
    <div class="kh-note" id="khArchWarn" hidden>عندك خطة شغالة: البدء هيأرشفها ويحفظ تقدمها، ومش هيتحسب منها حاجة ضايعة.</div>
    <button class="btn" id="khStart" type="button" style="background:linear-gradient(160deg,#0e5b50,#2e8a79);border:0;color:#fff;font-weight:800">ابدأ الختمة</button>
  </div>
</div>
<div class="kh-ovl" id="khMile" hidden>
  <div class="kh-modal">
    <svg width="86" height="86" viewBox="0 0 100 100" style="margin:0 auto;display:block">
      <path d="M50 4 L56.5 21 L74 14.5 L67 32 L84 38.5 L67 45 L74 62.5 L56.5 56 L50 73 L43.5 56 L26 62.5 L33 45 L16 38.5 L33 32 L26 14.5 L43.5 21 Z" fill="none" stroke="#e8cd8a" stroke-width="2.6" stroke-linejoin="round"/>
      <path d="M35 44 l10 11 20-23" fill="none" stroke="#e8cd8a" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
    <div class="ms">ما شاء الله، لا قوة إلا بالله</div>
    <div class="mt" id="khMileT">أتممت الجزء</div>
    <div class="mu" id="khMileU"></div>
    <button class="mb" id="khMileOk" type="button">الحمد لله، أكمل المسار</button>
  </div>
</div>
<div class="kh-fin" id="khFinish" hidden>
  <div class="rays"></div>
  <svg width="140" height="140" viewBox="0 0 150 150">
    <circle cx="75" cy="75" r="64" fill="none" stroke="rgba(232,205,138,.5)" stroke-width="1.6"/>
    <circle cx="75" cy="75" r="56" fill="none" stroke="#e8cd8a" stroke-width="2.4" stroke-dasharray="3 6"/>
    <path d="M75 34 C62 26.5 44 26.5 33 30 v40 c12-3.5 29-3.5 42 3.5z" fill="#f6ecd2"/>
    <path d="M75 34 C88 26.5 106 26.5 117 30 v40 c-12-3.5-29-3.5-42 3.5z" fill="#eadcb8"/>
    <path d="M75 34 v39.5" stroke="#b79a5a" stroke-width="1.8"/>
    <path d="M75 96 l4 8 9 1.5 -6.5 6.4 1.5 9 -8-4.4 -8 4.4 1.5-9 -6.5-6.4 9-1.5z" fill="#e8cd8a"/>
  </svg>
  <div class="big">تمت الختمة</div>
  <div class="tq">تَقَبَّلَ اللهُ مِنْكَ وجَعَلَهُ شاهِداً لَكَ يَوْمَ تَلْقاهُ</div>
  <div class="stats">
    <div class="kh-fchip"><b id="khFinPages">٦٠٤</b>صفحة</div>
    <div class="kh-fchip"><b id="khFinDays">٤٥</b>يوماً</div>
    <div class="kh-fchip"><b id="khFinCount">الأولى</b>ختماتك</div>
  </div>
  <div class="dua">
    <div class="d1">يُستحبّ الدعاء عند ختم القرآن</div>
    <div class="d2" style="text-align:center;word-spacing:normal">عن أنس بن مالك رضي الله عنه: كان إذا ختم القرآن جمع أهله ودعا — أثرٌ ثابت</div>
  </div>
  <div class="btns">
    <button class="b1" id="khFinDua" type="button">دعاء الختم</button>
    <button class="b2" id="khFinNew" type="button">ختمة جديدة</button>
  </div>
  <button class="b3" id="khFinClose" type="button">إغلاق</button>
</div>
<div class="m-sheet" id="khDua" hidden role="dialog" aria-modal="true" aria-label="دعاء الختم">
  <div class="m-sheet-panel">
    <div class="m-sheet-head"><strong>دعاء الختم</strong><button class="btn ghost" id="khDuaClose" type="button">إغلاق</button></div>
    <div id="khDuaBody" style="display:grid;gap:10px"></div>
  </div>
</div>
"""

# ---------- JS: helpers + render + celebrate ----------
JS1 = r"""
  // r140: مسار الختمة — شاشة الختمة والتايل والاحتفالات
  function khJuzOf(p) { return MUSHAF_DATA.J[p - 1] | 0; }
  function khRangePagesFor(f, t) { var n = 0, p, j; for (p = 1; p <= 604; p++) { j = khJuzOf(p); if (j >= f && j <= t) n++; } return n; }
  function khTotalPages() { return (KH.mode === "range") ? khRangePagesFor(KH.from, KH.to) : 604; }
  function khJuzCount() { return (KH.mode === "range") ? (KH.to - KH.from + 1) : 30; }
  function khJuzPages() { var f = (KH.mode === "range") ? KH.from : 1, t = (KH.mode === "range") ? KH.to : 30, a = [], j; for (j = f; j <= t; j++) a.push(khRangePagesFor(j, j)); return a; }
  function khCompletedJuz(total) { var a = khJuzPages(), c = 0, i, s = 0; for (i = 0; i < a.length; i++) { s += a[i]; if (total >= s) c++; } return Math.min(c, a.length); }
  function khTodayCount() { var a = wirdToday(), f = (KH.mode === "range") ? KH.from : 1, t = (KH.mode === "range") ? KH.to : 30, n = 0, i, j; for (i = 0; i < a.length; i++) { j = khJuzOf(a[i]); if (j >= f && j <= t) n++; } return n; }
  function khPosPage() { var f = (KH.mode === "range") ? KH.from : 1, t = (KH.mode === "range") ? KH.to : 30, p = 1; while (p <= 604 && khJuzOf(p) < f) p++; var info = khInfo(), off = info ? info.total : 0; var last = p + khRangePagesFor(f, t) - 1; return Math.min(last, p + Math.max(0, off)); }
  function arOrd(n) { var o = ["الأول","الثاني","الثالث","الرابع","الخامس","السادس","السابع","الثامن","التاسع","العاشر","الحادي عشر","الثاني عشر","الثالث عشر","الرابع عشر","الخامس عشر","السادس عشر","السابع عشر","الثامن عشر","التاسع عشر","العشرون","الحادي والعشرون","الثاني والعشرون","الثالث والعشرون","الرابع والعشرون","الخامس والعشرون","السادس والعشرون","السابع والعشرون","الثامن والعشرون","التاسع والعشرون","الثلاثون"]; return o[n - 1] || String(n); }
  function arOrdF(n) { var o = ["الأولى","الثانية","الثالثة","الرابعة","الخامسة","السادسة","السابعة","الثامنة","التاسعة","العاشرة"]; return o[n - 1] || ("رقم " + arNum(n)); }
  // الأحاديث والآثار المعتمدة (كلها متحقَّق منها بمصادرها؛ الآثار موقوفة وموضّحة كده)
  var KH_HADITH = [
    { t: "خَيْرُكُمْ مَنْ تَعَلَّمَ الْقُرْآنَ وَعَلَّمَهُ", s: "صحيح البخاري ٥٠٢٧ • عن عثمان بن عفان" },
    { t: "اقْرَءُوا الْقُرْآنَ فَإِنَّهُ يَأْتِي يَوْمَ الْقِيَامَةِ شَفِيعًا لِأَصْحَابِهِ", s: "صحيح مسلم ٨٠٤ • عن أبي أمامة الباهلي" },
    { t: "الْمَاهِرُ بِالْقُرْآنِ مَعَ السَّفَرَةِ الْكِرَامِ الْبَرَرَةِ، وَالَّذِي يَقْرَأُ الْقُرْآنَ وَيَتَتَعْتَعُ فِيهِ وَهُوَ عَلَيْهِ شَاقٌّ لَهُ أَجْرَانِ", s: "متفق عليه: البخاري ٤٩٣٧ ومسلم ٧٩٨ • عن عائشة" },
    { t: "مَنْ قَرَأَ حَرْفًا مِنْ كِتَابِ اللَّهِ فَلَهُ بِهِ حَسَنَةٌ، وَالْحَسَنَةُ بِعَشْرِ أَمْثَالِهَا، لَا أَقُولُ الٓمٓ حَرْفٌ، وَلَكِنْ أَلِفٌ حَرْفٌ وَلَامٌ حَرْفٌ وَمِيمٌ حَرْفٌ", s: "سنن الترمذي ٢٩١٠ وقال: حسن صحيح • عن ابن مسعود" },
    { t: "مَثَلُ الْمُؤْمِنِ الَّذِي يَقْرَأُ الْقُرْآنَ كَمَثَلِ الْأُتْرُجَّةِ: رِيحُهَا طَيِّبٌ وَطَعْمُهَا طَيِّبٌ", s: "متفق عليه: البخاري ٥٤٢٧ ومسلم • عن أبي موسى الأشعري" },
    { t: "إِنَّ الَّذِي لَيْسَ فِي جَوْفِهِ شَيْءٌ مِنَ الْقُرْآنِ كَالْبَيْتِ الْخَرِبِ", s: "سنن الترمذي ٢٩١٣ وقال: حسن صحيح • عن ابن عباس" },
    { t: "كان إذا ختم القرآن جمع أهله وولده ودعا", s: "أثر عن أنس بن مالك رضي الله عنه • ثابت، ثبّته الدارقطني والبيهقي" },
    { t: "تتنزَّل الرحمة عند ختم القرآن", s: "أثر عن مجاهد رحمه الله • موقوف، رواه ابن أبي داود" },
    { t: "مَنْ خَتَمَ الْقُرْآنَ فَلَهُ دَعْوَةٌ مُسْتَجَابَةٌ", s: "أثر عن ابن مسعود رضي الله عنه • موقوف" }
  ];
  function renderKhatma() {
    var info = khInfo(), tot = khTotalPages(), jc = khJuzCount();
    var chip = document.getElementById("khPlanChip");
    if (info) { chip.hidden = false; chip.textContent = (KH.mode === "range" ? "ختمة مخصصة" : "ختمة كاملة") + " • " + arNum(KH.plan) + " يوم"; } else chip.hidden = true;
    document.getElementById("khEmpty").hidden = !!info;
    document.getElementById("khWirdCard").hidden = !info;
    document.getElementById("khTrackWrap").hidden = !info;
    document.getElementById("khStats").hidden = !info;
    var done = info ? khCompletedJuz(info.total) : 0;
    var pct = info ? Math.min(100, Math.round(info.total / Math.max(1, tot) * 100)) : 0;
    document.getElementById("khRing").setAttribute("stroke-dasharray", (364.4 * pct / 100).toFixed(1) + " 364.4");
    document.getElementById("khRingT1").textContent = info ? (arNum(done) + " من " + arNum(jc)) : "";
    document.getElementById("khRingT2").textContent = info ? ("جزءاً • " + arNum(pct) + "٪") : "";
    var cta = document.getElementById("khCta");
    if (info) {
      document.getElementById("khWirdGoal").textContent = arNum(info.target) + " صفحة";
      document.getElementById("khWirdRead").textContent = arNum(info.read) + " منها";
      document.getElementById("khWirdBar").style.width = Math.min(100, Math.round(info.read / Math.max(1, info.target) * 100)) + "%";
      cta.childNodes[0].nodeValue = info.finished ? "الحمد لله، تمّت الختمة" : "كمّل ختمتك";
      document.getElementById("khCtaSub").textContent = info.finished ? "تَقَبَّلَ اللهُ منك" : ("من حيث توقفت: صفحة " + arNum(khPosPage()));
      var dots = document.getElementById("khDots"), i, d;
      dots.textContent = "";
      for (i = 1; i <= jc; i++) {
        d = document.createElement("span");
        d.className = "kh-jd " + (i <= done ? "kh-done" : (i === done + 1 ? "kh-cur" : "kh-pending"));
        d.textContent = i <= done ? "✓" : (i === done + 1 ? arNum((KH.mode === "range" ? KH.from : 1) + i - 1) : "");
        dots.appendChild(d);
      }
      document.getElementById("khTrackCnt").textContent = arNum(done) + " / " + arNum(jc) + " مكتملاً";
      document.getElementById("khStPrev").textContent = arNum((KH.archive || []).length);
      document.getElementById("khStDays").textContent = arNum(info.daysLeft);
      document.getElementById("khStPages").textContent = arNum(Math.max(0, tot - info.total));
    } else {
      cta.childNodes[0].nodeValue = "ابدأ ختمتك";
      document.getElementById("khCtaSub").textContent = "حدد خطتك في أقل من دقيقة";
    }
    var hc = document.getElementById("khHadith");
    if (KH_HADITH.length) {
      var di = Math.floor(Date.now() / 86400000) % KH_HADITH.length;
      document.getElementById("khHadithTxt").textContent = "«" + KH_HADITH[di].t + "»";
      document.getElementById("khHadithSrc").textContent = KH_HADITH[di].s + " • يتجدد يومياً";
      hc.hidden = false;
    } else hc.hidden = true;
  }
  function renderKhatmaTile() {
    var bar = document.getElementById("khTileBar"), txt = document.getElementById("khTileTxt"), ring = document.getElementById("khTileRing");
    if (!bar || !txt) return;
    var info = khInfo();
    if (!info) { bar.style.width = "0%"; txt.textContent = "ابدأ ختمتك"; if (ring) ring.setAttribute("stroke-dasharray", "0 138.2"); return; }
    var tot = khTotalPages(), pct = Math.min(100, Math.round(info.total / Math.max(1, tot) * 100));
    bar.style.width = pct + "%";
    txt.textContent = arNum(khCompletedJuz(info.total)) + " من " + arNum(khJuzCount()) + " جزء";
    if (ring) ring.setAttribute("stroke-dasharray", (138.2 * pct / 100).toFixed(1) + " 138.2");
  }
  function khShowFinish(info) {
    document.getElementById("khFinPages").textContent = arNum(khTotalPages());
    document.getElementById("khFinDays").textContent = arNum(dayDiff(KH.start, khKey()) + 1);
    document.getElementById("khFinCount").textContent = arOrdF((KH.archive || []).length + 1);
    document.getElementById("khFinish").hidden = false;
  }
  window.__khCelebrate = function () {
    var info = khInfo(); renderKhatmaTile(); if (!info) return;
    var done = khCompletedJuz(info.total), jc = khJuzCount();
    if (info.finished && !KH.done) { KH.done = true; KH.msJuz = done; saveKH(); khShowFinish(info); return; }
    if (done > (KH.msJuz | 0)) {
      KH.msJuz = done; saveKH();
      var absJuz = (KH.mode === "range" ? KH.from : 1) + done - 1;
      document.getElementById("khMileT").textContent = "أتممت الجزء " + arOrd(absJuz);
      var left = jc - done, extra = "";
      if (jc >= 10 && done === Math.floor(jc / 2)) extra = "وصلت نصف الطريق! ";
      else if (left === 3) extra = "على بُعد ٣ أجزاء فقط! ";
      document.getElementById("khMileU").textContent = left > 0 ? (extra + "فاصلك عن الختمة " + arNum(left) + " جزءاً • وفّقك الله") : "";
      document.getElementById("khMile").hidden = false;
    }
  };
"""

# ---------- JS: setup + dua sheet + listeners + init ----------
JS2 = r"""
  var khSelMode = "full", khSelDays = 45;
  function khSetupCalc() {
    var f = parseInt(document.getElementById("khFrom").value, 10) || 1;
    var t = parseInt(document.getElementById("khTo").value, 10) || 30;
    if (f > t) { var x = f; f = t; t = x; document.getElementById("khFrom").value = String(f); document.getElementById("khTo").value = String(t); }
    var tot = (khSelMode === "range") ? khRangePagesFor(f, t) : 604;
    var per = Math.max(1, Math.ceil(tot / khSelDays));
    document.getElementById("khCalc").textContent = arNum(tot) + " صفحة ÷ " + arNum(khSelDays) + " يوم = هدفك اليومي: " + arNum(per) + " صفحة";
    document.getElementById("khDaysVal").textContent = arNum(khSelDays) + " يوم";
    document.getElementById("khDaysQ").textContent = khSelMode === "range" ? "عاوز تختم النطاق ده في قد إيه؟" : "عاوز تختم المصحف كله في قد إيه؟";
  }
  function khOpenSetup() {
    khSelMode = (KH.mode === "range") ? "range" : "full";
    khSelDays = KH.plan || 45;
    document.getElementById("khModeFull").classList.toggle("on", khSelMode === "full");
    document.getElementById("khModeRange").classList.toggle("on", khSelMode === "range");
    document.getElementById("khRangeRow").hidden = khSelMode !== "range";
    document.getElementById("khFrom").value = String(KH.from || 1);
    document.getElementById("khTo").value = String(KH.to || 30);
    document.getElementById("khArchWarn").hidden = !KH.plan;
    khSetupCalc();
    document.getElementById("khSetup").hidden = false;
  }
  function khStartPlan() {
    var f = parseInt(document.getElementById("khFrom").value, 10) || 1;
    var t = parseInt(document.getElementById("khTo").value, 10) || 30;
    if (f > t) { var x = f; f = t; t = x; }
    if (KH.plan && KH.start) KH.archive = (KH.archive || []).concat([{ plan: KH.plan, start: KH.start, end: khKey(), log: KH.log, mode: KH.mode, from: KH.from, to: KH.to }]).slice(-12);
    KH.plan = khSelDays; KH.start = khKey(); KH.log = {};
    KH.mode = khSelMode; KH.from = (khSelMode === "range") ? f : 1; KH.to = (khSelMode === "range") ? t : 30;
    KH.msJuz = 0; KH.done = false; saveKH();
    var sel = document.getElementById("khatmaPlan"), found = false, i;
    for (i = 0; i < sel.options.length; i++) if (parseInt(sel.options[i].value, 10) === khSelDays) found = true;
    if (!found) { var o = document.createElement("option"); o.value = String(khSelDays); o.textContent = "ختمة " + arNum(khSelDays) + " يوم"; sel.appendChild(o); }
    sel.value = String(khSelDays);
    document.getElementById("khSetup").hidden = true;
    renderWird(); renderKhatma(); renderKhatmaTile();
    showAppToast("بدأت ختمتك، وفّقك الله");
  }
  function khRenderDua() {
    var body = document.getElementById("khDuaBody"), i, div;
    body.textContent = "";
    var s1 = document.createElement("div"); s1.className = "kh-sec"; s1.textContent = "أدعية من القرآن الكريم"; body.appendChild(s1);
    for (i = 0; i < KH_DUA.quran.length; i++) {
      div = document.createElement("div"); div.className = "kh-dua-item";
      var q = document.createElement("div"); q.className = "kh-q"; q.textContent = KH_DUA.quran[i].t; div.appendChild(q);
      var r = document.createElement("div"); r.className = "kh-ref"; r.textContent = KH_DUA.quran[i].ref; div.appendChild(r);
      body.appendChild(div);
    }
    var s2 = document.createElement("div"); s2.className = "kh-sec"; s2.textContent = "أدعية جامعة من السنة الصحيحة"; body.appendChild(s2);
    for (i = 0; i < KH_DUA.sunnah.length; i++) {
      div = document.createElement("div"); div.className = "kh-dua-item";
      var h = document.createElement("div"); h.className = "kh-h"; h.textContent = KH_DUA.sunnah[i].t; div.appendChild(h);
      var r2 = document.createElement("div"); r2.className = "kh-ref"; r2.textContent = KH_DUA.sunnah[i].s; div.appendChild(r2);
      body.appendChild(div);
    }
    var s3 = document.createElement("div"); s3.className = "kh-sec"; s3.textContent = "دعاء الختم المتداول "; body.appendChild(s3);
    var cav = document.createElement("span"); cav.className = "kh-caveat"; cav.textContent = "دعاء مشهور متداول، غير مأثور عن النبي ﷺ"; s3.appendChild(cav);
    div = document.createElement("div"); div.className = "kh-dua-item";
    var h3 = document.createElement("div"); h3.className = "kh-h"; h3.textContent = KH_DUA.famous.t; div.appendChild(h3);
    var r3 = document.createElement("div"); r3.className = "kh-ref"; r3.textContent = KH_DUA.famous.s; div.appendChild(r3);
    body.appendChild(div);
  }
  (function () {
    var fSel = document.getElementById("khFrom"), tSel = document.getElementById("khTo"), i, o;
    for (i = 1; i <= 30; i++) {
      o = document.createElement("option"); o.value = String(i); o.textContent = "الجزء " + arNum(i); fSel.appendChild(o);
      o = document.createElement("option"); o.value = String(i); o.textContent = "الجزء " + arNum(i); tSel.appendChild(o);
    }
    tSel.value = "30";
    document.getElementById("tileKhatma").addEventListener("click", function () { showView("khatma"); });
    document.getElementById("khCta").addEventListener("click", function () {
      var info = khInfo();
      if (!info) { khOpenSetup(); return; }
      if (info.finished) { khShowFinish(info); return; }
      goPage(khPosPage()); showView("mushaf");
    });
    document.getElementById("khSetupBtn").addEventListener("click", khOpenSetup);
    document.getElementById("khSetupClose").addEventListener("click", function () { document.getElementById("khSetup").hidden = true; });
    document.getElementById("khModeFull").addEventListener("click", function () { khSelMode = "full"; document.getElementById("khModeFull").classList.add("on"); document.getElementById("khModeRange").classList.remove("on"); document.getElementById("khRangeRow").hidden = true; khSetupCalc(); });
    document.getElementById("khModeRange").addEventListener("click", function () { khSelMode = "range"; document.getElementById("khModeRange").classList.add("on"); document.getElementById("khModeFull").classList.remove("on"); document.getElementById("khRangeRow").hidden = false; khSetupCalc(); });
    document.getElementById("khDaysUp").addEventListener("click", function () { khSelDays = Math.min(180, khSelDays + 1); khSetupCalc(); });
    document.getElementById("khDaysDn").addEventListener("click", function () { khSelDays = Math.max(7, khSelDays - 1); khSetupCalc(); });
    fSel.addEventListener("change", khSetupCalc); tSel.addEventListener("change", khSetupCalc);
    document.getElementById("khStart").addEventListener("click", khStartPlan);
    document.getElementById("khMileOk").addEventListener("click", function () { document.getElementById("khMile").hidden = true; });
    document.getElementById("khFinClose").addEventListener("click", function () { document.getElementById("khFinish").hidden = true; });
    document.getElementById("khFinDua").addEventListener("click", function () { document.getElementById("khFinish").hidden = true; khRenderDua(); document.getElementById("khDua").hidden = false; });
    document.getElementById("khFinNew").addEventListener("click", function () { document.getElementById("khFinish").hidden = true; khOpenSetup(); });
    document.getElementById("khDuaClose").addEventListener("click", function () { document.getElementById("khDua").hidden = true; });
    window.__khatmaRender = renderKhatma;
    renderKhatmaTile();
  })();
"""

KH_DUA_JS = r"""  var KH_DUA = {"quran": [{"t": "رَبَّنَآ ءَاتِنَا فِى ٱلدُّنْيَا حَسَنَةً وَفِى ٱلْـَٔاخِرَةِ حَسَنَةً وَقِنَا عَذَابَ ٱلنَّارِ", "ref": "البقرة ٢٠١"}, {"t": "رَبَّنَا لَا تُزِغْ قُلُوبَنَا بَعْدَ إِذْ هَدَيْتَنَا وَهَبْ لَنَا مِن لَّدُنكَ رَحْمَةً ۚ إِنَّكَ أَنتَ ٱلْوَهَّابُ", "ref": "آل عمران ٨"}, {"t": "رَبَّنَا ٱغْفِرْ لِى وَلِوَٰلِدَىَّ وَلِلْمُؤْمِنِينَ يَوْمَ يَقُومُ ٱلْحِسَابُ", "ref": "إبراهيم ٤١"}, {"t": "رَبَّنَا هَبْ لَنَا مِنْ أَزْوَٰجِنَا وَذُرِّيَّـٰتِنَا قُرَّةَ أَعْيُنٍ وَٱجْعَلْنَا لِلْمُتَّقِينَ إِمَامًا", "ref": "الفرقان ٧٤"}, {"t": "رَبَّنَآ أَتْمِمْ لَنَا نُورَنَا وَٱغْفِرْ لَنَآ ۖ إِنَّكَ عَلَىٰ كُلِّ شَىْءٍ قَدِيرٌ", "ref": "التحريم ٨"}, {"t": "رَبَّنَا لَا تُؤَاخِذْنَآ إِن نَّسِينَآ أَوْ أَخْطَأْنَا ۚ رَبَّنَا وَلَا تَحْمِلْ عَلَيْنَآ إِصْرًا كَمَا حَمَلْتَهُۥ عَلَى ٱلَّذِينَ مِن قَبْلِنَا ۚ رَبَّنَا وَلَا تُحَمِّلْنَا مَا لَا طَاقَةَ لَنَا بِهِۦ ۖ وَٱعْفُ عَنَّا وَٱغْفِرْ لَنَا وَٱرْحَمْنَآ ۚ أَنتَ مَوْلَىٰنَا فَٱنصُرْنَا عَلَى ٱلْقَوْمِ ٱلْكَـٰفِرِينَ", "ref": "البقرة ٢٨٦"}], "sunnah": [{"t": "اللَّهُمَّ إِنِّي أَسْأَلُكَ مِنَ الْخَيْرِ كُلِّهِ عَاجِلِهِ وَآجِلِهِ، مَا عَلِمْتُ مِنْهُ وَمَا لَمْ أَعْلَمْ، وَأَعُوذُ بِكَ مِنَ الشَّرِّ كُلِّهِ عَاجِلِهِ وَآجِلِهِ، مَا عَلِمْتُ مِنْهُ وَمَا لَمْ أَعْلَمْ، اللَّهُمَّ إِنِّي أَسْأَلُكَ مِنْ خَيْرِ مَا سَأَلَكَ عَبْدُكَ وَنَبِيُّكَ، وَأَعُوذُ بِكَ مِنْ شَرِّ مَا عَاذَ بِهِ عَبْدُكَ وَنَبِيُّكَ، اللَّهُمَّ إِنِّي أَسْأَلُكَ الْجَنَّةَ وَمَا قَرَّبَ إِلَيْهَا مِنْ قَوْلٍ أَوْ عَمَلٍ، وَأَعُوذُ بِكَ مِنَ النَّارِ وَمَا قَرَّبَ إِلَيْهَا مِنْ قَوْلٍ أَوْ عَمَلٍ، وَأَسْأَلُكَ أَنْ تَجْعَلَ كُلَّ قَضَاءٍ قَضَيْتَهُ لِي خَيْرًا", "s": "رواه ابن ماجه (٣٨٤٦) وصححه الألباني • السلسلة الصحيحة ١٥٤٢"}, {"t": "اللَّهُمَّ أَصْلِحْ لِي دِينِيَ الَّذِي هُوَ عِصْمَةُ أَمْرِي، وَأَصْلِحْ لِي دُنْيَايَ الَّتِي فِيهَا مَعَاشِي، وَأَصْلِحْ لِي آخِرَتِي الَّتِي فِيهَا مَعَادِي، وَاجْعَلِ الْحَيَاةَ زِيَادَةً لِي فِي كُلِّ خَيْرٍ، وَاجْعَلِ الْمَوْتَ رَاحَةً لِي مِنْ كُلِّ شَرٍّ", "s": "صحيح مسلم (٢٧٢٠)"}], "famous": {"t": "اللَّهُمَّ ارْحَمْنِي بِالْقُرْآنِ، وَاجْعَلْهُ لِي إِمَامًا وَنُورًا وَهُدًى وَرَحْمَةً، اللَّهُمَّ ذَكِّرْنِي مِنْهُ مَا نُسِّيتُ، وَعَلِّمْنِي مِنْهُ مَا جَهِلْتُ، وَارْزُقْنِي تِلَاوَتَهُ آنَاءَ اللَّيْلِ وَأَطْرَافَ النَّهَارِ، وَاجْعَلْهُ لِي حُجَّةً يَا رَبَّ الْعَالَمِينَ", "s": "دعاء مشهور متداول في كتب الأدعية، يجوز الدعاء به، ولا يثبت عن النبي ﷺ"}};
"""

def apply_all(s):
    # 1) CSS
    s = insert_before(s, "</head>", "<style>\n" + CSS + "\n</style>\n")
    # 2) khatma tile after the Quran tile
    s = insert_after(s, '<span class="lbl">القرآن الكريم</span>\n    </button>', TILE_HTML)
    # 3) view + sheets after the athar view
    s = insert_after(s, '<main class="wrap float" id="view-athar" hidden></main>', VIEW_HTML + SHEETS_HTML)
    # 4) register the view
    s = rep(s, 'tasbeeh: document.getElementById("tasbeeh"), settings: document.getElementById("view-settings") };',
               'tasbeeh: document.getElementById("tasbeeh"), khatma: document.getElementById("view-khatma"), settings: document.getElementById("view-settings") };')
    # 5) title
    s = rep(s, 'tasbeeh: "المسبحة", settings: "الإعدادات" };',
               'tasbeeh: "المسبحة", khatma: "مسار الختمة", settings: "الإعدادات" };')
    # 6) render hook on navigation
    s = insert_after(s, 'if (name === "qibla") { try { render(); } catch (e) {} }',
               '\n    if (name === "khatma" && window.__khatmaRender) window.__khatmaRender();')
    # 7) normalize loaded KH + archive-total helper
    s = rep(s, 'KH = { plan: kh0.plan | 0, start: String(kh0.start || ""), log: kh0.log || {}, archive: Array.isArray(kh0.archive) ? kh0.archive : [] }; } catch (e) {}',
               'KH = { plan: kh0.plan | 0, start: String(kh0.start || ""), log: kh0.log || {}, archive: Array.isArray(kh0.archive) ? kh0.archive : [], mode: (kh0.mode === "range" ? "range" : "full"), from: kh0.from | 0 || 1, to: kh0.to | 0 || 30, msJuz: kh0.msJuz | 0, done: !!kh0.done }; } catch (e) {}\n'
               '  if (KH.mode !== "range") { KH.mode = "full"; KH.from = 1; KH.to = 30; }\n'
               '  function khEntryTotal(e) { return (e && e.mode === "range") ? khRangePagesFor(e.from | 0 || 1, e.to | 0 || 30) : 604; }')
    # 8) khTouch: count in-range pages + celebrate
    s = rep(s, '  function khTouch() { if (!KH.plan) return; if (wirdConfirmed()) KH.log[khKey()] = wirdToday().length; else delete KH.log[khKey()]; saveKH(); }',
               '  function khTouch() { if (!KH.plan) return; if (wirdConfirmed()) KH.log[khKey()] = khTodayCount(); else delete KH.log[khKey()]; saveKH(); if (window.__khCelebrate) window.__khCelebrate(); }')
    # 9) khInfo: range-aware totals
    s = rep(s, '''  function khInfo() {
    if (!KH.plan) return null;
    var today = khKey();
    if (!KH.start) { KH.start = today; saveKH(); }
    var elapsed = Math.max(0, dayDiff(KH.start, today));
    var before = 0;
    Object.keys(KH.log).forEach(function (k) { if (k < today && k >= KH.start) before += KH.log[k] | 0; });
    var readToday = wirdConfirmed() ? wirdToday().length : 0;
    var left = Math.max(0, 604 - before);
    var daysLeft = Math.max(1, KH.plan - elapsed);
    var target = Math.min(604, Math.ceil(left / daysLeft));
    return { target: target, read: readToday, total: before + readToday, finished: before + readToday >= 604, daysLeft: daysLeft };
  }''',
               '''  function khInfo() {
    if (!KH.plan) return null;
    var today = khKey();
    if (!KH.start) { KH.start = today; saveKH(); }
    var elapsed = Math.max(0, dayDiff(KH.start, today));
    var before = 0;
    Object.keys(KH.log).forEach(function (k) { if (k < today && k >= KH.start) before += KH.log[k] | 0; });
    var readToday = wirdConfirmed() ? khTodayCount() : 0;
    var tot = khTotalPages();
    var left = Math.max(0, tot - before);
    var daysLeft = Math.max(1, KH.plan - elapsed);
    var target = Math.min(tot, Math.ceil(left / daysLeft));
    return { target: target, read: readToday, total: before + readToday, finished: before + readToday >= tot, daysLeft: daysLeft };
  }''')
    # 10) applyKhatmaPlan (old options sheet): archive with mode + reset to full mode
    s = rep(s, 'if (KH.plan && KH.start) KH.archive = (KH.archive || []).concat([{ plan: KH.plan, start: KH.start, end: khKey(), log: KH.log }]).slice(-12);',
               'if (KH.plan && KH.start) KH.archive = (KH.archive || []).concat([{ plan: KH.plan, start: KH.start, end: khKey(), log: KH.log, mode: KH.mode, from: KH.from, to: KH.to }]).slice(-12);')
    s = rep(s, '    KH.plan = v; KH.start = v ? khKey() : ""; KH.log = {}; saveKH(); khPending = null;',
               '    KH.plan = v; KH.start = v ? khKey() : ""; KH.log = {}; KH.mode = "full"; KH.from = 1; KH.to = 30; KH.msJuz = 0; KH.done = false; saveKH(); khPending = null;')
    # 11) wird info line: range-aware total
    s = rep(s, 'arNum(kh.total) + " من " + arNum(604))',
               'arNum(kh.total) + " من " + arNum(khTotalPages()))')
    # 12) archive line: entry-aware total
    s = rep(s, 'arNum(khSummary(last)) + " من " + arNum(604) + " صفحة."',
               'arNum(khSummary(last)) + " من " + arNum(khEntryTotal(last)) + " صفحة."')
    # 13) main khatma JS block
    s = insert_after(s, 'document.getElementById("wirdConfirm").addEventListener("click", wirdConfirmToggle);',
               '\n' + JS1 + KH_DUA_JS + JS2)
    return s

def main():
    src = sys.argv[1] if len(sys.argv) > 1 else "index.html"
    s = io.open(src, encoding="utf-8").read()
    s = apply_all(s)
    io.open(src, "w", encoding="utf-8").write(s)
    print("r140 applied: مسار الختمة")

if __name__ == "__main__":
    main()
