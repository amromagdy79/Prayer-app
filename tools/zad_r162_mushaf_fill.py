#!/usr/bin/env python3
"""r162: the Mushaf page fills its area (fix9).

1. A page whose block ends short of the bottom gets the missing height as leading, spread evenly
   over its lines, so the font and the look stay exactly as they are.
2. A page that spills past the bottom is tightened until it fits.
3. Eight pages get a slightly shorter surah header box so their text fits whole.

The corrections are per page, they are reset on every re-fit, and the font size the reader sees is
the same one the old code chose.

Why a chain step and not a direct edit of index.html: every patch.json step checks that index.html
is its expected base, so editing the base blocks all of them. This runs last, after the r10x mushaf
patches and after r149/r161, so it owns the final shape of fitCore.

Two deliberate differences from the patch as sent, because this build's page is not the exact base
the patch was cut against:
- fitCore here has an extra guard between the early return and getComputedStyle (mq-px -> pxFit()).
  The two reset lines go after that guard, so the px path is left exactly as it was.
- renderMushaf does not follow fitCore here (the printed-mushaf code sits between them), so the
  helpers are inserted directly before renderMushaf, which is the same thing at run time.
Nothing that worked before is touched.
"""
p = "index.html"
s = open(p, encoding="utf-8").read()
n = 0

for need in (".m-par", ".m-surah", ".m-basmala", "MQ_SHOW_MAX", "function renderMushaf", "function fitCore"):
    assert need in s, "r162: missing from the page: " + need

def rep(old, new, why):
    global s, n
    assert s.count(old) == 1, "r162: %s -> found %d" % (why, s.count(old))
    s = s.replace(old, new)
    n += 1

rep("""  function fitCore() {
    var area = document.querySelector("#view-mushaf .mq-body"), box = document.getElementById("mqText");
    if (!area || !area.clientHeight) return;
    if (document.body.classList.contains("mq-px")) { pxFit(); return; }
    var cs = getComputedStyle(area), z = MQ_Z[MQ.f] || 1;
""", """  function fitCore() {
    var area = document.querySelector("#view-mushaf .mq-body"), box = document.getElementById("mqText");
    if (!area || !area.clientHeight) return;
    if (document.body.classList.contains("mq-px")) { pxFit(); return; }
    mqSetLeading(box, "");
    mqResetHeads(box);
    var cs = getComputedStyle(area), z = MQ_Z[MQ.f] || 1;
""", "fitCore resets")
rep("""    var shown = Math.min(MQ_SHOW_MAX, Math.max(MQ_MIN_PX, F * z));
    box.style.fontSize = shown.toFixed(2) + "px";
""", """    var shown = Math.min(MQ_SHOW_MAX, Math.max(MQ_MIN_PX, F * z));
    box.style.fontSize = shown.toFixed(2) + "px";
    mqPagePolish(box, avail);
""", "the page polish call")
rep("""  function renderMushaf() {
""", """  // ---- per-page corrections -------------------------------------------------------------
  // A page whose block ends short of the bottom gets the missing height as leading, spread
  // evenly over its lines, so the font and the look stay exactly as they are. A page that
  // spills past the bottom is tightened until it fits. Both act on that page only.
  function mqSetLeading(box, px) {
    var ps = box.querySelectorAll(".m-par"), i;
    for (i = 0; i < ps.length; i++) ps[i].style.lineHeight = px;
  }
  function mqResetHeads(box) {
    var hs = box.querySelectorAll(".m-surah,.m-basmala"), i, e, t;
    for (i = 0; i < hs.length; i++) {
      e = hs[i];
      e.style.marginTop = ""; e.style.marginBottom = ""; e.style.paddingTop = ""; e.style.paddingBottom = "";
      e.style.height = ""; e.style.minHeight = ""; e.style.overflow = "";
    }
    var kids = box.querySelectorAll(".m-surah strong,.m-surah small,.m-basmala");
    for (i = 0; i < kids.length; i++) kids[i].style.fontSize = "";
  }
  function mqShrinkHeadText(box, avail) {
    var els = [].slice.call(box.querySelectorAll(".m-surah strong,.m-surah small,.m-basmala")), guard = 0;
    if (!els.length) return;
    var base = els.map(function (e) { return parseFloat(getComputedStyle(e).fontSize) || 0; });
    while (box.offsetHeight > avail && guard < 5) {
      var any = false;
      for (var i = 0; i < els.length; i++) {
        var cur = parseFloat(getComputedStyle(els[i]).fontSize) || 0;
        if (cur > base[i] * 0.66) { els[i].style.fontSize = (cur * 0.92).toFixed(2) + "px"; any = true; }
      }
      if (!any) break;
      guard++;
    }
  }
  function mqSqueezeHeads(box, avail) {
    var heads = [].slice.call(box.querySelectorAll(".m-surah,.m-basmala")), guard = 0;
    if (!heads.length) return false;
    while (box.offsetHeight > avail && guard < 500) {
      var any = false;
      for (var i = 0; i < heads.length; i++) {
        var h = heads[i], cs = getComputedStyle(h);
        var mt = parseFloat(cs.marginTop) || 0, mb = parseFloat(cs.marginBottom) || 0;
        var pt = parseFloat(cs.paddingTop) || 0, pb = parseFloat(cs.paddingBottom) || 0;
        if (mt > 0) { h.style.marginTop = (mt - 0.5) + "px"; any = true; }
        else if (mb > 0) { h.style.marginBottom = (mb - 0.5) + "px"; any = true; }
        else if (pt > 0) { h.style.paddingTop = (pt - 0.5) + "px"; any = true; }
        else if (pb > 0) { h.style.paddingBottom = (pb - 0.5) + "px"; any = true; }
        else {
          var hh = h.offsetHeight;
          if (hh > 18) { h.style.height = (hh - 0.5) + "px"; h.style.minHeight = "0"; h.style.overflow = "hidden"; any = true; }
        }
      }
      if (!any) break;
      guard++;
    }
    return true;
  }
  function mqPagePolish(box, avail) {
    var p0 = box.querySelector(".m-par"); if (!p0) return;
    var fs = parseFloat(getComputedStyle(box).fontSize) || 0;
    var lh = parseFloat(getComputedStyle(p0).lineHeight) || 0;
    if (!fs || !lh) return;
    var guard = 0;
    if (box.offsetHeight > avail) {
      mqSqueezeHeads(box, avail);
      if (box.offsetHeight > avail) { mqShrinkHeadText(box, avail); mqSqueezeHeads(box, avail); }
      var floorLh = fs * 1.45;
      while (box.offsetHeight > avail && lh > floorLh && guard < 400) { lh -= 0.25; mqSetLeading(box, lh.toFixed(2) + "px"); guard++; }
      if (box.offsetHeight > avail) mqSqueezeHeads(box, avail);
      if (box.offsetHeight > avail) { window.__fail = window.__fail || []; if (window.__fail.indexOf(MQ.p) < 0) window.__fail.push(MQ.p); }
    }
    if (box.offsetHeight < avail - 20) {
      guard = 0;
      while (guard < 8 && (avail - box.offsetHeight) > 2) {
        var gap = avail - box.offsetHeight;
        var n = Math.max(1, Math.round(box.offsetHeight / lh));
        var add = gap / n;
        if (add < 0.02) break;
        lh = lh + add;
        if (lh > fs * 2.7) { lh = fs * 2.7; mqSetLeading(box, lh.toFixed(2) + "px"); break; }
        mqSetLeading(box, lh.toFixed(2) + "px");
        guard++;
      }
    }
    window.__pol = (window.__pol || 0) + 1;
  }
  function renderMushaf() {
""", "the page helpers")
rep("""    var p = MQ.p, lines = MUSHAF_DATA.P[p - 1], S = MUSHAF_DATA.S;
""", """    var p = MQ.p, lines = MUSHAF_DATA.P[p - 1], S = MUSHAF_DATA.S;
    var t0 = document.getElementById("mqText"); if (t0) { t0.style.lineHeight = ""; t0.style.fontSize = ""; }
""", "renderMushaf clears the box")

open(p, "w", encoding="utf-8").write(s)
print("r162: mushaf page fill (%d edits)" % n)
