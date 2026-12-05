#!/usr/bin/env python3
"""r147 native:
1) AdhanNotifierPlugin: LAUNCH_ROUTE + takeLaunchRoute() so the page can pick up a destination when the
   app was closed when the notification was tapped.
2) ReminderService: the morning/evening adhkar notifications carry zadRoute on their launch intent, so the
   tap opens the adhkar screen on the first dhikr of that section (user decision 2026-12-05)."""
p = "native/AdhanNotifierPlugin.java"
s = open(p, encoding="utf-8").read()
anchor = '    /** Settings: play one reminder sound now, without touching the schedule. */\n    @PluginMethod\n    public void testReminder(PluginCall call) {'
assert s.count(anchor) == 1, "r147: testReminder anchor not found once"
block = '''    /** r147: destination carried by the notification that launched the app (set by MainActivity). */
    public static String LAUNCH_ROUTE = null;

    /** r147: hands the pending destination to the page once, then clears it. */
    @PluginMethod
    public void takeLaunchRoute(PluginCall call) {
        com.getcapacitor.JSObject o = new com.getcapacitor.JSObject();
        o.put("r", LAUNCH_ROUTE == null ? "" : LAUNCH_ROUTE);
        LAUNCH_ROUTE = null;
        call.resolve(o);
    }

'''
s = s.replace(anchor, block + anchor)
open(p, "w", encoding="utf-8").write(s)

q = "native/ReminderService.java"
t = open(q, encoding="utf-8").read()
a2 = '            launch.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);\n'
assert t.count(a2) == 1, "r147: ReminderService launch.setFlags anchor not found once"
b2 = a2 + '''            // r147: the tap opens the matching adhkar section
            String rk = item.optString("k");
            if ("morning".equals(rk)) launch.putExtra("zadRoute", "adhkar:morning");
            else if ("evening".equals(rk)) launch.putExtra("zadRoute", "adhkar:evening");
'''
t = t.replace(a2, b2)
open(q, "w", encoding="utf-8").write(t)
print("r147 native ok (plugin route + reminder launch extras)")
