set -x
PKG=com.zaidalmumin.app
mkdir -p shots
python3 .ci/slowserver.py new > /tmp/http.log 2>&1 &
adb install -r old/app-debug.apk
for p in ACCESS_FINE_LOCATION ACCESS_COARSE_LOCATION POST_NOTIFICATIONS; do adb shell pm grant $PKG android.permission.$p || true; done
echo "default REQUEST_INSTALL_PACKAGES: $(adb shell appops get $PKG REQUEST_INSTALL_PACKAGES)"
adb shell monkey -p $PKG -c android.intent.category.LAUNCHER 1
sleep 20
node .ci/update-test.mjs || echo "TEST SCRIPT FAILED"
adb logcat -d > logcat.txt
