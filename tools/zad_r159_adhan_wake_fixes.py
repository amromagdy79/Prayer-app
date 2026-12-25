#!/usr/bin/env python3
"""r159: the adhan screen and the Fajr questions stop fighting, and closing an adhan keeps the screen you were on.

1. Closing the adhan screen (its X, or back) no longer sends the app back to the home screen.
2. The questions always win the screen: an adhan screen that is up is put away when the questions open, and a new
   adhan cannot open on top of them.
3. Back closes the adhan screen even while the questions are open (it used to be dead).
4. A stale Fajr notification tapped after the alarm was answered does nothing.
"""
p = "index.html"
s = open(p, encoding="utf-8").read()
n = 0


def rep(old, new, why):
    global s, n
    assert s.count(old) == 1, "r159: %s -> found %d" % (why, s.count(old))
    s = s.replace(old, new)
    n += 1


# 1) the app's own back handler must not change the screen when the adhan screen is closing
rep('  window.addEventListener("popstate", function (e) {\n'
    '    var wake = document.getElementById("wakeModal");',
    '  window.addEventListener("popstate", function (e) {\n'
    '    /* r159: closing the adhan screen must never change the screen he was on */\n'
    '    if (window.__asPopping) { window.__asPopping = 0; return; }\n'
    '    var asOpen = document.getElementById("adhanScreen");\n'
    '    if (asOpen && !asOpen.hidden) return;   // the adhan screen\'s own listener closes it\n'
    '    var wake = document.getElementById("wakeModal");',
    "popstate guard")

# 2) back closes the adhan screen first, even while the questions are open
rep('    var wk = $("wakeModal");\n'
    '    if (wk && !wk.hidden) return;\n'
    '    var asx = $("adhanScreen"); if (asx && !asx.hidden) { adhanScreenHide(); return; } // r154: back closes the adhan screen\n',
    '    var asx = $("adhanScreen"); if (asx && !asx.hidden) { adhanScreenHide(); return; } // r159: the adhan screen closes first, even over the questions\n'
    '    var wk = $("wakeModal");\n'
    '    if (wk && !wk.hidden) return;\n',
    "back order")

# 3) the questions always win: an adhan screen that is up is put away when they open
rep('  function wakeOpen() {\n'
    '    wakeAsk();\n'
    '    document.getElementById("wakeErr").textContent = "";\n'
    '    document.getElementById("wakeModal").hidden = false;\n',
    '  function wakeOpen() {\n'
    '    wakeAsk();\n'
    '    document.getElementById("wakeErr").textContent = "";\n'
    '    // r159: the questions own the screen; an adhan screen that is up steps aside (its sound keeps playing)\n'
    '    try { var asW = document.getElementById("adhanScreen"); if (asW && !asW.hidden && window.adhanScreenHide) window.adhanScreenHide(); } catch (e) {}\n'
    '    document.getElementById("wakeModal").hidden = false;\n',
    "wakeOpen hides adhan")

# 4) nothing can open the adhan screen on top of the questions
rep('      if (!asBox) return;\n'
    '      asBindControls(); // r154: the first open always finds working close buttons\n',
    '      if (!asBox) return;\n'
    '      var wmAs = document.getElementById("wakeModal");\n'
    '      if (wmAs && !wmAs.hidden) return; // r159: the questions are open, they keep the screen\n'
    '      asBindControls(); // r154: the first open always finds working close buttons\n',
    "show guard")

# 5) a stale notification tapped after answering does nothing
rep('      var modal = document.getElementById("wakeModal");\n'
    '      if (!modal || !state.wakeOn) return;\n'
    '      if (modal.hidden) { wakePreview = false; wakeOpen(); }',
    '      var modal = document.getElementById("wakeModal");\n'
    '      if (!modal || !state.wakeOn) return;\n'
    '      if (state.wakeDoneDay === cairoDayKey(new Date())) return; // r159: answered today, an old notification does nothing\n'
    '      if (modal.hidden) { wakePreview = false; wakeOpen(); }',
    "stale notification")

# 6) the history step the adhan screen pushed is marked, so the app's handler knows to stay put
rep('    if (asPushed && !fromPop) { asPushed = false; try { history.back(); } catch (e) {} } else { asPushed = false; }',
    '    if (asPushed && !fromPop) { asPushed = false; window.__asPopping = 1; try { history.back(); } catch (e) { window.__asPopping = 0; } } else { asPushed = false; }',
    "pop flag")

open(p, "w", encoding="utf-8").write(s)
print("r159: adhan/questions fixes (%d edits)" % n)
