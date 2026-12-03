#!/usr/bin/env python3
# r141 (native): the adhan screen on the lock screen (best effort full-screen intent), the dua after
# the adhan played by the same service (audio only, the Sha'rawi recording), a session flag the page
# can read, and the stale "adhan is playing" notification cleared after the process was killed.
import sys

def edit(path, pairs):
    s = open(path, encoding="utf-8").read()
    for old, new in pairs:
        assert s.count(old) == 1, (path, old[:70], s.count(old))
        s = s.replace(old, new)
    open(path, "w", encoding="utf-8").write(s)

def main():
    A = "native/AdhanService.java"
    P = "native/AdhanNotifierPlugin.java"

    edit(A, [
        # 1. session state: one adhan (plus its dua) is one session the page can ask about
        ("    private int adhanNotifId = 0;\n",
         "    private int adhanNotifId = 0;\n"
         "    private int curKind = 0;\n"
         "    private boolean duaPlayed = false;\n"
         "    private static boolean sessionOn = false;\n"
         "    private static int sessionIdxField = -1;\n"
         "    private static long sessionAtField = 0;\n"
         "    public static boolean isSessionOn() { return sessionOn; }\n"
         "    public static int sessionIdxNum() { return sessionIdxField; }\n"
         "    public static long sessionAtMs() { return sessionAtField; }\n"),

        # 2. the ticker also sweeps a notification left behind by a killed process
        ("        public void run() {\n            refresh();",
         "        public void run() {\n            clearStaleAdhanNotification();\n            refresh();"),

        # 3. clear on every start too
        ("    public int onStartCommand(Intent intent, int flags, int startId) {\n",
         "    public int onStartCommand(Intent intent, int flags, int startId) {\n        clearStaleAdhanNotification();\n"),

        # 4. a real adhan opens a session
        ("        int i = Math.max(0, Math.min(4, idx));\n        String name = NAMES[i];\n        // adhan takes over",
         "        int i = Math.max(0, Math.min(4, idx));\n        String name = NAMES[i];\n"
         "        sessionOn = true;\n        sessionIdxField = i;\n        sessionAtField = System.currentTimeMillis();\n        duaPlayed = false;\n"
         "        // adhan takes over"),

        # 5. remember which kind of clip is playing
        ("    private void startClip(File file, int rawRes, int kind) {\n        stopPlayback();",
         "    private void startClip(File file, int rawRes, int kind) {\n        stopPlayback();\n        curKind = kind;"),

        # 6. when the adhan ends, the dua follows from the same service (audio only)
        ("    private void finishClip() {\n        boolean wasAdhan = adhanPlaying;\n        stopPlayback();\n",
         "    private void finishClip() {\n        boolean wasAdhan = adhanPlaying;\n        int kind = curKind;\n"
         "        if (wasAdhan && kind == 1 && !duaPlayed\n"
         "                && getSharedPreferences(\"adhan\", MODE_PRIVATE).getBoolean(\"duaOn\", true)) {\n"
         "            int duaRes = getResources().getIdentifier(\"dua_sharawi\", \"raw\", getPackageName());\n"
         "            if (duaRes != 0) {\n"
         "                duaPlayed = true;\n"
         "                adhanPlaying = false;\n"
         "                startClip(null, duaRes, 3);\n"
         "                if (player != null) postAdhanNotification(sessionIdxField, NAMES[Math.max(0, Math.min(4, sessionIdxField))], true, \"الدعاء بعد الأذان\");\n"
         "                return;\n"
         "            }\n"
         "        }\n"
         "        sessionOn = false;\n        stopPlayback();\n"),

        # 7. the notification: full-screen intent (the adhan screen on the lock screen) and a stored id
        ("    private void postAdhanNotification(int idx, String name, boolean withStop) {\n",
         "    private void postAdhanNotification(int idx, String name, boolean withStop) {\n"
         "        postAdhanNotification(idx, name, withStop, \"الأذان شغّال\");\n    }\n\n"
         "    private void postAdhanNotification(int idx, String name, boolean withStop, String sub) {\n"),
        ("            rv.setTextViewText(R.id.pa_sub, \"الأذان شغّال\");",
         "            rv.setTextViewText(R.id.pa_sub, sub);"),
        ("            if (withStop && watchOn) nb.addAction(new NotificationCompat.Action(0, \"إيقاف\", PendingIntent.getService(this, 4502, new Intent(this, AdhanService.class).setAction(ACTION_STOP_PLAYBACK), fl)));\n            PendingIntent open = openAppIntent();\n            if (open != null) nb.setContentIntent(open);\n",
         "            if (withStop && watchOn) nb.addAction(new NotificationCompat.Action(0, \"إيقاف\", PendingIntent.getService(this, 4502, new Intent(this, AdhanService.class).setAction(ACTION_STOP_PLAYBACK), fl)));\n            PendingIntent open = openAppIntent();\n            if (open != null) nb.setContentIntent(open);\n"
         "            if (open != null) nb.setFullScreenIntent(open, true); // r141: the adhan screen on the lock screen (best effort)\n"),
        ("            nm.notify(adhanNotifId, nb.build());\n        } catch (Exception e) { }\n    }",
         "            nm.notify(adhanNotifId, nb.build());\n"
         "        } catch (Exception e) { }\n    }\n\n"
         "    /** r141: an \"adhan is playing\" notification left behind by a killed process is cancelled here. */\n"
         "    private void clearStaleAdhanNotification() {\n"
         "        try {\n"
         "            SharedPreferences sp = getSharedPreferences(\"adhan\", MODE_PRIVATE);\n"
         "            int id = sp.getInt(\"adhanNotifId\", 0);\n"
         "            if (id != 0 && !sessionOn) {\n"
         "                NotificationManager nm = (NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);\n"
         "                if (nm != null) nm.cancel(id);\n"
         "                sp.edit().remove(\"adhanNotifId\").apply();\n"
         "            }\n"
         "        } catch (Exception e) { }\n    }"),

        # 9. the user's stop ends the session
        ("        } else if (ACTION_STOP_PLAYBACK.equals(action)) {\n            stopPlayback();",
         "        } else if (ACTION_STOP_PLAYBACK.equals(action)) {\n            sessionOn = false;\n            stopPlayback();"),

        # 10. and so does the service going away
        ("        handler.removeCallbacks(ticker);\n        stopPlayback();\n        super.onDestroy();",
         "        handler.removeCallbacks(ticker);\n        sessionOn = false;\n        stopPlayback();\n        super.onDestroy();"),
    ])

    edit(P, [
        ("    // ---------- Adhkar / qiyam / Fajr alarm: scheduled and played natively ----------",
         "    /** r141: what the adhan screen needs to know about the running adhan. */\n"
         "    @PluginMethod\n"
         "    public void adhanScreenState(PluginCall call) {\n"
         "        com.getcapacitor.JSObject o = new com.getcapacitor.JSObject();\n"
         "        int idx = AdhanService.sessionIdxNum();\n"
         "        String nm = \"\";\n"
         "        if (idx >= 0 && idx < 5) {\n"
         "            String[] names = { \"الفجر\", \"الظهر\", \"العصر\", \"المغرب\", \"العشاء\" };\n"
         "            nm = names[idx];\n"
         "        }\n"
         "        o.put(\"playing\", AdhanService.isSessionOn());\n"
         "        o.put(\"idx\", idx);\n"
         "        o.put(\"name\", nm);\n"
         "        o.put(\"at\", AdhanService.sessionAtMs());\n"
         "        call.resolve(o);\n"
         "    }\n\n"
         "    // ---------- Adhkar / qiyam / Fajr alarm: scheduled and played natively ----------"),
    ])
    print("r141 native: adhan session, dua chain, full-screen intent, stale notification clear")

if __name__ == "__main__":
    main()
