#!/usr/bin/env python3
"""r154: the adhan screen can always be closed, and the poll stops bringing it back."""
p = "index.html"
s = open(p, encoding="utf-8").read()
n = 0

def rep(old, new, why):
    global s, n
    assert s.count(old) == 1, "r154: %s -> found %d" % (why, s.count(old))
    s = s.replace(old, new)
    n += 1

rep('var asBox = null, asBy = "", asTicks = null, asBg = -1, asTapT = 0;',
    'var asBox = null, asBy = "", asTicks = null, asBg = -1, asTapT = 0;\n'
    '  var asCurAt = 0, asDismissAt = 0, asPushed = false; // r154',
    "state")

rep('  function adhanScreenShow(name, ms, by) {\n'
    '    try {\n'
    '      if (!asBox) asBox = asNode("adhanScreen");\n'
    '      if (!asBox) return;\n'
    '      asBy = by || asBy || "app";',
    '  function adhanScreenShow(name, ms, by, force) {\n'
    '    try {\n'
    '      if (!asBox) asBox = asNode("adhanScreen");\n'
    '      if (!asBox) return;\n'
    '      var at = ms || 0;\n'
    '      if (force) asDismissAt = 0;\n'
    '      else if (at && asDismissAt && Math.abs(at - asDismissAt) < 120000) return; // r154: he closed this one\n'
    '      asCurAt = at;\n'
    '      asBy = by || asBy || "app";',
    "show latch")

rep('      asBox.removeAttribute("hidden");\n'
    '      document.body.classList.add("as-on");',
    '      asBox.removeAttribute("hidden");\n'
    '      document.body.classList.add("as-on");\n'
    '      asPushState(); // r154: so the back button closes the screen instead of the app',
    "push state")

rep('  function adhanScreenHide() {\n'
    '    try {\n'
    '      if (!asBox) asBox = asNode("adhanScreen");\n'
    '      if (asBox) asBox.setAttribute("hidden", "");\n'
    '      document.body.classList.remove("as-on");\n'
    '    } catch (e) {}\n'
    '    if (asTicks) { clearInterval(asTicks); asTicks = null; }\n'
    '    asBy = "";\n'
    '  }',
    '  function adhanScreenHide(fromPop) {\n'
    '    try {\n'
    '      if (!asBox) asBox = asNode("adhanScreen");\n'
    '      if (asBox) asBox.setAttribute("hidden", "");\n'
    '      document.body.classList.remove("as-on");\n'
    '    } catch (e) {}\n'
    '    if (asTicks) { clearInterval(asTicks); asTicks = null; }\n'
    '    if (asCurAt) asDismissAt = asCurAt; // r154: the 15s poll must not bring this adhan back\n'
    '    asBy = "";\n'
    '    if (asPushed && !fromPop) { asPushed = false; try { history.back(); } catch (e) {} } else { asPushed = false; }\n'
    '  }',
    "hide latch")

rep('        adhanScreenShow(r.slice(6) || "الأذان", Date.now(), "native");',
    '        adhanScreenShow(r.slice(6) || "الأذان", Date.now(), "native", true); // r154: a tap means open it again',
    "route force")

rep('  try { window.adhanScreenShow = adhanScreenShow; window.adhanScreenHide = adhanScreenHide; window.adhanScreenStop = adhanScreenStop; } catch (e) {}',
    '  function asPushState() { if (asPushed) return; try { history.pushState({ adhanScreen: 1 }, ""); asPushed = true; } catch (e) {} }\n'
    '  try { window.adhanScreenShow = adhanScreenShow; window.adhanScreenHide = adhanScreenHide; window.adhanScreenStop = adhanScreenStop; } catch (e) {}\n'
    '  /* r154: back and swipe-back leave the adhan screen; everywhere else back keeps its normal behaviour */\n'
    '  try {\n'
    '    window.addEventListener("popstate", function () {\n'
    '      if (asBox && !asBox.hasAttribute("hidden")) adhanScreenHide(true);\n'
    '    });\n'
    '  } catch (e) {}',
    "back handling")

# the app already has one native back listener (window.__handleBack). A second listener would fire as well
# and could walk the user out of the app, so the adhan screen is handled inside that one instead.
rep('    var wk = $("wakeModal");\n'
    '    if (wk && !wk.hidden) return;\n',
    '    var wk = $("wakeModal");\n'
    '    if (wk && !wk.hidden) return;\n'
    '    var asx = $("adhanScreen"); if (asx && !asx.hidden) { adhanScreenHide(); return; } // r154: back closes the adhan screen\n',
    "native back hook")

# the real trap: this binding block runs before the #adhanScreen markup is parsed (it sits ~200KB later
# in the file), so box was null, it returned early, and the −/✕/double-tap listeners were never attached.
rep('  (function () {\n'
    '    var box = asNode("adhanScreen");\n'
    '    if (!box) return;\n'
    '    var bMin = asNode("asMin"), bClose = asNode("asClose");',
    '  var asBound = false, asSyncT = null;\n'
    '  function asBindControls() { // r154: bind once the markup exists, not before\n'
    '    if (asBound) return true;\n'
    '    var box = asNode("adhanScreen");\n'
    '    if (!box) return false;\n'
    '    asBound = true;\n'
    '    var bMin = asNode("asMin"), bClose = asNode("asClose");',
    "bind late")

rep('    document.addEventListener("visibilitychange", function () { if (!document.hidden) adhanScreenSync(); });\n'
    '    setTimeout(adhanScreenSync, 2500);\n'
    '    setInterval(adhanScreenSync, 15000);\n'
    '  })();',
    '    document.addEventListener("visibilitychange", function () { if (!document.hidden) adhanScreenSync(); });\n'
    '    if (!asSyncT) { setTimeout(adhanScreenSync, 2500); asSyncT = setInterval(adhanScreenSync, 15000); }\n'
    '    return true;\n'
    '  }\n'
    '  if (!asBindControls()) {\n'
    '    document.addEventListener("DOMContentLoaded", asBindControls);\n'
    '    setTimeout(asBindControls, 300);\n'
    '  }',
    "bind late tail")

rep('      if (!asBox) return;\n'
    '      var at = ms || 0;',
    '      if (!asBox) return;\n'
    '      asBindControls(); // r154: the first open always finds working close buttons\n'
    '      var at = ms || 0;',
    "bind on show")

open(p, "w", encoding="utf-8").write(s)
print("r154: %d edits applied" % n)
