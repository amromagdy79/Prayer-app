#!/usr/bin/env python3
"""r158: the Fajr alarm opens the questions screen, not the adhan screen.

r152 pointed the Fajr reminder at the adhan screen, which then covered the questions that were
already open underneath. The reminder now carries its own route ("wake"), the page opens the
questions for it, and the adhan screen stays exactly as it is for a real adhan and for the
persistent notification.
"""
n = 0


def rep(path, old, new, why):
    global n
    s = open(path, encoding="utf-8").read()
    assert s.count(old) == 1, "r158: %s -> found %d" % (why, s.count(old))
    open(path, "w", encoding="utf-8").write(s.replace(old, new))
    n += 1


# 1) native: the Fajr reminder's own route, after r152 put the adhan route there
rep("native/ReminderService.java",
    '                scr.putExtra("zadRoute", "adhan:\\u0627\\u0644\\u0641\\u062c\\u0631");',
    '                scr.putExtra("zadRoute", "wake"); // r158: the alarm opens the questions, not the adhan screen',
    "wake route")

# 2) page: "wake" opens the questions; the adhan branch is untouched
rep("index.html",
    '      } else if (r.indexOf("adhan:") === 0) {\n'
    '        // r149: a real adhan opened the app through the full-screen notification\n'
    '        adhanScreenShow(r.slice(6) || "الأذان", Date.now(), "native", true); // r154: a tap means open it again\n'
    '      }',
    '      } else if (r === "wake") {\n'
    '        // r158: the Fajr alarm opens the questions themselves, never the adhan screen\n'
    '        zadWakeOpen();\n'
    '      } else if (r.indexOf("adhan:") === 0) {\n'
    '        // r149: a real adhan opened the app through the full-screen notification\n'
    '        adhanScreenShow(r.slice(6) || "الأذان", Date.now(), "native", true); // r154: a tap means open it again\n'
    '      }',
    "route branch")

# 3) the questions opener, right after checkWake
rep("index.html",
    '  var wakeOnEl = document.getElementById("wakeOn");\n'
    '  var wakeTimeEl = document.getElementById("wakeTime");',
    '  // r158: the alarm notification lands straight on the questions\n'
    '  function zadWakeOpen() {\n'
    '    try {\n'
    '      var modal = document.getElementById("wakeModal");\n'
    '      if (!modal || !state.wakeOn) return;\n'
    '      if (modal.hidden) { wakePreview = false; wakeOpen(); }\n'
    '    } catch (e) {}\n'
    '  }\n'
    '  window.zadWakeOpen = zadWakeOpen;\n'
    '  var wakeOnEl = document.getElementById("wakeOn");\n'
    '  var wakeTimeEl = document.getElementById("wakeTime");',
    "wake opener")

print("r158: the Fajr alarm opens the questions (%d edits)" % n)
