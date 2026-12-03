#!/usr/bin/env python3
"""r130: update shown as a small pill. Tap "تحديث": the pill goes away and the download runs with a progress
notification, then a "ready to install" notification (tap = system installer). If notifications are blocked the
r126 in-app banner (progress + install button) is used instead. Runs after zad_r126_update.py."""

def edit(path, pairs):
    s = open(path, encoding="utf8").read()
    for old, new in pairs:
        if s.count(old) == 1:
            s = s.replace(old, new)
        else:
            print("native patch: anchor already applied in", path)
    open(path, "w", encoding="utf8", newline="").write(s)

NOTIF = r'''
    // ---------- r130: update progress / ready notifications ----------
    private static final String UPD_CH = "zad_update";
    private static final int UPD_NID = 7301;
    private long updNotifAt = 0;
    private int updNotifPct = -1;

    private static String arDigits(String s) {
        StringBuilder b = new StringBuilder();
        for (char c : s.toCharArray()) b.append(c >= '0' && c <= '9' ? (char) ('\u0660' + (c - '0')) : c);
        return b.toString();
    }

    private androidx.core.app.NotificationCompat.Builder updBuilder() {
        Context ctx = getContext();
        if (Build.VERSION.SDK_INT >= 26) {
            android.app.NotificationManager nm = (android.app.NotificationManager) ctx.getSystemService(Context.NOTIFICATION_SERVICE);
            android.app.NotificationChannel ch = new android.app.NotificationChannel(UPD_CH, "تحديث التطبيق", android.app.NotificationManager.IMPORTANCE_DEFAULT);
            ch.setShowBadge(false); ch.setSound(null, null); ch.enableVibration(false);
            nm.createNotificationChannel(ch);
        }
        return new androidx.core.app.NotificationCompat.Builder(ctx, UPD_CH).setOnlyAlertOnce(true).setShowWhen(false)
            .setCategory(androidx.core.app.NotificationCompat.CATEGORY_PROGRESS).setVisibility(androidx.core.app.NotificationCompat.VISIBILITY_PUBLIC);
    }

    private void updPost(android.app.Notification n) {
        try { androidx.core.app.NotificationManagerCompat.from(getContext()).notify(UPD_NID, n); } catch (Throwable ignore) { }
    }

    private void updNotifyProgress(long done, long total) {
        long now = System.currentTimeMillis();
        int pct = total > 0 ? (int) Math.min(100, done * 100 / total) : 0;
        if (pct == updNotifPct && now - updNotifAt < 1000) return;
        if (now - updNotifAt < 400 && pct < 100) return;
        updNotifAt = now; updNotifPct = pct;
        String mb = total > 0 ? arDigits(Math.round(done / 1048576f) + " من " + Math.round(total / 1048576f) + " ميجا · " + pct + "٪") : "";
        updPost(updBuilder().setSmallIcon(android.R.drawable.stat_sys_download).setContentTitle("بنحمّل النسخة الجديدة…")
            .setContentText(mb).setOngoing(true).setProgress(100, pct, total <= 0).build());
    }

    private PendingIntent updInstallIntent() {
        try {
            File f = updFile();
            Uri uri = FileProvider.getUriForFile(getContext(), getContext().getPackageName() + ".fileprovider", f);
            Intent i = new Intent(Intent.ACTION_VIEW);
            i.setDataAndType(uri, "application/vnd.android.package-archive");
            i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK);
            return PendingIntent.getActivity(getContext(), 7302, i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        } catch (Throwable t) { return null; }
    }

    private void updNotifyReady() {
        PendingIntent pi = updInstallIntent();
        androidx.core.app.NotificationCompat.Builder b = updBuilder().setSmallIcon(android.R.drawable.stat_sys_download_done)
            .setCategory(androidx.core.app.NotificationCompat.CATEGORY_STATUS)
            .setContentTitle("التحديث جاهز للتثبيت").setContentText("اضغط للتثبيت. بياناتك وإعداداتك هتفضل زي ما هي")
            .setOngoing(false).setAutoCancel(true);
        if (pi != null) { b.setContentIntent(pi); b.addAction(0, "ثبّت الآن", pi); }
        updPost(b.build());
    }

    private void updNotifyError() {
        updPost(updBuilder().setSmallIcon(android.R.drawable.stat_notify_error).setCategory(androidx.core.app.NotificationCompat.CATEGORY_ERROR)
            .setContentTitle("تعذّر تحميل التحديث").setContentText("افتح التطبيق وحاول تاني").setOngoing(false).setAutoCancel(true).build());
    }

    @PluginMethod
    public void notifEnabled(PluginCall call) {
        com.getcapacitor.JSObject o = new com.getcapacitor.JSObject();
        boolean ok = true;
        try { ok = androidx.core.app.NotificationManagerCompat.from(getContext()).areNotificationsEnabled(); } catch (Throwable t) { ok = true; }
        o.put("ok", ok);
        call.resolve(o);
    }

'''
MARK = "    // ---------- Quran Radio (Cairo): the player lives in RadioService ----------"
edit("native/AdhanNotifierPlugin.java", [
    ("import android.app.AlarmManager;\n", "import android.app.AlarmManager;\nimport android.app.PendingIntent;\n"),
    ("while ((r = in.read(buf)) > 0) { out.write(buf, 0, r); done += r; updDone = done; }",
     "while ((r = in.read(buf)) > 0) { out.write(buf, 0, r); done += r; updDone = done; updNotifyProgress(done, total); }"),
    ('                updState = "done";\n                call.resolve();', '                updState = "done";\n                updNotifyReady();\n                call.resolve();'),
    ('                updState = "error";\n                call.reject("download failed: " + updError);', '                updState = "error";\n                updNotifyError();\n                call.reject("download failed: " + updError);'),
    (MARK, NOTIF + MARK),
])

CSS = '''
/* ---------- r130: small update pill ---------- */
.upd-banner .upd-ic { display: none; flex: 0 0 auto; width: 30px; height: 30px; border-radius: 9px; align-items: center; justify-content: center; background: rgba(255,255,255,.14); }
.upd-banner.upd-pill { flex-wrap: nowrap; gap: 8px; padding: 6px 10px; border-radius: 16px; background: #0c2a25; color: #f4eed9; border: 1px solid var(--gold); font-size: 13px; }
.upd-banner.upd-pill .upd-ic { display: none; }
.upd-banner.upd-pill .upd-txt { flex: 1 1 0; display: flex; flex-direction: column; gap: 1px; line-height: 1.3; min-width: 0; }
.upd-banner.upd-pill .upd-txt b { font-size: 13px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.upd-banner.upd-pill .upd-txt small { font-size: 10.5px; opacity: .8; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.upd-banner.upd-pill .upd-row { flex: 0 0 auto; flex-wrap: nowrap; gap: 6px; align-items: center; }
.upd-banner.upd-pill .upd-go { padding: 5px 11px; font-size: 13px; border-radius: 10px; }
.upd-banner.upd-pill .upd-later { width: 26px; height: 26px; padding: 0; border-radius: 50%; font-size: 15px; line-height: 1; border: 1px solid rgba(255,255,255,.35); }
'''
CSSMARK = ".upd-banner .upd-later { border: 1px solid rgba(255,255,255,.5); border-radius: 10px; padding: 6px 12px; background: transparent; color: inherit; font: inherit; font-weight: 700; cursor: pointer; }\n"

NEW_SHOW = r'''  function updShow(phase, o) {
    o = o || {};
    updPhase = phase;
    if (updHidden && phase !== "installing" && phase !== "perm") return;
    if (!updUI) {
      var b = document.createElement("div");
      b.className = "upd-banner"; b.setAttribute("role", "status");
      var ic = document.createElement("span"); ic.className = "upd-ic";
      ic.innerHTML = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v11"/><path d="M7 11l5 5 5-5"/><path d="M5 20h14"/></svg>';
      var t = document.createElement("span"); t.className = "upd-txt";
      var bar = document.createElement("div"); bar.className = "upd-bar"; var fill = document.createElement("i"); bar.appendChild(fill);
      var row = document.createElement("div"); row.className = "upd-row";
      var later = document.createElement("button"); later.type = "button"; later.className = "upd-later";
      var go = document.createElement("button"); go.type = "button"; go.className = "upd-go";
      later.addEventListener("click", function () { updHidden = true; if (updUI) updUI.b.style.display = "none"; });
      go.addEventListener("click", function () { if (updUI && updUI.act) updUI.act(); });
      row.appendChild(go); row.appendChild(later);
      b.appendChild(ic); b.appendChild(t); b.appendChild(bar); b.appendChild(row);
      document.body.appendChild(b);
      updUI = { b: b, t: t, bar: bar, fill: fill, later: later, go: go, act: null };
    }
    var u = updUI;
    u.b.style.display = "";
    u.b.classList.toggle("upd-pill", phase === "available");
    u.t.textContent = "";
    if (o.title) {
      var tb = document.createElement("b"); tb.textContent = o.title; u.t.appendChild(tb);
      var ts = document.createElement("small"); ts.textContent = o.sub || ""; u.t.appendChild(ts);
    } else { u.t.textContent = o.text || ""; }
    u.bar.style.display = phase === "downloading" ? "" : "none";
    if (phase === "downloading") u.fill.style.width = (o.pct || 0) + "%";
    u.go.style.display = o.btn ? "" : "none";
    u.go.textContent = o.btn || "";
    u.later.style.display = phase === "downloading" ? "none" : "";
    u.later.textContent = phase === "available" ? "×" : "بعدين";
    u.later.setAttribute("aria-label", phase === "available" ? "إغلاق" : "بعدين");
    u.act = o.act || null;
  }
'''
NEW_AVAIL = r'''  function updAr(n) { return String(n).replace(/\d/g, function (d) { return "٠١٢٣٤٥٦٧٨٩".charAt(+d); }); }
  function updAvailable() {
    updShow("available", { title: "إصدار جديد من زاد المؤمن", sub: (updSizeMB ? "حوالي " + updAr(updSizeMB) + " ميجا · " : "") + "هيتحمّل في الخلفية", btn: "تحديث", act: updStart });
  }
'''
NEW_START = r'''  function updStart() {
    var AN = anPlugin();
    if (!AN || !AN.downloadUpdate || !updUrl) return;
    var run = function (notifOn) {
      // notifications on: the pill disappears and the notification shade carries progress, then "ready to install".
      // notifications blocked: the pill turns into the in-app progress banner, then the "install now" button.
      updHidden = !!notifOn;
      if (notifOn) { if (updUI) updUI.b.style.display = "none"; }
      else updShow("downloading", { text: "بنبدأ التحميل…", pct: 0 });
      updWatch();
      AN.downloadUpdate({ url: updUrl }).catch(function (e) {
        if (e && String(e.message || e) === "busy") return;
        updStopPoll(); updError();
      });
    };
    (AN.notifEnabled ? AN.notifEnabled() : Promise.resolve({ ok: false })).then(function (r) { run(!!(r && r.ok)); }).catch(function () { run(false); });
  }
'''
s = open("index.html", encoding="utf8").read()
def cut(s, start, end, new):
    a = s.index(start); assert s.count(start) == 1, start
    b = s.index(end, a)
    return s[:a] + new + s[b:]
s = cut(s, "  function updShow(phase, o) {", "  function updStopPoll()", NEW_SHOW)
s = cut(s, "  function updAvailable() {", "  function updReady() {", NEW_AVAIL)
s = cut(s, "  function updStart() {", "  function updNeedPerm() {", NEW_START)
old_err = '  function updError(msg) {\n    updShow('
assert s.count(old_err) == 1
s = s.replace(old_err, '  function updError(msg) {\n    updHidden = false;\n    updShow(')
assert s.count(CSSMARK) == 1
s = s.replace(CSSMARK, CSSMARK + CSS)
open("index.html", "w", encoding="utf8", newline="").write(s)
print("r130 update pill + notifications applied")
