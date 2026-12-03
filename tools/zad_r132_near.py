#!/usr/bin/env python3
"""r132: second pre-adhan alert "اقتربت صلاة X" 15 minutes before the adhan (own toggle, own alarm, own voice clips near_<prayer>.mp3),
shared "works on silent" option, notification stays after the clip, one-time prompt in Settings. Both alerts stay OFF by default.
Runs after r131."""
def edit(path, pairs):
    s = open(path, encoding="utf8").read()
    for old, new in pairs:
        if s.count(old) == 1:
            s = s.replace(old, new)
        else:
            print("native patch: anchor already applied in", path)
    open(path, "w", encoding="utf8", newline="").write(s)

# ---------------- native: service ----------------
JAVA_NEW = r'''
    // ---------- "اقتربت صلاة X": 15 minutes before the adhan (independent of the 1/2/5 minute announcement) ----------
    static long[] nextNear(SharedPreferences sp, long after) {
        if (!sp.getBoolean("nearOn", false)) return null;
        if (!hasPrayerConfig(sp)) return null;
        double lat, lon, asrK;
        try {
            lat = Double.parseDouble(sp.getString("lat", ""));
            lon = Double.parseDouble(sp.getString("lon", ""));
            asrK = Double.parseDouble(sp.getString("asr", "1"));
        } catch (NumberFormatException e) {
            return null;
        }
        int[] adj = adjOf(sp);
        String per = sp.getString("per", "11111");
        long today = cairoDayStartUTC(after);
        long best = Long.MAX_VALUE;
        int bi = -1;
        for (int d = -1; d <= 2; d++) {
            long[] t = prayerTimes(today + d * 86400000L, lat, lon, asrK, adj);
            for (int i = 0; i < 5; i++) {
                if (per.length() > i && per.charAt(i) == '0') continue;
                long at = t[i] - 15 * 60000L;
                if (at > after && at < best) { best = at; bi = i; }
            }
        }
        return bi < 0 ? null : new long[] { bi, best };
    }

    /** Sets (or cancels) the single pending "اقتربت" alarm. Called from scheduleNextPreAnn so every existing re-arm path covers it. */
    public static void scheduleNextNear(Context ctx, long after) {
        SharedPreferences sp = ctx.getSharedPreferences("adhan", Context.MODE_PRIVATE);
        AlarmManager am = (AlarmManager) ctx.getSystemService(Context.ALARM_SERVICE);
        if (am == null) return;
        int fl = PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 23 ? PendingIntent.FLAG_IMMUTABLE : 0);
        long[] nx = nextNear(sp, after);
        Intent in = new Intent(ctx, AdhanReceiver.class);
        in.putExtra("near", true);
        if (nx != null) {
            in.putExtra("at", nx[1]);
            in.putExtra("idx", (int) nx[0]);
        }
        PendingIntent pi = PendingIntent.getBroadcast(ctx, NEAR_REQ, in, fl);
        if (nx == null) {
            am.cancel(pi);
            return;
        }
        try {
            if (Build.VERSION.SDK_INT >= 31 && !am.canScheduleExactAlarms()) {
                am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, nx[1], pi);
            } else if (Build.VERSION.SDK_INT >= 23) {
                am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, nx[1], pi);
            } else {
                am.setExact(AlarmManager.RTC_WAKEUP, nx[1], pi);
            }
        } catch (Exception e) { }
    }

    /** True when the phone is on silent/vibrate and the user did not ask for the alerts to ring anyway. */
    private boolean alertMuted(SharedPreferences sp) {
        try {
            if (audio == null) return false;
            return audio.getRingerMode() != AudioManager.RINGER_MODE_NORMAL && !sp.getBoolean("nearSilent", false);
        } catch (Exception e) { return false; }
    }

    private void playNear(int idx) {
        SharedPreferences sp = getSharedPreferences("adhan", MODE_PRIVATE);
        if (!sp.getBoolean("nearOn", false)) return;
        int i = Math.max(0, Math.min(4, idx));
        int res = getResources().getIdentifier("near_" + PRAYER_KEYS[i], "raw", getPackageName());
        if (res != 0 && !alertMuted(sp)) startClip(null, res, 2);
        postInfoNotification(5100 + i, "اقتربت صلاة " + NAMES[i], "باقي ١٥ دقيقة على الأذان");
    }

    /** A normal notification that stays in the shade after the clip ends (swipe to dismiss, auto-removed after 20 minutes). */
    private void postInfoNotification(int id, String title, String text) {
        try {
            NotificationManager nm = (NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);
            if (nm == null) return;
            if (Build.VERSION.SDK_INT >= 26) {
                NotificationChannel c = new NotificationChannel("near_alert", "تنبيهات قبل الأذان", NotificationManager.IMPORTANCE_HIGH);
                c.setSound(null, null); // the voice clip is played by this service
                c.enableVibration(true);
                nm.createNotificationChannel(c);
            }
            NotificationCompat.Builder nb = new NotificationCompat.Builder(this, "near_alert")
                    .setSmallIcon(R.drawable.ic_stat_prayer)
                    .setContentTitle(title)
                    .setContentText(text)
                    .setAutoCancel(true)
                    .setTimeoutAfter(20 * 60000L)
                    .setCategory(NotificationCompat.CATEGORY_REMINDER)
                    .setPriority(NotificationCompat.PRIORITY_HIGH)
                    .setVisibility(NotificationCompat.VISIBILITY_PUBLIC);
            nb.setLocalOnly(!getSharedPreferences("adhan", MODE_PRIVATE).getBoolean("watchOn", true));
            PendingIntent open = openAppIntent();
            if (open != null) nb.setContentIntent(open);
            nm.notify(id, nb.build());
        } catch (Exception e) { }
    }

    /** Used only when the service cannot be started'''

edit("native/AdhanService.java", [
 ('    public static final String ACTION_ADHAN_PRE = "__PKG__.ADHAN_PRE";',
  '    public static final String ACTION_ADHAN_PRE = "__PKG__.ADHAN_PRE";\n    public static final String ACTION_ADHAN_NEAR = "__PKG__.ADHAN_NEAR";'),
 ('    private static final int PRE_REQ = 4404;', '    private static final int PRE_REQ = 4404;\n    private static final int NEAR_REQ = 4405;'),
 ('        } else if (ACTION_STOP_PLAYBACK.equals(action)) {',
  '''        } else if (ACTION_ADHAN_NEAR.equals(action)) {
            long nat = intent.getLongExtra("at", 0);
            int nidx = intent.getIntExtra("idx", 0);
            if (nat == 0 || System.currentTimeMillis() - nat < 10 * 60000L) playNear(nidx);
            scheduleNextNear(this, Math.max(nat, System.currentTimeMillis()));
            scheduleNextAdhan(this, System.currentTimeMillis());
            scheduleNextPreAnn(this, System.currentTimeMillis());
            scheduleNextSalawat(this);
            return START_STICKY;
        } else if (ACTION_STOP_PLAYBACK.equals(action)) {'''),
 ('    public static void scheduleNextPreAnn(Context ctx, long after) {\n',
  '    public static void scheduleNextPreAnn(Context ctx, long after) {\n        scheduleNextNear(ctx, after);\n'),
 ('        if (res == 0) return; // the clip is not in this build: stay silent instead of crashing\n        startClip(null, res, 2);\n        if (player != null) postAdhanNotification(i, NAMES[i], true);',
  '        if (res != 0 && !alertMuted(sp)) startClip(null, res, 2); // no clip in this build or phone on silent: notification only\n        postInfoNotification(5200 + i, "حان الآن وقت أذان " + NAMES[i], "الأذان بعد قليل");'),
 ('    /** Used only when the service cannot be started', JAVA_NEW),
])
edit("native/AdhanReceiver.java", [
 ('        i.setAction(pre ? AdhanService.ACTION_ADHAN_PRE : AdhanService.ACTION_ADHAN);',
  '        boolean near = intent.getBooleanExtra("near", false);\n        i.setAction(near ? AdhanService.ACTION_ADHAN_NEAR : (pre ? AdhanService.ACTION_ADHAN_PRE : AdhanService.ACTION_ADHAN));'),
 ('            if (!pre) AdhanService.postFallbackAdhan(', '            if (!pre && !near) AdhanService.postFallbackAdhan('),
])
edit("native/AdhanNotifierPlugin.java", [
 ('        int preAnnMin = call.getInt("preAnnMin", 2);',
  '        int preAnnMin = call.getInt("preAnnMin", 2);\n        boolean nearOn = Boolean.TRUE.equals(call.getBoolean("nearOn", false));\n        boolean nearSilent = Boolean.TRUE.equals(call.getBoolean("nearSilent", false));'),
 ('                .putBoolean("preAnnOn", preAnnOn)', '                .putBoolean("nearOn", nearOn).putBoolean("nearSilent", nearSilent)\n                .putBoolean("preAnnOn", preAnnOn)'),
])

# ---------------- web: settings + state ----------------
PROMPT_HTML = '''  <div id="alertPrompt" style="margin:12px 0;padding:12px 14px;border-radius:14px;border:1px solid var(--gold);background:rgba(200,160,60,.12)">
    <b>فعّل تنبيهات الصلاة</b>
    <p class="muted" style="margin:6px 0 10px">التنبيهات دي مقفولة لحد ما تشغّلها من «الأذان والصوت». ولو الموبايل بيقفل التطبيق: خلّي الإشعارات مسموحة، والبطارية للتطبيق «بدون قيود».</p>
    <button class="btn" id="alertPromptOk" type="button">تمام</button>
  </div>
  <nav class="sg-menu" id="sgMenu" aria-label="أقسام الإعدادات">'''
HTML_NEW = '''    <div class="row" style="margin-top:14px">
      <span class="lbl">تنبيه «اقتربت صلاة…» قبل الأذان بربع ساعة</span>
      <label class="switch"><input type="checkbox" id="nearOn" aria-label="تنبيه اقتربت الصلاة"><span></span></label>
    </div>
    <div class="row" style="margin-top:14px">
      <span class="lbl">يشتغل حتى لو الموبايل صامت</span>
      <label class="switch"><input type="checkbox" id="alertSilent" aria-label="التنبيهات تشتغل على الصامت"><span></span></label>
    </div>
    <div class="row" style="margin-top:14px">
      <span class="lbl">تنبيه «حان الآن وقت أذان…» قبل الأذان</span>'''
JS_NEW = '''    })(chips[i]);
    (function () {
      var n = document.getElementById("nearOn");
      if (n) { n.checked = !!state.nearOn; n.addEventListener("change", function () { state.nearOn = n.checked; save(); if (n.checked) askPerm(); }); }
      var sl = document.getElementById("alertSilent");
      if (sl) { sl.checked = !!state.alertSilent; sl.addEventListener("change", function () { state.alertSilent = sl.checked; save(); }); }
      var pr = document.getElementById("alertPrompt"), ok = document.getElementById("alertPromptOk");
      if (pr) { if (state.alertPromptSeen) pr.hidden = true; if (ok) ok.addEventListener("click", function () { state.alertPromptSeen = true; pr.hidden = true; save(); }); }
    })();'''
edit("index.html", [
 ('    <div class="row" style="margin-top:14px">\n      <span class="lbl">تنبيه «حان الآن وقت أذان…» قبل الأذان</span>', HTML_NEW),
 ('  <nav class="sg-menu" id="sgMenu" aria-label="أقسام الإعدادات">', PROMPT_HTML),
 ('    document.getElementById("sgMenu").hidden = !!g;', '    document.getElementById("sgMenu").hidden = !!g;\n    var apr = document.getElementById("alertPrompt"); if (apr) apr.hidden = !!g || !!state.alertPromptSeen;'),
 ('    })(chips[i]);', JS_NEW),
 ('preAnnOn: false, preAnnMin: 2,', 'preAnnOn: false, preAnnMin: 2, nearOn: false, alertSilent: false, alertPromptSeen: false,'),
 ('      if (s && [1, 2, 5, 10].indexOf(s.preAnnMin) >= 0) state.preAnnMin = s.preAnnMin;',
  '      if (s && [1, 2, 5, 10].indexOf(s.preAnnMin) >= 0) state.preAnnMin = s.preAnnMin;\n      if (s && typeof s.nearOn === "boolean") state.nearOn = s.nearOn;\n      if (s && typeof s.alertSilent === "boolean") state.alertSilent = s.alertSilent;\n      if (s && typeof s.alertPromptSeen === "boolean") state.alertPromptSeen = s.alertPromptSeen;'),
 ('preAnnOn: !!state.preAnnOn, preAnnMin: state.preAnnMin || 2,', 'preAnnOn: !!state.preAnnOn, preAnnMin: state.preAnnMin || 2, nearOn: !!state.nearOn, nearSilent: !!state.alertSilent,'),
 ('    if (state.preOn) {\n      todays.forEach', '    if (state.preOn && !state.nearOn) {\n      todays.forEach'),
 ('if (state.preOn && p.t - 15 * 60000 > now)', 'if (state.preOn && !state.nearOn && p.t - 15 * 60000 > now)'),
])
print("r132 near alert applied")
