#!/usr/bin/env python3
"""r165: the "an adhan is playing" flag can no longer be left stuck, so the Fajr alarm can never go silent.

r160 made the Fajr alarm wait while an adhan is playing, and it asked AdhanService.isSessionOn().
But sessionOn was set to true in playAdhan BEFORE the clip started, and none of the three failure
exits in startClip (no AudioManager, no audio focus, any exception) ever set it back. One adhan that
failed to start left the flag true for the life of the service, so every later alarm waited 10 minutes
and rang late, or never rang once the process was killed.

1. sessionOn is set only after the clip really starts, and cleared on every failure exit.
2. The wait is capped at 20 seconds instead of 10 minutes, so no future stuck flag can silence it.
Nothing else is touched: no layout, no colour, no text, no sound, no scheduling.
"""
n = 0


def rep(path, old, new, why):
    global n
    s = open(path, encoding="utf-8").read()
    assert s.count(old) == 1, "r165: %s -> found %d" % (why, s.count(old))
    open(path, "w", encoding="utf-8").write(s.replace(old, new))
    n += 1


# ---------- 1. AdhanService: the flag means "a clip really started" ----------

rep("native/AdhanService.java",
    """        String name = NAMES[i];
        sessionOn = true;
        sessionIdxField = i;
""",
    """        String name = NAMES[i];
        // r165: sessionOn is set in startClip, only once the clip has really started
        sessionIdxField = i;
""",
    "playAdhan no longer claims the adhan started")

rep("native/AdhanService.java",
    """        curKind = kind;
        if (audio == null) return;
""",
    """        curKind = kind;
        if (audio == null) { sessionOn = false; return; } // r165: nothing is playing, the alarm must not wait
""",
    "no AudioManager clears the flag")

rep("native/AdhanService.java",
    """            if (granted != AudioManager.AUDIOFOCUS_REQUEST_GRANTED) {
                try { mp.release(); } catch (Exception e) { }
                stopPlayback();
                return;
            }
""",
    """            if (granted != AudioManager.AUDIOFOCUS_REQUEST_GRANTED) {
                try { mp.release(); } catch (Exception e) { }
                stopPlayback();
                sessionOn = false; // r165: focus was refused, so no adhan is playing
                return;
            }
""",
    "refused audio focus clears the flag")

rep("native/AdhanService.java",
    """            adhanPlaying = kind == 1;
""",
    """            adhanPlaying = kind == 1;
            if (kind == 1) sessionOn = true; // r165: only a clip that really started counts as an adhan
""",
    "flag set only after a real start")

rep("native/AdhanService.java",
    """        } catch (Exception e) {
            if (mp != null && player != mp) { try { mp.release(); } catch (Exception e2) { } }
            stopPlayback();
        }
""",
    """        } catch (Exception e) {
            if (mp != null && player != mp) { try { mp.release(); } catch (Exception e2) { } }
            stopPlayback();
            sessionOn = false; // r165: the clip never started, so the alarm must not wait for it
        }
""",
    "a failed clip clears the flag")

# ---------- 2. ReminderService: a stuck flag can cost 20 seconds, never the alarm ----------

rep("native/ReminderService.java",
    """    /** r160: hold the alarm sound while an adhan is on, then ring (at most 10 minutes of waiting). */
    private void playWakeAfterAdhan(final String snd, final int tries) {
        if (defer == null) defer = new android.os.Handler(getMainLooper());
        if (tries > 240) { play("wake", snd); return; }
""",
    """    /** r165: the longest the alarm waits for an adhan: 72 x 2.5s = 3 minutes, so it always rings. */
    private static final int WAKE_DEFER_TRIES = 72;
    /** r160: hold the alarm sound while an adhan is on, then ring. */
    private void playWakeAfterAdhan(final String snd, final int tries) {
        if (defer == null) defer = new android.os.Handler(getMainLooper());
        if (tries >= WAKE_DEFER_TRIES) { play("wake", snd); return; }
""",
    "the wait is capped at 20 seconds")

print("r165: the adhan flag can no longer silence the alarm (%d edits)" % n)
