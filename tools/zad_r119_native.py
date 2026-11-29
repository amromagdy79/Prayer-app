#!/usr/bin/env python3
"""r119: native side of per-country prayer settings and the smaller persistent notification. Edits native/*.java and native/pn_custom.xml in place (run before the cp steps)."""
import re
def edit(path, pairs):
    s = open(path, encoding="utf8").read()
    for old, new in pairs:
        assert s.count(old) == 1, (path, old[:60], s.count(old))
        s = s.replace(old, new)
    open(path, "w", encoding="utf8").write(s)

edit("native/AdhanService.java", [
 ('    static long cairoDayStartUTC(long ms) {\n        java.util.Calendar c = java.util.Calendar.getInstance(java.util.TimeZone.getTimeZone("Africa/Cairo"));',
  '    static double FA = 19.5, IA = 17.5;\n    static int IM = 0;\n    static String TZ = "Africa/Cairo";\n    static long cairoDayStartUTC(long ms) {\n        java.util.Calendar c = java.util.Calendar.getInstance(java.util.TimeZone.getTimeZone(TZ));'),
 ('double fajr = noon - halfArc(-19.5, latR, decl);', 'double fajr = noon - halfArc(-FA, latR, decl);'),
 ('double isha = noon + halfArc(-17.5, latR, decl);', 'double isha = IM > 0 ? maghrib + IM : noon + halfArc(-IA, latR, decl);'),
 ('    private static int[] adjOf(SharedPreferences sp) {\n        int[] a = new int[5];',
  '    private static int[] adjOf(SharedPreferences sp) {\n        try { FA = Double.parseDouble(sp.getString("fa", "19.5")); IA = Double.parseDouble(sp.getString("ia", "17.5")); IM = Integer.parseInt(sp.getString("im", "0")); } catch (NumberFormatException e) { FA = 19.5; IA = 17.5; IM = 0; }\n        String tzs = sp.getString("tz", "Africa/Cairo"); TZ = tzs.isEmpty() ? "Africa/Cairo" : tzs;\n        int[] a = new int[5];'),
])
edit("native/AdhanNotifierPlugin.java", [
 ('        String per = call.getString("per", "11111");',
  '        String per = call.getString("per", "11111");\n        String fa = call.getString("fa", "19.5"), ia = call.getString("ia", "17.5"), im = call.getString("im", "0"), tzn = call.getString("tz", "Africa/Cairo");'),
 ('.putString("asr", asr).putString("adj", adj).putString("per", per)', '.putString("asr", asr).putString("adj", adj).putString("per", per)\n                .putString("fa", fa).putString("ia", ia).putString("im", im).putString("tz", tzn)'),
])
edit("native/pn_custom.xml", [
 ('android:paddingTop="6dp"\n    android:paddingBottom="6dp">', 'android:paddingTop="3dp"\n    android:paddingBottom="3dp">'),
 ('android:layout_width="40dp"\n        android:layout_height="40dp"', 'android:layout_width="26dp"\n        android:layout_height="26dp"'),
 ('android:autoSizeMaxTextSize="19sp"', 'android:autoSizeMaxTextSize="15sp"'),
 ('android:textSize="19sp"', 'android:textSize="15sp"'),
 ('android:textSize="28sp"', 'android:textSize="22sp"'),
 ('android:textSize="10sp"', 'android:textSize="8sp"'),
])
print("r119 native ok")
