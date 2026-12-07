#!/usr/bin/env python3
"""r160: the adhan goes first and the alarm sound follows it, and the Fajr questions close at the Fajr adhan.

1. When the alarm fires while an adhan is playing, the adhan is heard first; the alarm sound starts when it ends.
   Native side (ReminderService) for the phone, page side for the in-app sound.
2. The questions no longer stay open for three hours: they close at the Fajr adhan time, with a floor of 15 minutes
   after the alarm and a ceiling of 90 minutes, so the alarm window and the adhan never meet.
"""
n = 0


def rep(path, old, new, why):
    global n
    s = open(path, encoding="utf-8").read()
    assert s.count(old) == 1, "r160: %s -> found %d" % (why, s.count(old))
    open(path, "w", encoding="utf-8").write(s.replace(old, new))
    n += 1


# ---------- 1. the questions close at the Fajr adhan ----------
rep("index.html",
    '  // Shows the wake screen from the alarm time until 3 hours later, until solved for the day\n'
    '  function checkWake(now) {',
    '  // r160: how long the questions stay open — until the Fajr adhan, never under 15 min, never over 90\n'
    '  function wakeWindowMin(now, w) {\n'
    '    var lim = 90;\n'
    '    try {\n'
    '      var c2 = currentCity();\n'
    '      var fajrT = 0;\n'
    '      prayerTimes(cairoDayStartUTC(now), c2.lat, c2.lon, state.asr).forEach(function (p) { if (p.i === "fajr") fajrT = p.t; });\n'
    '      if (fajrT) {\n'
    '        var f = new Intl.DateTimeFormat("en-GB", { hour: "2-digit", minute: "2-digit", hourCycle: "h23", timeZone: "Africa/Cairo" }).format(new Date(fajrT)).split(":");\n'
    '        var gap = (+f[0] * 60 + +f[1]) - (+w[0] * 60 + +w[1]);\n'
    '        if (gap > 0) lim = Math.min(90, gap);   // the alarm window ends where the adhan begins\n'
    '      }\n'
    '    } catch (e) {}\n'
    '    return Math.max(15, lim);\n'
    '  }\n'
    '  window.zadWakeWindowMin = wakeWindowMin; // same style as the other exposed hooks, so the rule can be checked\n'
    '  // Shows the wake screen from the alarm time until that window ends, until solved for the day\n'
    '  function checkWake(now) {',
    "wake window helper")

rep("index.html",
    '    if (diff >= 180) { if (!modal.hidden) wakeClose(); return; }',
    '    if (diff >= wakeWindowMin(now, w)) { if (!modal.hidden) wakeClose(); return; } // r160: closes at the Fajr adhan',
    "window applied")

# ---------- 2. the adhan is heard first, then the alarm sound (page side) ----------
rep("index.html",
    '  function wakeOpen() {\n'
    '    wakeAsk();\n'
    '    document.getElementById("wakeErr").textContent = "";\n'
    '    // r159: the questions own the screen; an adhan screen that is up steps aside (its sound keeps playing)\n'
    '    try { var asW = document.getElementById("adhanScreen"); if (asW && !asW.hidden && window.adhanScreenHide) window.adhanScreenHide(); } catch (e) {}\n'
    '    document.getElementById("wakeModal").hidden = false;\n'
    '    if (!wakeAudio) startWakeSound();\n'
    '  }',
    '  function wakeOpen() {\n'
    '    wakeAsk();\n'
    '    document.getElementById("wakeErr").textContent = "";\n'
    '    // r159: the questions own the screen; an adhan screen that is up steps aside (its sound keeps playing)\n'
    '    try { var asW = document.getElementById("adhanScreen"); if (asW && !asW.hidden && window.adhanScreenHide) window.adhanScreenHide(); } catch (e) {}\n'
    '    document.getElementById("wakeModal").hidden = false;\n'
    '    // r160: an adhan that is playing is heard first; the alarm sound starts when it ends\n'
    '    if (!wakeAudio) {\n'
    '      var ANa = anPlugin();\n'
    '      if (ANa && ANa.adhanScreenState) {\n'
    '        ANa.adhanScreenState().then(function (r) {\n'
    '          if (r && r.playing) wakeSoundAfterAdhan(); else startWakeSound();\n'
    '        }).catch(function () { startWakeSound(); });\n'
    '      } else { startWakeSound(); }\n'
    '    }\n'
    '  }\n'
    '  var wakeWaitT = null;\n'
    '  function wakeSoundAfterAdhan() { // r160: wait for the adhan to finish, then ring\n'
    '    var ANa = anPlugin();\n'
    '    if (!ANa || !ANa.adhanScreenState) { if (!wakeAudio) startWakeSound(); return; }\n'
    '    var tries = 0;\n'
    '    if (wakeWaitT) clearInterval(wakeWaitT);\n'
    '    wakeWaitT = setInterval(function () {\n'
    '      tries++;\n'
    '      ANa.adhanScreenState().then(function (r) {\n'
    '        if (!r || !r.playing || tries > 240) { clearInterval(wakeWaitT); wakeWaitT = null; if (!wakeAudio) startWakeSound(); }\n'
    '      }).catch(function () { clearInterval(wakeWaitT); wakeWaitT = null; if (!wakeAudio) startWakeSound(); });\n'
    '    }, 2500);\n'
    '  }',
    "page defers the alarm sound")

rep("index.html",
    '  function wakeClose() {\n'
    '    wakePreview = false; stopWakeSound();',
    '  function wakeClose() {\n'
    '    if (wakeWaitT) { clearInterval(wakeWaitT); wakeWaitT = null; } // r160: answered, nothing left to ring\n'
    '    wakePreview = false; stopWakeSound();',
    "page clears the wait")

# ---------- 3. same rule on the phone: the native alarm waits for the adhan ----------
rep("native/ReminderService.java",
    '        play(item.optString("k"), item.optString("snd", "amer"));',
    '        // r160: an adhan that is playing is heard first; the alarm sound starts when it ends\n'
    '        if ("wake".equals(item.optString("k")) && AdhanService.isSessionOn()) {\n'
    '            playWakeAfterAdhan(item.optString("snd", "amer"), 0);\n'
    '        } else {\n'
    '            play(item.optString("k"), item.optString("snd", "amer"));\n'
    '        }',
    "native defer")

rep("native/ReminderService.java",
    '    private void finishQuiet() {\n'
    '        stopPlayback();',
    '    private android.os.Handler defer = null;\n'
    '    /** r160: hold the alarm sound while an adhan is on, then ring (at most 10 minutes of waiting). */\n'
    '    private void playWakeAfterAdhan(final String snd, final int tries) {\n'
    '        if (defer == null) defer = new android.os.Handler(getMainLooper());\n'
    '        if (tries > 240) { play("wake", snd); return; }\n'
    '        defer.postDelayed(new Runnable() {\n'
    '            @Override public void run() {\n'
    '                if (AdhanService.isSessionOn()) playWakeAfterAdhan(snd, tries + 1);\n'
    '                else play("wake", snd);\n'
    '            }\n'
    '        }, 2500);\n'
    '    }\n'
    '    private void finishQuiet() {\n'
    '        stopPlayback();',
    "native helper")

rep("native/ReminderService.java",
    '        if (ACTION_STOP.equals(action)) {\n'
    '            stopPlayback();',
    '        if (ACTION_STOP.equals(action)) {\n'
    '            if (defer != null) defer.removeCallbacksAndMessages(null); // r160\n'
    '            stopPlayback();',
    "native stop clears the wait")

rep("native/ReminderService.java",
    '    public void onDestroy() {\n'
    '        stopPlayback();',
    '    public void onDestroy() {\n'
    '        if (defer != null) defer.removeCallbacksAndMessages(null); // r160: stopped or answered, nothing left to ring\n'
    '        stopPlayback();',
    "native destroy clears the wait")

print("r160: adhan first, questions close at the Fajr adhan (%d edits)" % n)
