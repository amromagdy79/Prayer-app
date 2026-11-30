PKG=com.zaidalmumin.app
mkdir -p shots
adb shell wm size 1080x2160
adb shell wm density 420
adb install -r new/app-debug.apk
adb shell monkey -p $PKG -c android.intent.category.LAUNCHER 1
sleep 18
node .ci/features-test.mjs
adb logcat -d > logcat.txt
