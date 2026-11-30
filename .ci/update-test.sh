set -x
PKG=com.zaidalmumin.app
mkdir -p shots
python3 .ci/slowserver.py new > /tmp/http.log 2>&1 &
curl -sL -o /tmp/cf https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 && chmod +x /tmp/cf
/tmp/cf tunnel --no-autoupdate --url http://localhost:8000 > /tmp/cf.log 2>&1 &
for i in $(seq 1 40); do U=$(grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' /tmp/cf.log | head -1); [ -n "$U" ] && break; sleep 2; done
export UPD_URL="$U"; echo "UPD_URL=$UPD_URL"
OK=0
for i in $(seq 1 30); do if curl -sI "$UPD_URL/app-debug.apk" | head -1 | grep -q 200; then OK=1; break; fi; sleep 4; done
echo "TUNNEL_OK=$OK"
if [ "$OK" != "1" ]; then export UPD_URL="http://10.0.2.2:8000"; echo "FALLBACK UPD_URL=$UPD_URL"; fi
adb shell wm size 1080x2160; adb shell wm density 420; sleep 3
adb install -r old/app-debug.apk
for p in ACCESS_FINE_LOCATION ACCESS_COARSE_LOCATION POST_NOTIFICATIONS; do adb shell pm grant $PKG android.permission.$p || true; done
echo "default REQUEST_INSTALL_PACKAGES: $(adb shell appops get $PKG REQUEST_INSTALL_PACKAGES)"
adb shell monkey -p $PKG -c android.intent.category.LAUNCHER 1
sleep 20
node .ci/update-test.mjs || echo "TEST SCRIPT FAILED"
adb logcat -d > logcat.txt
