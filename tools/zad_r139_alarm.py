#!/usr/bin/env python3
# r139: the Fajr alarm stops only when he answers the questions.
#   index.html:  1) the alarm stops on a correct answer, not from a notification button
#                2) the real alarm rings from the native service, so the page plays no second copy
#   ReminderService.java:
#                3) the wake notification has no stop button; its only action opens the questions
#                4) 30-minute safety cap: the sound stops and a reminder notification stays
# Run last, after r138, and before native/ReminderService.java is copied into the Android project.
import io, sys

P = sys.argv[1] if len(sys.argv) > 1 else "index.html"


def patch(path, pairs):
    s = io.open(path, encoding="utf-8").read()
    for old, new, n in pairs:
        c = s.count(old)
        assert c == n, (path, old[:70], c, n)
        s = s.replace(old, new)
    io.open(path, "w", encoding="utf-8", newline="").write(s)


# ---------------- index.html ----------------
# 1) a correct answer stops the native alarm right there
A1_OLD = '''    wakeFinal = true;
    stopWakeSound();
'''
A1_NEW = '''    wakeFinal = true;
    stopWakeSound();
    // r139: the alarm stops here and only here. The notification has no stop button any more.
    var ANwakeStop = anPlugin();
    if (ANwakeStop && ANwakeStop.stopReminder) { try { ANwakeStop.stopReminder().catch(function () {}); } catch (e) {} }
'''

# 2) a real alarm rings from the native service; the page keeps its own sound for the preview only
A2_OLD = '''    if (!wakeAudio) startWakeSound();
'''
A2_NEW = '''    if (wakePreview) startWakeSound(); // r139: a real alarm rings from the native service, so the page must not play a second copy
'''

patch(P, [(A1_OLD, A1_NEW, 1), (A2_OLD, A2_NEW, 1)])

# ---------------- native/ReminderService.java ----------------
J = []

J.append((
    "import android.os.Build;\nimport android.os.IBinder;\n",
    "import android.os.Build;\nimport android.os.Handler;\nimport android.os.IBinder;\nimport android.os.Looper;\n", 1))

J.append((
    "    private static final int NID_WAKE = 7301;\n",
    """    private static final int NID_WAKE = 7301;
    private static final int NID_WAKE_MISSED = 7302;
    /** How long the Fajr alarm may ring with no answer before it stops itself and leaves a reminder. */
    private static final long WAKE_CAP_MS = 30 * 60000L;
""", 1))

J.append((
    "    private MediaPlayer player;\n    private PowerManager.WakeLock wake;\n",
    """    private MediaPlayer player;
    private PowerManager.WakeLock wake;
    private final Handler capHandler = new Handler(Looper.getMainLooper());
    private Runnable capRun;
    /** true only for the real scheduled Fajr alarm, so the settings test can still be stopped. */
    private boolean hardWake;
""", 1))

J.append((
    '''        if (item == null) {
            stopSelf();
            return START_NOT_STICKY;
        }
        Notification n = build(item);''',
    '''        if (item == null) {
            stopSelf();
            return START_NOT_STICKY;
        }
        hardWake = idx >= 0 && "wake".equals(item.optString("k"));
        Notification n = build(item);''', 1))

J.append((
    '        play(item.optString("k"), item.optString("snd", "amer"));\n        if (idx >= 0) scheduleOne(this, idx);\n',
    '''        play(item.optString("k"), item.optString("snd", "amer"));
        if (hardWake) armWakeCap();
        if (idx >= 0) scheduleOne(this, idx);
''', 1))

J.append((
    '''        Intent stop = new Intent(this, ReminderService.class);
        stop.setAction(ACTION_STOP);
        b.addAction(0, "\u0625\u064a\u0642\u0627\u0641", PendingIntent.getService(this, 9, stop,
                PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 23 ? PendingIntent.FLAG_IMMUTABLE : 0)));
        return b.build();
''',
    '''        if (hardWake) {
            // The Fajr alarm must not be silenced from the notification: the only action opens the questions.
            Intent q = getPackageManager().getLaunchIntentForPackage(getPackageName());
            if (q != null) {
                q.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
                b.addAction(0, "\u062c\u0627\u0648\u0628 \u0639\u0644\u0649 \u0627\u0644\u0623\u0633\u0626\u0644\u0629", PendingIntent.getActivity(this, 4, q,
                        PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 23 ? PendingIntent.FLAG_IMMUTABLE : 0)));
            }
        } else {
            Intent stop = new Intent(this, ReminderService.class);
            stop.setAction(ACTION_STOP);
            b.addAction(0, "\u0625\u064a\u0642\u0627\u0641", PendingIntent.getService(this, 9, stop,
                    PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 23 ? PendingIntent.FLAG_IMMUTABLE : 0)));
        }
        return b.build();
''', 1))

J.append((
    "                wake.acquire(isWake ? 10 * 60000L : Math.max(60000L, mp.getDuration() + 15000L));\n",
    "                wake.acquire(isWake ? WAKE_CAP_MS + 60000L : Math.max(60000L, mp.getDuration() + 15000L));\n", 1))

J.append((
    """    private void stopPlayback() {
        if (player != null) {
""",
    """    /** Rings for 30 minutes with no answer, then stops and leaves a reminder instead of running the battery flat. */
    private void armWakeCap() {
        disarmWakeCap();
        capRun = new Runnable() {
            @Override
            public void run() {
                capRun = null;
                stopPlayback();
                stopForeground(true);
                try {
                    NotificationManager nm = (NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);
                    if (nm != null) {
                        NotificationCompat.Builder b = new NotificationCompat.Builder(ReminderService.this, CH_WAKE)
                                .setSmallIcon(R.drawable.ic_stat_prayer)
                                .setContentTitle("\u0644\u0633\u0647 \u0645\u0627 \u062c\u0627\u0648\u0628\u062a\u0634 \u0639\u0644\u0649 \u0623\u0633\u0626\u0644\u0629 \u0627\u0644\u0641\u062c\u0631")
                                .setContentText("\u0627\u0644\u0645\u0646\u0628\u0647 \u0648\u0642\u0641 \u0628\u0639\u062f \u0646\u0635 \u0633\u0627\u0639\u0629. \u0627\u0641\u062a\u062d \u0627\u0644\u062a\u0637\u0628\u064a\u0642 \u0648\u062c\u0627\u0648\u0628 \u0639\u0644\u0649 \u0627\u0644\u0623\u0633\u0626\u0644\u0629.")
                                .setPriority(NotificationCompat.PRIORITY_HIGH)
                                .setAutoCancel(true);
                        Intent open = getPackageManager().getLaunchIntentForPackage(getPackageName());
                        if (open != null) {
                            open.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
                            b.setContentIntent(PendingIntent.getActivity(ReminderService.this, 5, open,
                                    PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 23 ? PendingIntent.FLAG_IMMUTABLE : 0)));
                        }
                        nm.notify(NID_WAKE_MISSED, b.build());
                    }
                } catch (Exception e) {
                    // the reminder is a nicety; the alarm already stopped
                }
                stopSelf();
            }
        };
        capHandler.postDelayed(capRun, WAKE_CAP_MS);
    }

    private void disarmWakeCap() {
        if (capRun != null) {
            capHandler.removeCallbacks(capRun);
            capRun = null;
        }
    }

    private void stopPlayback() {
        disarmWakeCap();
        if (player != null) {
""", 1))

patch("native/ReminderService.java", J)
print("r139 alarm questions installed")
