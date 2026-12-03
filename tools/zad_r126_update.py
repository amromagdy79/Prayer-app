#!/usr/bin/env python3
"""r126: smoother in-app update. Download with a progress bar, then an explicit "install now" button,
with an install-permission check (and a jump to the right settings page), a cached-update check on launch,
and a single download at a time. Edits native/AdhanNotifierPlugin.java and index.html in place (run before the cp steps)."""
import re

def edit(path, pairs):
    s = open(path, encoding="utf8").read()
    for old, new in pairs:
        if s.count(old) == 1:
            s = s.replace(old, new)
        else:
            print("native patch: anchor already applied in", path)
    open(path, "w", encoding="utf8", newline="").write(s)

JAVA = r'''
    // ---------- r126: update in steps (download with progress, ready check, permission check, install on tap) ----------
    private static volatile String updState = "idle";
    private static volatile long updDone = 0, updTotal = 0;
    private static volatile String updError = "";
    private static final Object updLock = new Object();

    private File updFile() {
        File d = new File(getContext().getCacheDir(), "updates");
        d.mkdirs();
        return new File(d, "update.apk");
    }

    /** versionCode of the file when it is a complete APK of this same app and newer than the installed one, else -1. */
    private long updValid(File f) {
        try {
            if (!f.exists() || f.length() < 1000000) return -1;
            android.content.pm.PackageManager pm = getContext().getPackageManager();
            android.content.pm.PackageInfo ai = pm.getPackageArchiveInfo(f.getAbsolutePath(), 0);
            if (ai == null || !getContext().getPackageName().equals(ai.packageName)) return -1;
            android.content.pm.PackageInfo cur = pm.getPackageInfo(getContext().getPackageName(), 0);
            long nv = Build.VERSION.SDK_INT >= 28 ? ai.getLongVersionCode() : ai.versionCode;
            long cv = Build.VERSION.SDK_INT >= 28 ? cur.getLongVersionCode() : cur.versionCode;
            return nv > cv ? nv : -1;
        } catch (Throwable t) { return -1; }
    }

    @PluginMethod
    public void downloadUpdate(PluginCall call) {
        final String url = call.getString("url", "");
        synchronized (updLock) {
            if ("downloading".equals(updState)) { call.reject("busy"); return; }
            updState = "downloading"; updDone = 0; updTotal = 0; updError = "";
        }
        new Thread(() -> {
            File part = new File(updFile().getParentFile(), "update.apk.part");
            HttpURLConnection c = null;
            try {
                if (!url.startsWith("https://") && !url.startsWith("http://")) throw new Exception("bad url");
                c = (HttpURLConnection) new URL(url).openConnection();
                c.setInstanceFollowRedirects(true);
                c.setConnectTimeout(15000);
                c.setReadTimeout(30000);
                c.connect();
                if (c.getResponseCode() != 200) throw new Exception("http " + c.getResponseCode());
                long total = c.getContentLengthLong();
                updTotal = total;
                long done = 0;
                try (InputStream in = c.getInputStream(); FileOutputStream out = new FileOutputStream(part)) {
                    byte[] buf = new byte[65536];
                    int r;
                    while ((r = in.read(buf)) > 0) { out.write(buf, 0, r); done += r; updDone = done; }
                    out.getFD().sync();
                }
                if (total > 0 && done != total) throw new Exception("short download");
                File f = updFile();
                if (f.exists()) f.delete();
                if (!part.renameTo(f)) throw new Exception("rename failed");
                if (updValid(f) < 0) { f.delete(); throw new Exception("not a newer build of this app"); }
                updState = "done";
                call.resolve();
            } catch (Throwable e) {
                try { part.delete(); } catch (Throwable ignore) {}
                updError = String.valueOf(e.getMessage());
                updState = "error";
                call.reject("download failed: " + updError);
            } finally {
                if (c != null) c.disconnect();
            }
        }).start();
    }

    @PluginMethod
    public void updateStatus(PluginCall call) {
        com.getcapacitor.JSObject o = new com.getcapacitor.JSObject();
        o.put("state", updState);
        o.put("done", updDone);
        o.put("total", updTotal);
        o.put("error", updError);
        call.resolve(o);
    }

    /** A finished, valid update already sits in the cache (for example after the permission screen restarted the app). */
    @PluginMethod
    public void updateReady(PluginCall call) {
        File f = updFile();
        long v = updValid(f);
        if (v < 0 && f.exists() && !"downloading".equals(updState)) { try { f.delete(); } catch (Throwable ignore) {} }
        com.getcapacitor.JSObject o = new com.getcapacitor.JSObject();
        o.put("ready", v > 0);
        o.put("version", v);
        call.resolve(o);
    }

    @PluginMethod
    public void canInstallApk(PluginCall call) {
        boolean ok = true;
        try {
            if (Build.VERSION.SDK_INT >= 26) ok = getContext().getPackageManager().canRequestPackageInstalls();
        } catch (Throwable t) { ok = true; }
        com.getcapacitor.JSObject o = new com.getcapacitor.JSObject();
        o.put("ok", ok);
        call.resolve(o);
    }

    /** Opens "install unknown apps" for this app; on phones that lack that page, falls back to the security or main settings. */
    @PluginMethod
    public void openInstallSettings(PluginCall call) {
        String pkg = getContext().getPackageName();
        Intent[] tries = new Intent[] {
            new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:" + pkg)),
            new Intent(Settings.ACTION_SECURITY_SETTINGS),
            new Intent(Settings.ACTION_SETTINGS)
        };
        for (Intent i : tries) {
            try {
                i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                getContext().startActivity(i);
                com.getcapacitor.JSObject o = new com.getcapacitor.JSObject();
                o.put("opened", i.getAction());
                call.resolve(o);
                return;
            } catch (Throwable ignore) {}
        }
        call.reject("no settings screen");
    }

    /** Opens the system installer for the downloaded file. Only called from a tap, so the screen is on and the user is looking at it. */
    @PluginMethod
    public void installDownloaded(PluginCall call) {
        try {
            File f = updFile();
            if (updValid(f) < 0) { call.reject("NO_FILE"); return; }
            if (Build.VERSION.SDK_INT >= 26 && !getContext().getPackageManager().canRequestPackageInstalls()) { call.reject("NO_PERMISSION"); return; }
            Uri uri = FileProvider.getUriForFile(getContext(), getContext().getPackageName() + ".fileprovider", f);
            Intent i = new Intent(Intent.ACTION_VIEW);
            i.setDataAndType(uri, "application/vnd.android.package-archive");
            i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            try {
                for (android.content.pm.ResolveInfo ri : getContext().getPackageManager().queryIntentActivities(i, 0)) {
                    getContext().grantUriPermission(ri.activityInfo.packageName, uri, Intent.FLAG_GRANT_READ_URI_PERMISSION);
                }
            } catch (Throwable ignore) {}
            android.app.Activity a = getActivity();
            if (a != null) {
                a.startActivity(i);
            } else {
                i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                getContext().startActivity(i);
            }
            call.resolve();
        } catch (Throwable e) {
            call.reject("install failed: " + e.getMessage());
        }
    }

'''
MARK = "    // ---------- Quran Radio (Cairo): the player lives in RadioService ----------"
edit("native/AdhanNotifierPlugin.java", [(MARK, JAVA + MARK)])

CSS = '''
/* ---------- r126: update flow ---------- */
.upd-banner { flex-wrap: wrap; }
.upd-banner .upd-txt { flex: 1 1 100%; line-height: 1.5; }
.upd-banner .upd-bar { flex: 1 1 100%; height: 8px; border-radius: 6px; background: rgba(255,255,255,.28); overflow: hidden; }
.upd-banner .upd-bar > i { display: block; height: 100%; width: 0; background: var(--gold); transition: width .3s; }
.upd-banner .upd-row { display: flex; gap: 8px; flex: 1 1 100%; justify-content: flex-end; }
.upd-banner .upd-later { border: 1px solid rgba(255,255,255,.5); border-radius: 10px; padding: 6px 12px; background: transparent; color: inherit; font: inherit; font-weight: 700; cursor: pointer; }
'''
CSSMARK = ".upd-go { border: 0; border-radius: 10px; padding: 6px 14px; background: var(--gold); color: var(--gold-ink); font: inherit; font-weight: 800; cursor: pointer; }\n"

NEWJS = r'''  var updUI = null, updPoll = null, updPhase = "idle", updUrl = "", updSizeMB = 0, updHidden = false;
  function updPct(st) { return st && st.total > 0 ? Math.max(0, Math.min(100, Math.floor(st.done * 100 / st.total))) : 0; }
  function updShow(phase, o) {
    o = o || {};
    updPhase = phase;
    if (updHidden && phase !== "installing" && phase !== "perm") return;
    if (!updUI) {
      var b = document.createElement("div");
      b.className = "upd-banner"; b.setAttribute("role", "status");
      var t = document.createElement("span"); t.className = "upd-txt";
      var bar = document.createElement("div"); bar.className = "upd-bar"; var fill = document.createElement("i"); bar.appendChild(fill);
      var row = document.createElement("div"); row.className = "upd-row";
      var later = document.createElement("button"); later.type = "button"; later.className = "upd-later"; later.textContent = "بعدين";
      var go = document.createElement("button"); go.type = "button"; go.className = "upd-go";
      later.addEventListener("click", function () { updHidden = true; if (updUI) updUI.b.style.display = "none"; });
      go.addEventListener("click", function () { if (updUI && updUI.act) updUI.act(); });
      row.appendChild(later); row.appendChild(go);
      b.appendChild(t); b.appendChild(bar); b.appendChild(row);
      document.body.appendChild(b);
      updUI = { b: b, t: t, bar: bar, fill: fill, later: later, go: go, act: null };
    }
    var u = updUI;
    u.b.style.display = "";
    u.t.textContent = o.text || "";
    u.bar.style.display = phase === "downloading" ? "" : "none";
    if (phase === "downloading") u.fill.style.width = (o.pct || 0) + "%";
    u.go.style.display = o.btn ? "" : "none";
    u.go.textContent = o.btn || "";
    u.later.style.display = phase === "downloading" ? "none" : "";
    u.act = o.act || null;
  }
  function updStopPoll() { if (updPoll) { clearInterval(updPoll); updPoll = null; } }
  function updAvailable() {
    updShow("available", { text: "فيه تحديث جديد للتطبيق" + (updSizeMB ? " (حوالي " + updSizeMB + " ميجا)" : "") + ". هيتنزّل وانت بتستخدم التطبيق عادي، وبعدها تضغط «ثبّت الآن».", btn: "نزّل التحديث", act: updStart });
  }
  function updReady() {
    updShow("ready", { text: "التحديث نزل وجاهز. اضغط «ثبّت الآن» وبعدها اضغط «تثبيت» في الشاشة اللي هتظهر.", btn: "ثبّت الآن", act: updInstall });
  }
  function updError(msg) {
    updShow("error", { text: msg || "مقدرناش نحمّل التحديث. اتأكد من النت وحاول تاني.", btn: "حاول تاني", act: updStart });
  }
  function updWatch() {
    var AN = anPlugin();
    if (!AN || !AN.updateStatus) return;
    updStopPoll();
    updPoll = setInterval(function () {
      AN.updateStatus().then(function (st) {
        if (st.state === "downloading") {
          var p = updPct(st), mb = st.total > 0 ? " (" + Math.round(st.done / 1048576) + " من " + Math.round(st.total / 1048576) + " ميجا)" : "";
          updShow("downloading", { text: "بنحمّل التحديث… " + (st.total > 0 ? p + "٪" : "") + mb + ". كمّل استخدام التطبيق عادي.", pct: p });
        } else if (st.state === "done") { updStopPoll(); updReady(); }
        else if (st.state === "error") { updStopPoll(); updError(); }
      }).catch(function () {});
    }, 400);
  }
  function updStart() {
    var AN = anPlugin();
    if (!AN || !AN.downloadUpdate || !updUrl) return;
    updShow("downloading", { text: "بنبدأ التحميل…", pct: 0 });
    updWatch();
    AN.downloadUpdate({ url: updUrl }).catch(function (e) {
      if (e && String(e.message || e) === "busy") return;
      updStopPoll(); updError();
    });
  }
  function updNeedPerm() {
    updShow("perm", { text: "الموبايل محتاج إذن عشان التطبيق يثبّت التحديث. اضغط «افتح الإعدادات» وفعّل «السماح من هذا المصدر»، وبعدين ارجع للتطبيق. التحديث متنزّل وهيفضل جاهز.", btn: "افتح الإعدادات", act: function () {
      var AN = anPlugin();
      if (AN && AN.openInstallSettings) AN.openInstallSettings().catch(function () { showAppToast("افتح إعدادات الموبايل وفعّل تثبيت التطبيقات من هذا التطبيق"); });
    } });
  }
  function updInstall() {
    var AN = anPlugin();
    if (!AN || !AN.canInstallApk || !AN.installDownloaded) return;
    AN.canInstallApk().then(function (r) {
      if (!r || r.ok === false) { updNeedPerm(); return; }
      return AN.installDownloaded().then(function () {
        updShow("installing", { text: "اضغط «تثبيت» في الشاشة اللي ظهرت. لو ما ظهرتش أو اتقفلت، اضغط الزرار تاني.", btn: "افتح التثبيت تاني", act: updInstall });
      }).catch(function (e) {
        var m = String((e && e.message) || e);
        if (m.indexOf("NO_PERMISSION") >= 0) updNeedPerm();
        else if (m.indexOf("NO_FILE") >= 0) { updStart(); }
        else updError("مقدرناش نفتح شاشة التثبيت. حاول تاني.");
      });
    }).catch(function () { updError("مقدرناش نفتح شاشة التثبيت. حاول تاني."); });
  }
  document.addEventListener("visibilitychange", function () {
    if (document.visibilityState !== "visible" || updPhase !== "perm") return;
    var AN = anPlugin();
    if (AN && AN.canInstallApk) AN.canInstallApk().then(function (r) { if (r && r.ok !== false) updReady(); }).catch(function () {});
  });
  function showUpdateBanner(url, sizeBytes) {
    updUrl = url; updSizeMB = sizeBytes ? Math.round(sizeBytes / 1048576) : 0; updHidden = false;
    updAvailable();
  }
  window.__zadUpdate = { show: showUpdateBanner };
  function checkUpdate() {
    var AN = anPlugin();
    if (!NATIVE || !AN || !AN.installUpdate || !APP_BUILD) return;
    // an update that is already downloading, or already downloaded earlier, is resumed before asking GitHub
    var pre = (AN.updateStatus ? AN.updateStatus() : Promise.resolve({ state: "idle" })).catch(function () { return { state: "idle" }; });
    pre.then(function (st) {
      if (st.state === "downloading") { updWatch(); return true; }
      if (!AN.updateReady) return false;
      return AN.updateReady().then(function (r) { if (r && r.ready) { updReady(); return true; } return false; }).catch(function () { return false; });
    }).then(function (handled) {
      if (handled) return;
      return fetch("https://api.github.com/repos/" + UPD_REPO + "/releases/latest", { headers: { Accept: "application/vnd.github+json" } })
        .then(function (r) { return r.ok ? r.json() : null; })
        .then(function (rel) {
          if (!rel || !rel.tag_name) return;
          var n = parseInt(String(rel.tag_name).replace(/\D/g, ""), 10);
          var apk = (rel.assets || []).filter(function (a) { return /\.apk$/i.test(a.name); })[0];
          if (n && n > APP_BUILD && apk) showUpdateBanner(apk.browser_download_url, apk.size);
        });
    }).catch(function () {});
  }
  setTimeout(checkUpdate, 3000);
'''
s = open("index.html", encoding="utf8").read()
a = s.index("  function showUpdateBanner(url) {")
endm = "  setTimeout(checkUpdate, 3000);\n"
b = s.index(endm, a) + len(endm)
assert s.count("  function showUpdateBanner(url) {") == 1 and s.count(endm) == 1
old = s[a:b]
assert "AN.installUpdate({ url: url })" in old and old.count("function checkUpdate") == 1
s = s[:a] + NEWJS + s[b:]
assert s.count(CSSMARK) == 1
s = s.replace(CSSMARK, CSSMARK + CSS)
open("index.html", "w", encoding="utf8", newline="").write(s)
print("r126 update flow applied")
