#!/usr/bin/env python3
# r141: the adhan screen (approved mockup v7): full-screen, prayer name and time, two round buttons
# top-right ("-" hides the screen and the adhan keeps playing, "x" stops it), the double-tap stop,
# a rotating free-licensed background and the next-prayer countdown at the bottom.
# The dua after the adhan is audio only (the Sha'rawi recording, played by the native service).
# No dua text card and no source line on the screen.
import sys

CSS = """
/* r141: adhan screen (approved v7) */
#adhanScreen{position:fixed;inset:0;z-index:96;display:flex;flex-direction:column;color:#f3ead2;overflow:hidden;background:#05100b}
#adhanScreen[hidden]{display:none!important}
#adhanScreen .as-photo{position:absolute;inset:0;background-size:cover;background-position:center;background-color:#08251b;transform:scale(1.03)}
#adhanScreen .as-veil{position:absolute;inset:0;background:linear-gradient(180deg,rgb(3 12 8 / .74) 0%,rgb(3 12 8 / .30) 32%,rgb(3 12 8 / .58) 64%,rgb(3 12 8 / .93) 100%)}
#adhanScreen .as-top{position:relative;display:flex;justify-content:flex-start;gap:10px;padding:18px 16px 0}
#adhanScreen .as-btn{width:46px;height:46px;border-radius:50%;background:rgb(12 24 18 / .55);border:1.4px solid rgb(255 255 255 / .55);color:#fff;font-size:22px;font-weight:700;line-height:1;display:flex;align-items:center;justify-content:center;cursor:pointer;padding:0}
#adhanScreen .as-btn.as-x{border-color:#e8cd8a;color:#f0dfae}
#adhanScreen .as-main{position:relative;margin:auto 0;text-align:center;padding:0 22px}
#adhanScreen .as-name{font-family:"Amiri",serif;font-size:clamp(2.4rem,13vw,3.4rem);font-weight:700;line-height:1.4;text-shadow:0 2px 18px rgb(0 0 0 / .6)}
#adhanScreen .as-time{font-size:1.35rem;font-weight:800;color:#e8cd8a;margin-top:6px;letter-spacing:.5px}
#adhanScreen .as-hint{margin-top:16px;font-size:.88rem;font-weight:700;color:rgb(243 234 210 / .84);line-height:1.9}
#adhanScreen .as-next{position:relative;margin:0 16px 10px;display:flex;align-items:center;justify-content:center;flex-wrap:wrap;gap:4px;border-radius:16px;background:rgb(255 255 255 / .08);border:1px solid rgb(232 205 138 / .28);padding:12px 16px;font-size:.86rem;font-weight:700;line-height:1.8}
#adhanScreen .as-next b{color:#e8cd8a;font-weight:800}
#adhanScreen .as-cred{position:relative;text-align:center;font-size:9px;font-weight:600;color:rgb(243 234 210 / .45);padding-bottom:14px}
body.as-on{overflow:hidden}
"""

MARKUP = """
<!-- r141: adhan screen (approved v7) -->
<div id="adhanScreen" hidden role="dialog" aria-label="شاشة الأذان">
  <div class="as-photo" id="asPhoto"></div>
  <div class="as-veil"></div>
  <div class="as-top">
    <button class="as-btn" id="asMin" type="button" aria-label="إخفاء الشاشة والأذان شغّال">−</button>
    <button class="as-btn as-x" id="asClose" type="button" aria-label="إيقاف الأذان">✕</button>
  </div>
  <div class="as-main">
    <div class="as-name" id="asName">الأذان</div>
    <div class="as-time" id="asTime"></div>
    <div class="as-hint">اضغط مرتين على الشاشة لإيقاف الأذان</div>
  </div>
  <div class="as-next" id="asNext"></div>
  <div class="as-cred">الخلفيات: ويكيميديا كومنز · رخصة حرة</div>
</div>
"""

JS = r"""
  // ---------- r141: adhan screen ----------
  var asBox = null, asBy = "", asTicks = null, asBg = -1, asTapT = 0;
  var AS_BGS = ["adhan/bg1.jpg", "adhan/bg2.jpg", "adhan/bg3.jpg", "adhan/bg4.jpg"];
  function asNode(id) { return document.getElementById(id); }
  function asText(n) { return (typeof arNum === "function") ? arNum(n) : String(n); }
  function asNextPaint() {
    try {
      var box = asNode("asNext"); if (!box) return;
      var nn = asNode("nextName"), nt = asNode("nextTime"), nl = asNode("nextLeft");
      box.innerHTML = "";
      var s1 = document.createElement("span"); s1.textContent = "الصلاة الجاية: ";
      var s2 = document.createElement("b"); s2.textContent = ((nn ? nn.textContent : "") + " " + (nt ? nt.textContent : "")).trim();
      var s3 = document.createElement("span"); s3.textContent = (nl && nl.textContent) ? (" · " + nl.textContent) : "";
      box.appendChild(s1); box.appendChild(s2); box.appendChild(s3);
    } catch (e) {}
  }
  function adhanScreenShow(name, ms, by) {
    try {
      if (!asBox) asBox = asNode("adhanScreen");
      if (!asBox) return;
      asBy = by || asBy || "app";
      asBg = (asBg + 1) % AS_BGS.length;
      var ph = asNode("asPhoto");
      if (ph) ph.style.backgroundImage = "url('" + AS_BGS[asBg] + "')";
      var nmEl = asNode("asName"); if (nmEl) nmEl.textContent = name || "الأذان";
      var tmEl = asNode("asTime");
      if (tmEl) tmEl.textContent = ms ? fmtHM(new Date(ms)) : "";
      asNextPaint();
      asBox.removeAttribute("hidden");
      document.body.classList.add("as-on");
      if (asTicks) clearInterval(asTicks);
      asTicks = setInterval(asNextPaint, 1000);
    } catch (e) {}
  }
  function adhanScreenHide() {
    try {
      if (!asBox) asBox = asNode("adhanScreen");
      if (asBox) asBox.setAttribute("hidden", "");
      document.body.classList.remove("as-on");
    } catch (e) {}
    if (asTicks) { clearInterval(asTicks); asTicks = null; }
    asBy = "";
  }
  function adhanScreenStop() {
    var ANs = anPlugin();
    if (ANs && ANs.stop) { try { ANs.stop().catch(function () {}); } catch (e) {} }
    try { if (adhanAudio) { adhanAudio.pause(); adhanAudio.currentTime = 0; } } catch (e) {}
    adhanScreenHide();
  }
  // the phone tells us whether an adhan (or its dua) is really playing: the screen follows that, not the tap
  function adhanScreenSync() {
    var ANp = anPlugin();
    if (!ANp || !ANp.adhanScreenState) return;
    try {
      ANp.adhanScreenState().then(function (r) {
        var shown = !!(asBox && !asBox.hasAttribute("hidden"));
        if (r && r.playing) { if (!shown) adhanScreenShow(r.name || "الأذان", r.at || 0, "native"); }
        else if (shown && asBy === "native") { adhanScreenHide(); }
      }).catch(function () {});
    } catch (e) {}
  }
  try { window.adhanScreenShow = adhanScreenShow; window.adhanScreenHide = adhanScreenHide; window.adhanScreenStop = adhanScreenStop; } catch (e) {}
  (function () {
    var box = asNode("adhanScreen");
    if (!box) return;
    var bMin = asNode("asMin"), bClose = asNode("asClose");
    if (bMin) bMin.addEventListener("click", function (e) { e.stopPropagation(); adhanScreenHide(); });
    if (bClose) bClose.addEventListener("click", function (e) { e.stopPropagation(); adhanScreenStop(); });
    box.addEventListener("click", function () {
      var now = Date.now();
      if (asTapT && now - asTapT < 450) { asTapT = 0; adhanScreenStop(); return; }
      asTapT = now;
    });
    document.addEventListener("visibilitychange", function () { if (!document.hidden) adhanScreenSync(); });
    setTimeout(adhanScreenSync, 2500);
    setInterval(adhanScreenSync, 15000);
  })();
"""

def main(path):
    s = open(path, encoding="utf-8").read()
    assert "r141: adhan screen" not in s, "r141 adhan already applied"
    assert s.count("</head>") == 1, "expected exactly one </head>"
    assert s.count("</body>") == 1, "expected exactly one </body>"
    anchor_fn = ('  function anPlugin() {\n'
                 '    return (window.Capacitor && window.Capacitor.Plugins && window.Capacitor.Plugins.AdhanNotifier) || null;\n'
                 '  }\n')
    assert s.count(anchor_fn) == 1, "anPlugin anchor not found"
    play_line = ('          try { adhanAudio.currentTime = 0; var ap = adhanAudio.play(); if (ap && ap.catch) ap.catch(function () {}); } catch (e) {}\n')
    assert s.count(play_line) == 1, "the in-page adhan trigger was not found"

    s = s.replace("</head>", "<style>" + CSS + "</style>\n</head>", 1)
    s = s.replace("</body>", MARKUP + "</body>", 1)
    s = s.replace(anchor_fn, anchor_fn + JS, 1)
    s = s.replace(play_line, play_line + '          adhanScreenShow(p.k, p.t, "app");\n', 1)
    open(path, "w", encoding="utf-8").write(s)
    print("r141 adhan: screen markup, styles and behaviour added")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "index.html")
