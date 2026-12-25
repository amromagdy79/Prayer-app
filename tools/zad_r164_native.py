#!/usr/bin/env python3
"""r164 native: saving the notification settings repaints the card at once.

The settings already reach the service, but the card only changed on the next
30s ticker pass, so a change looked like nothing happened. The plugin now sends
ACTION_REFRESH with the same start, and the service repaints on that action.
"""
n = 0


def rep(path, old, new, why):
    global n
    s = open(path, encoding="utf-8").read()
    assert s.count(old) == 1, "r164 native: %s -> found %d" % (why, s.count(old))
    open(path, "w", encoding="utf-8").write(s.replace(old, new))
    n += 1


rep("native/AdhanService.java",
    '    public static final String ACTION_RESCHEDULE = "__PKG__.RESCHEDULE";\n',
    '    public static final String ACTION_RESCHEDULE = "__PKG__.RESCHEDULE";\n'
    '    public static final String ACTION_REFRESH = "__PKG__.REFRESH"; // r164: settings saved, repaint now\n',
    "ACTION_REFRESH constant")

rep("native/AdhanService.java",
    """        } else if (ACTION_STOP_PLAYBACK.equals(action)) {
            sessionOn = false;
            stopPlayback();
        }
""",
    """        } else if (ACTION_STOP_PLAYBACK.equals(action)) {
            sessionOn = false;
            stopPlayback();
        } else if (ACTION_REFRESH.equals(action)) {
            refresh(); // r164: a saved setting shows at once instead of waiting for the 30s ticker
        }
""",
    "ACTION_REFRESH handling")

rep("native/AdhanNotifierPlugin.java",
    """    private void startService() {
        Intent i = new Intent(getContext(), AdhanService.class);
""",
    """    private void startService() {
        Intent i = new Intent(getContext(), AdhanService.class);
        i.setAction(AdhanService.ACTION_REFRESH); // r164: repaint the card the moment the settings are saved
""",
    "plugin sends ACTION_REFRESH")

print("r164 native ok: %d edits" % n)
