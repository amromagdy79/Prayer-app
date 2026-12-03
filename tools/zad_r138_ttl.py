#!/usr/bin/env python3
# r138: auto-dismiss (TTL) for JS-scheduled reminders + 24h timeout on update ready/error notifications.
# Patches index.html (TTL table + arm call) and native/AdhanNotifierPlugin.java (janitor + update timeout).
import io, sys

def patch(path, pairs):
    s = io.open(path, encoding='utf-8').read()
    for old, new, n in pairs:
        c = s.count(old)
        if c == n:
            s = s.replace(old, new)
        else:
            print("native patch: anchor already applied in", path)
    io.open(path, 'w', encoding='utf-8').write(s)

TTL_FN = '''function remTtlMin(t) {
    if (!t) return 120;
    if (t.indexOf("بعد ربع ساعة") === 0 || t.indexOf("حان وقت صلاة") === 0) return 20;
    if (t === "افتح أذكار ما بعد الصلاة" || t === "صلاة الوتر" || t === "صلاة الضحى" || t === "دعاء" || t === "أَذْكَارِي") return 60;
    if (t === "ورد اليوم" || t === "استغفار قبل النوم" || t === "قبل النوم" || t === "تذكير بالصيام") return 180;
    if (t === "جمعة مباركة" || t === "سورة الكهف") return 360;
    return 120;
  }
  function buildNative() {'''

A1_OLD = '''    list.sort(function (a, b) { return a.at - b.at; });
    return list.slice(0, 300).map(function (n, i) {
      return { id: i + 1, title: n.title, body: n.body, channelId: n.ch, smallIcon: "ic_stat_prayer", iconColor: "#F6C945", largeIcon: "ic_launcher_bg_art", schedule: { at: new Date(n.at), allowWhileIdle: true } };
    });'''
A1_NEW = '''    list.sort(function (a, b) { return a.at - b.at; });
    var ttlItems = [];
    var mapped = list.slice(0, 300).map(function (n, i) {
      ttlItems.push({ id: i + 1, exp: n.at + remTtlMin(n.title) * 60000 });
      return { id: i + 1, title: n.title, body: n.body, channelId: n.ch, smallIcon: "ic_stat_prayer", iconColor: "#F6C945", largeIcon: "ic_launcher_bg_art", schedule: { at: new Date(n.at), allowWhileIdle: true } };
    });
    window.__remTtlItems = ttlItems;
    return mapped;'''

A2_OLD = '''      }).then(function () {
        // One-time cleanup: the old salawat notification channel is no longer used.'''
A2_NEW = '''      }).then(function () {
        try { var AN = anPlugin(); if (AN && AN.armReminderTtl && window.__remTtlItems) AN.armReminderTtl({ items: window.__remTtlItems }).catch(function () {}); } catch (e) {}
      }).then(function () {
        // One-time cleanup: the old salawat notification channel is no longer used.'''

JAVA_BLOCK = '''    // ---------- r138: auto-dismiss for JS-scheduled reminders ----------
    private static final String TTL_PREF = "reminder_ttl";
    private static final int TTL_REQ = 9091;

    @PluginMethod
    public void armReminderTtl(PluginCall call) {
        try {
            org.json.JSONArray arr = call.getArray("items");
            android.content.SharedPreferences sp = getContext().getSharedPreferences(TTL_PREF, Context.MODE_PRIVATE);
            org.json.JSONObject keep = new org.json.JSONObject();
            long now = System.currentTimeMillis();
            long next = Long.MAX_VALUE;
            if (arr != null) {
                for (int i = 0; i < arr.length(); i++) {
                    org.json.JSONObject o = arr.optJSONObject(i);
                    if (o == null) continue;
                    int id = o.optInt("id", -1);
                    long exp = o.optLong("exp", 0);
                    if (id <= 0 || exp <= 0) continue;
                    if (exp <= now) { ttlCancel(getContext(), id); continue; }
                    keep.put(String.valueOf(id), exp);
                    if (exp < next) next = exp;
                }
            }
            sp.edit().putString("m", keep.toString()).apply();
            ttlArm(getContext(), next);
            call.resolve();
        } catch (Throwable e) { call.reject("ttl failed: " + e.getMessage()); }
    }

    private static void ttlCancel(Context ctx, int id) {
        try {
            android.app.NotificationManager nm = (android.app.NotificationManager) ctx.getSystemService(Context.NOTIFICATION_SERVICE);
            if (nm != null) nm.cancel(id);
        } catch (Throwable ignore) { }
    }

    private static void ttlArm(Context ctx, long at) {
        try {
            android.app.AlarmManager am = (android.app.AlarmManager) ctx.getSystemService(Context.ALARM_SERVICE);
            if (am == null) return;
            android.content.Intent i = new android.content.Intent(ctx, ReminderTtlReceiver.class);
            android.app.PendingIntent pi = android.app.PendingIntent.getBroadcast(ctx, TTL_REQ, i, android.app.PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 23 ? android.app.PendingIntent.FLAG_IMMUTABLE : 0));
            if (at == Long.MAX_VALUE) { am.cancel(pi); return; }
            am.setAndAllowWhileIdle(android.app.AlarmManager.RTC_WAKEUP, at, pi);
        } catch (Throwable ignore) { }
    }

    /** Alarm entry: cancel every reminder whose TTL expired, then re-arm for the next one. */
    public static void runTtlJanitor(Context ctx) {
        try {
            android.content.SharedPreferences sp = ctx.getSharedPreferences(TTL_PREF, Context.MODE_PRIVATE);
            org.json.JSONObject m = new org.json.JSONObject(sp.getString("m", "{}"));
            long now = System.currentTimeMillis();
            long next = Long.MAX_VALUE;
            org.json.JSONObject keep = new org.json.JSONObject();
            java.util.Iterator<String> it = m.keys();
            while (it.hasNext()) {
                String k = it.next();
                long exp = m.optLong(k, 0);
                if (exp <= now) ttlCancel(ctx, Integer.parseInt(k));
                else { keep.put(k, exp); if (exp < next) next = exp; }
            }
            sp.edit().putString("m", keep.toString()).apply();
            ttlArm(ctx, next);
        } catch (Throwable ignore) { }
    }

    @Override
    protected void handleOnDestroy() {'''

J1_OLD = '    @Override\n    protected void handleOnDestroy() {'
J2_OLD = '.setOngoing(false).setAutoCancel(true)'
J2_NEW = '.setOngoing(false).setAutoCancel(true).setTimeoutAfter(24 * 3600000L)'

patch('index.html', [('function buildNative() {', TTL_FN, 1), (A1_OLD, A1_NEW, 1), (A2_OLD, A2_NEW, 1)])
patch('native/AdhanNotifierPlugin.java', [(J1_OLD, JAVA_BLOCK, 1), (J2_OLD, J2_NEW, 2)])
print('r138 reminder TTL installed')
