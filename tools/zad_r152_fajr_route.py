#!/usr/bin/env python3
"""r152: the Fajr reminder notification opens the adhan screen, not the home page.

ReminderService built its wake notification from getLaunchIntentForPackage, so a full-screen intent or a tap
landed on whatever page the app was on. It now carries zadRoute = "adhan:الفجر" on both the content intent
and the full-screen intent, the same route the real adhan notification uses (r149). CH_WAKE is already
IMPORTANCE_HIGH, so Android may honour the full-screen intent.
"""
p = "native/ReminderService.java"
s = open(p, encoding="utf-8").read()

old = """            if (wakeKind) b.setFullScreenIntent(PendingIntent.getActivity(this, 3, launch,
                    PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 23 ? PendingIntent.FLAG_IMMUTABLE : 0)), true);
"""
new = """            if (wakeKind) {
                // r152: the Fajr reminder opens the adhan screen itself, not the page the app was left on
                Intent scr = new Intent(Intent.ACTION_MAIN);
                scr.addCategory(Intent.CATEGORY_LAUNCHER);
                scr.setClassName(getPackageName(), getPackageName() + ".MainActivity");
                scr.putExtra("zadRoute", "adhan:\\u0627\\u0644\\u0641\\u062c\\u0631");
                scr.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_SINGLE_TOP);
                PendingIntent scrPi = PendingIntent.getActivity(this, 1520, scr,
                        PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 23 ? PendingIntent.FLAG_IMMUTABLE : 0));
                b.setContentIntent(scrPi);
                b.setFullScreenIntent(scrPi, true);
            }
"""
assert s.count(old) == 1, ("r152: wake full-screen anchor", s.count(old))
s = s.replace(old, new)
open(p, "w", encoding="utf-8").write(s)
print("r152: Fajr reminder routes to the adhan screen")
