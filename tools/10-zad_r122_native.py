#!/usr/bin/env python3
"""r122: podcast episodes play in the native background service (RadioService / ExoPlayer): seek, speed, position, ended.
Edits native/RadioService.java and native/AdhanNotifierPlugin.java in place (run before the cp steps)."""
def edit(path, pairs):
    s = open(path, encoding="utf8").read()
    for old, new in pairs:
        if s.count(old) == 1:
            s = s.replace(old, new)
        else:
            print("native patch: anchor already applied in", path)
    open(path, "w", encoding="utf8").write(s)

edit("native/RadioService.java", [
 ('    static final String EXTRA_URL = "url";',
  '    static final String ACTION_SEEK = "__PKG__.RADIO_SEEK";\n    static final String ACTION_SPEED = "__PKG__.RADIO_SPEED";\n    static final String EXTRA_URL = "url";'),
 ('    private static boolean userStopped = false;\n',
  '''    private static boolean userStopped = false;
    // r122: on-demand podcast episode mode (same player and notification as the radio)
    private static boolean vod = false;
    private static String vodTitle = "";
    private static long startPos = 0;
    private static float speed = 1f;
    private static boolean ended = false;
    private static volatile long sPos = 0, sDur = 0;
    private static volatile boolean sPlay = false, sAlive = false, sEnded = false;
    private static volatile String sUrl = "";
'''),
 ('    public static boolean isPlaying() {\n        try { return player != null && player.getPlayWhenReady(); } catch (Throwable t) { return false; }\n    }\n',
  '''    public static boolean isPlaying() {
        try { return player != null && player.getPlayWhenReady() && !(vod && ended); } catch (Throwable t) { return false; }
    }

    public static boolean isVod() { return vod; }
    // thread-safe snapshot (refreshed twice a second on the main thread) for the plugin
    public static boolean snapPlaying() { return sAlive && sPlay; }
    public static boolean snapAlive() { return sAlive; }
    public static boolean snapEnded() { return sEnded; }
    public static long snapPos() { return sPos; }
    public static long snapDur() { return sDur; }
    public static String snapUrl() { return sUrl; }

    public static void startVod(Context c, String url, long posMs, String title, float spd) {
        userStopped = false;
        Intent i = new Intent(c, RadioService.class)
                .setAction(ACTION_START)
                .putExtra(EXTRA_URL, url)
                .putExtra(EXTRA_GAIN, 0)
                .putExtra("vod", true)
                .putExtra("pos", posMs)
                .putExtra("title", title == null ? "" : title)
                .putExtra("speed", spd);
        if (Build.VERSION.SDK_INT >= 26) c.startForegroundService(i);
        else c.startService(i);
    }

    public static void seek(Context c, long posMs) {
        c.startService(new Intent(c, RadioService.class).setAction(ACTION_SEEK).putExtra("pos", posMs));
    }

    public static void setSpeed(Context c, float spd) {
        c.startService(new Intent(c, RadioService.class).setAction(ACTION_SPEED).putExtra("speed", spd));
    }

    public static void pause(Context c) { c.startService(new Intent(c, RadioService.class).setAction(ACTION_PAUSE)); }
    public static void resume(Context c) { c.startService(new Intent(c, RadioService.class).setAction(ACTION_RESUME)); }
'''),
 ('        if (ACTION_PAUSE.equals(action)) {\n',
  '''        if (ACTION_SEEK.equals(action)) {
            try { if (player != null) { player.seekTo(Math.max(0L, intent.getLongExtra("pos", 0L))); ended = false; } } catch (Throwable t) { }
            updateNotification();
            return START_STICKY;
        }
        if (ACTION_SPEED.equals(action)) {
            speed = intent.getFloatExtra("speed", 1f);
            try { if (player != null) player.setPlaybackParameters(new androidx.media3.common.PlaybackParameters(speed)); } catch (Throwable t) { }
            return START_STICKY;
        }
        if (ACTION_PAUSE.equals(action)) {
'''),
 ('            url = intent.getStringExtra(EXTRA_URL);\n            gain = intent.getIntExtra(EXTRA_GAIN, gainMb);\n',
  '''            url = intent.getStringExtra(EXTRA_URL);
            gain = intent.getIntExtra(EXTRA_GAIN, gainMb);
            vod = intent.getBooleanExtra("vod", false);
            vodTitle = intent.getStringExtra("title");
            if (vodTitle == null) vodTitle = "";
            startPos = intent.getLongExtra("pos", 0L);
            speed = intent.getFloatExtra("speed", 1f);
'''),
 ('            url = sp.getString(PREF_URL, "");\n            gain = sp.getInt(PREF_GAIN, 900);\n',
  '''            url = sp.getString(PREF_URL, "");
            gain = sp.getInt(PREF_GAIN, 900);
            vod = sp.getBoolean("vod", false);
            vodTitle = sp.getString("vtitle", "");
            startPos = sp.getLong("vpos", 0L);
            speed = sp.getFloat("vspeed", 1f);
'''),
 ('            sp.edit().putString(PREF_URL, url).putInt(PREF_GAIN, gainMb).apply();',
  '            sp.edit().putString(PREF_URL, url).putInt(PREF_GAIN, gainMb).putBoolean("vod", vod).putString("vtitle", vodTitle).putLong("vpos", startPos).putFloat("vspeed", speed).apply();'),
 ('    private void play(String url) {\n        releasePlayerOnly();\n',
  '    private void play(String url) {\n        releasePlayerOnly();\n        ended = false;\n        sUrl = url == null ? "" : url;\n'),
 ('                @Override public void onAudioSessionIdChanged(int audioSessionId) {',
  '                @Override public void onPlaybackStateChanged(int s) {\n                    if (p != player) return;\n                    if (s == Player.STATE_ENDED && vod) { ended = true; updateNotification(); }\n                }\n                @Override public void onAudioSessionIdChanged(int audioSessionId) {'),
 ('            p.setMediaItem(MediaItem.fromUri(Uri.parse(url)));\n            p.setPlayWhenReady(true);\n            p.prepare();\n',
  '''            p.setMediaItem(MediaItem.fromUri(Uri.parse(url)));
            if (vod) {
                if (startPos > 0) p.seekTo(startPos);
                p.setPlaybackParameters(new androidx.media3.common.PlaybackParameters(speed));
            }
            p.setPlayWhenReady(true);
            p.prepare();
            h.removeCallbacks(tick); h.post(tick);
'''),
 ('    private void retryOrStop() {\n        releasePlayerOnly();\n',
  '    private void retryOrStop() {\n        if (vod && player != null) { try { startPos = player.getCurrentPosition(); } catch (Throwable t) { } }\n        releasePlayerOnly();\n'),
 ('    private final Runnable watchdog = new Runnable() {\n        @Override public void run() {\n            try {\n                if (userStopped) return;\n                if (player != null && player.getPlayWhenReady() && !player.isPlaying()) {',
  '''    private final Runnable tick = new Runnable() {
        @Override public void run() {
            try {
                if (player == null) { sAlive = false; sPlay = false; return; }
                sAlive = true;
                sPos = player.getCurrentPosition();
                long d = player.getDuration();
                sDur = d == C.TIME_UNSET ? 0 : d;
                sEnded = vod && ended;
                sPlay = player.getPlayWhenReady() && !sEnded;
            } catch (Throwable t) { }
            h.postDelayed(this, 500L);
        }
    };

    private final Runnable watchdog = new Runnable() {
        @Override public void run() {
            try {
                if (userStopped) return;
                if (vod && player != null) { try { getSharedPreferences(PREF, MODE_PRIVATE).edit().putLong("vpos", player.getCurrentPosition()).apply(); } catch (Throwable t) { } }
                if (player != null && player.getPlayWhenReady() && !player.isPlaying() && !ended) {'''),
 ('    private static void releasePlayerOnly() {\n        releaseFx();\n',
  '    private static void releasePlayerOnly() {\n        releaseFx();\n        sAlive = false; sPlay = false;\n'),
 ('(playing ? "بث مباشر الآن" : "متوقفة مؤقتاً")', '(playing ? (vod ? "بودكاست زاد" : "بث مباشر الآن") : "متوقفة مؤقتاً")'),
 ('                .setContentTitle("إذاعة القرآن الكريم")', '                .setContentTitle(vod && !vodTitle.isEmpty() ? vodTitle : "إذاعة القرآن الكريم")'),
 ('        rv.setTextViewText(R.id.pr_title, "إذاعة القرآن الكريم");', '        rv.setTextViewText(R.id.pr_title, vod && !vodTitle.isEmpty() ? vodTitle : "إذاعة القرآن الكريم");'),
])

edit("native/AdhanNotifierPlugin.java", [
 ('        try {\n            if (inst == null) return;\n            com.getcapacitor.JSObject o',
  '        try {\n            if (inst == null || RadioService.isVod()) return;\n            com.getcapacitor.JSObject o'),
 ('        o.put("playing", RadioService.isPlaying());\n        call.resolve(o);',
  '        o.put("playing", RadioService.snapPlaying() && !RadioService.isVod());\n        o.put("vod", RadioService.isVod());\n        call.resolve(o);'),
 ('    @PluginMethod\n    public void radioStop(final PluginCall call) {',
  '''    // ---- podcast episodes (same service) ----
    @PluginMethod
    public void podStart(final PluginCall call) {
        final String url = call.getString("url", "");
        if (url == null || !url.startsWith("https://")) { call.reject("bad url"); return; }
        try {
            long pos = call.getData().optLong("pos", 0L);
            float spd = (float) call.getData().optDouble("speed", 1.0);
            RadioService.startVod(getContext(), url, pos, call.getString("title", ""), spd);
            call.resolve();
        } catch (Throwable t) { call.reject("podcast failed"); }
    }

    @PluginMethod
    public void podPos(final PluginCall call) {
        com.getcapacitor.JSObject o = new com.getcapacitor.JSObject();
        o.put("alive", RadioService.snapAlive());
        o.put("vod", RadioService.isVod());
        o.put("playing", RadioService.snapPlaying());
        o.put("ended", RadioService.snapEnded());
        o.put("pos", RadioService.snapPos());
        o.put("dur", RadioService.snapDur());
        o.put("url", RadioService.snapUrl());
        call.resolve(o);
    }

    @PluginMethod
    public void podSeek(final PluginCall call) {
        try { RadioService.seek(getContext(), call.getData().optLong("pos", 0L)); } catch (Throwable t) { }
        call.resolve();
    }

    @PluginMethod
    public void podSpeed(final PluginCall call) {
        try { RadioService.setSpeed(getContext(), (float) call.getData().optDouble("speed", 1.0)); } catch (Throwable t) { }
        call.resolve();
    }

    @PluginMethod
    public void podPause(final PluginCall call) {
        try { RadioService.pause(getContext()); } catch (Throwable t) { }
        call.resolve();
    }

    @PluginMethod
    public void podResume(final PluginCall call) {
        try { RadioService.resume(getContext()); } catch (Throwable t) { }
        call.resolve();
    }

    @PluginMethod
    public void radioStop(final PluginCall call) {'''),
])
print("r122 native ok")
