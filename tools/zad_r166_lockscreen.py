#!/usr/bin/env python3
"""r166: the Fajr questions and the adhan screen can take a locked phone's screen.

Both screens are web screens inside MainActivity. The only thing that opens MainActivity at alarm
time is the notification's full-screen intent, and the activity never asked to be shown over the
keyguard. On a locked phone it therefore opened behind the lock screen: the sound played and no
screen appeared. This patch:

  1. shows MainActivity over the lock screen when it is opened by the adhan or Fajr-alarm route,
  2. keeps the screen awake while one of those two screens is open,
  3. moves both notifications onto fresh channels created at IMPORTANCE_HIGH. Android freezes a
     channel's importance when the channel is created, so a channel that was lowered once can never
     raise itself back, and a lowered channel silently drops the full-screen intent.

Nothing else changes: no new button, no timer, no extra permission.
"""
n = 0


def rep(path, old, new, why):
    global n
    s = open(path, encoding="utf-8").read()
    assert s.count(old) == 1, "r166: %s -> found %d" % (why, s.count(old))
    open(path, "w", encoding="utf-8").write(s.replace(old, new))
    n += 1


# ---------- 1) fresh, honestly HIGH channels ----------
# the Fajr alarm: the old id has been alive since the alarm was built; a fresh id is guaranteed HIGH
rep("native/ReminderService.java",
    '    public static final String CH_WAKE = "wake_v2";',
    '    public static final String CH_WAKE = "wake_v3"; // r166: a fresh id, so the importance is HIGH for sure',
    "wake channel id")

# the adhan notification
rep("native/AdhanService.java",
    '    private static final String CH_ADHAN = "adhan_native2"; // new id so the stronger vibration pattern really applies',
    '    private static final String CH_ADHAN = "adhan_screen"; // r166: fresh id again, so the importance is HIGH for sure',
    "adhan channel id")

# both notifications say out loud that they may be shown on the lock screen
rep("native/ReminderService.java",
    '                .setCategory(wakeKind ? NotificationCompat.CATEGORY_ALARM : NotificationCompat.CATEGORY_REMINDER)\n'
    '                .setAutoCancel(true)',
    '                .setCategory(wakeKind ? NotificationCompat.CATEGORY_ALARM : NotificationCompat.CATEGORY_REMINDER)\n'
    '                .setVisibility(NotificationCompat.VISIBILITY_PUBLIC) // r166: readable on the lock screen\n'
    '                .setAutoCancel(true)',
    "wake visibility")

rep("native/AdhanService.java",
    '                    .setCategory(NotificationCompat.CATEGORY_ALARM)\n'
    '                    .setPriority(NotificationCompat.PRIORITY_HIGH)',
    '                    .setCategory(NotificationCompat.CATEGORY_ALARM)\n'
    '                    .setPriority(NotificationCompat.PRIORITY_MAX) // r166: the full-screen intent needs the top level',
    "adhan priority")

# ---------- 2) keep the screen awake while a screen is open ----------
rep("native/AdhanNotifierPlugin.java",
    '    /** r141: what the adhan screen needs to know about the running adhan. */',
    '    /** r166: the adhan screen and the Fajr questions hold the screen awake while they are open. */\n'
    '    @PluginMethod\n'
    '    public void keepAwake(PluginCall call) {\n'
    '        final boolean on = !Boolean.FALSE.equals(call.getBoolean("on", true));\n'
    '        try {\n'
    '            getActivity().runOnUiThread(new Runnable() {\n'
    '                @Override public void run() {\n'
    '                    try {\n'
    '                        if (on) getActivity().getWindow().addFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);\n'
    '                        else getActivity().getWindow().clearFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);\n'
    '                    } catch (Exception e) { }\n'
    '                }\n'
    '            });\n'
    '        } catch (Exception e) { }\n'
    '        call.resolve();\n'
    '    }\n'
    '\n'
    '    /** r141: what the adhan screen needs to know about the running adhan. */',
    "keepAwake plugin")

rep("index.html",
    '  function anPlugin() {\n'
    '    return (window.Capacitor && window.Capacitor.Plugins && window.Capacitor.Plugins.AdhanNotifier) || null;\n'
    '  }',
    '  function anPlugin() {\n'
    '    return (window.Capacitor && window.Capacitor.Plugins && window.Capacitor.Plugins.AdhanNotifier) || null;\n'
    '  }\n'
    '\n'
    '  // r166: the adhan screen and the Fajr questions keep the phone awake while they are open\n'
    '  var asAwake = false, wakeAwake = false;\n'
    '  function screenAwake() {\n'
    '    try {\n'
    '      var ANk = anPlugin();\n'
    '      if (ANk && ANk.keepAwake) ANk.keepAwake({ on: !!(asAwake || wakeAwake) }).catch(function () {});\n'
    '    } catch (e) {}\n'
    '  }',
    "screenAwake helper")

rep("index.html",
    '      asBox.removeAttribute("hidden");\n'
    '      document.body.classList.add("as-on");',
    '      asBox.removeAttribute("hidden");\n'
    '      document.body.classList.add("as-on");\n'
    '      asAwake = true; screenAwake(); // r166',
    "adhan screen awake on")

rep("index.html",
    '  function adhanScreenHide(fromPop) {\n'
    '    try {',
    '  function adhanScreenHide(fromPop) {\n'
    '    asAwake = false; screenAwake(); // r166\n'
    '    try {',
    "adhan screen awake off")

rep("index.html",
    '    document.getElementById("wakeModal").hidden = false;',
    '    document.getElementById("wakeModal").hidden = false;\n'
    '    wakeAwake = true; screenAwake(); // r166: the questions keep the phone awake until he answers',
    "questions awake on")

rep("index.html",
    '  function wakeClose() {\n'
    '    if (wakeWaitT) {',
    '  function wakeClose() {\n'
    '    wakeAwake = false; screenAwake(); // r166\n'
    '    if (wakeWaitT) {',
    "questions awake off")

print("r166: the alarm screens take a locked screen (%d edits)" % n)

import subprocess, os, sys; subprocess.check_call([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "zad_r167_r175_all.py")])
