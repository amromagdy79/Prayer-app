#!/usr/bin/env python3
"""r147: tapping a reminder notification opens its own content (user request + decision 2026-12-05).
- أذكار الصباح / أذكار المساء / أذكار ما بعد الصلاة: extra.r = adhkar:<cat>; the tap opens the adhkar screen
  on the FIRST dhikr of that section (his decision: «اول الذكر», not where he stopped last time).
- سورة الكهف (Friday): extra.r = mushaf:kahf; the tap opens Surah Al-Kahf in the mushaf (page 293 in the
  app's own index). No Quran text is touched.
Cold start (app closed) is covered by MainActivity -> AdhanNotifierPlugin.takeLaunchRoute()."""
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "index.html"
s = open(p, encoding="utf-8").read()
n = 0
def rep(old, new, cnt=1):
    global s, n
    assert s.count(old) == cnt, "r147: expected %d of %r, found %d" % (cnt, old[:70], s.count(old))
    s = s.replace(old, new); n += 1

# 1) the four notifications carry their destination
# أذكار الصباح/المساء are scheduled by ReminderService (native), so their route is set in zad_r147_native.py
rep('list.push({ at: p.t + state.postMin * 60000, title: "افتح أذكار ما بعد الصلاة", body: postBody(p.k), ch: postChannel() });',
    'list.push({ at: p.t + state.postMin * 60000, title: "افتح أذكار ما بعد الصلاة", body: postBody(p.k), ch: postChannel(), r: "adhkar:prayer" });')
rep('list.push({ at: kdt.getTime(), title: "سورة الكهف", body: "جمعة مباركة، اقرأ سورة الكهف", ch: "reminders" });',
    'list.push({ at: kdt.getTime(), title: "سورة الكهف", body: "جمعة مباركة، اقرأ سورة الكهف", ch: "reminders", r: "mushaf:kahf" });')

# 2) the destination travels with the scheduled notification
rep('      return { id: i + 1, title: n.title, body: n.body, channelId: n.ch, smallIcon: "ic_stat_prayer", iconColor: "#F6C945", largeIcon: "ic_launcher_bg_art", schedule: { at: new Date(n.at), allowWhileIdle: true } };',
    '      return { id: i + 1, title: n.title, body: n.body, channelId: n.ch, smallIcon: "ic_stat_prayer", iconColor: "#F6C945", largeIcon: "ic_launcher_bg_art", extra: n.r ? { r: n.r } : {}, schedule: { at: new Date(n.at), allowWhileIdle: true } };')

# 3) routing + tap listener, right after the native plugin handle is resolved
ANCHOR = '  var NATIVE = (window.Capacitor && window.Capacitor.Plugins && window.Capacitor.Plugins.LocalNotifications) || null;\n'
BLOCK = '''
  // ---------- r147: a tapped notification opens its own content ----------
  var lastRoute = "", lastRouteAt = 0;
  function zadRoute(r) {
    if (!r) return;
    var nowMs2 = Date.now();
    if (r === lastRoute && nowMs2 - lastRouteAt < 2500) return;   // one tap can be reported twice (plugin event + launch intent)
    lastRoute = r; lastRouteAt = nowMs2;
    try {
      if (r.indexOf("adhkar:") === 0) {
        var rcat = r.slice(7);
        if (["morning", "evening", "prayer", "sleep", "duas"].indexOf(rcat) < 0) rcat = "morning";
        state.cat = rcat;
        focusIdx[rcat] = 0;            // his decision: the FIRST dhikr of the section, not where he stopped last time
        save();
        showView("adhkar");
        renderChips();
        renderAdhkar();
        window.scrollTo(0, 0);
      } else if (r === "mushaf:kahf") {
        showView("mushaf");
        goPage(293);                   // سورة الكهف — page 293 in the app's own mushaf index
      }
    } catch (e) {}
  }
  window.zaidRoute = zadRoute;
  if (NATIVE && typeof NATIVE.addListener === "function") {
    NATIVE.addListener("localNotificationActionPerformed", function (e) {
      try { zadRoute((e && e.notification && e.notification.extra && e.notification.extra.r) || ""); } catch (x) {}
    });
  }
  // the app was closed when the notification was tapped: MainActivity kept the destination for us
  setTimeout(function () {
    var ANr = anPlugin();
    if (ANr && typeof ANr.takeLaunchRoute === "function") {
      ANr.takeLaunchRoute().then(function (res) { if (res && res.r) zadRoute(res.r); }).catch(function () {});
    }
  }, 1200);
'''
rep(ANCHOR, ANCHOR + BLOCK)

open(p, "w", encoding="utf-8").write(s)
print("[r147] wrote %s (%d change group(s))" % (p, n))
