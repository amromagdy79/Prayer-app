set -x
PKG=com.zaidalmumin.app
mkdir -p shots
python3 .ci/slowserver.py new > /tmp/http.log 2>&1 &
check() { c=$(curl -s -m 8 -o /dev/null -w "%{http_code}" "$1/app-debug.apk"); echo "check $1 -> $c"; [ "$c" = "200" ]; }
UPD_URL=""
curl -sL -o /tmp/cf https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 && chmod +x /tmp/cf
/tmp/cf tunnel --no-autoupdate --url http://localhost:8000 > /tmp/cf.log 2>&1 &
for i in $(seq 1 15); do U=$(grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' /tmp/cf.log | head -1); [ -n "$U" ] && break; sleep 2; done
if [ -n "$U" ]; then for i in $(seq 1 10); do check "$U" && UPD_URL="$U" && break; sleep 3; done; fi
echo "CF_URL=$U picked=$UPD_URL"
if [ -z "$UPD_URL" ]; then
  ssh -o StrictHostKeyChecking=no -o ServerAliveInterval=20 -R 80:localhost:8000 nokey@localhost.run > /tmp/lhr.log 2>&1 &
  for i in $(seq 1 15); do U=$(grep -o 'https://[a-z0-9]*\.lhr\.life' /tmp/lhr.log | head -1); [ -n "$U" ] && break; sleep 2; done
  if [ -n "$U" ]; then for i in $(seq 1 10); do check "$U" && UPD_URL="$U" && break; sleep 3; done; fi
  echo "LHR_URL=$U picked=$UPD_URL"; tail -5 /tmp/lhr.log
fi
if [ -z "$UPD_URL" ]; then
  ssh -p 443 -o StrictHostKeyChecking=no -o ServerAliveInterval=20 -R0:localhost:8000 a.pinggy.io > /tmp/pg.log 2>&1 &
  for i in $(seq 1 15); do U=$(grep -o 'https://[a-z0-9-]*\.pinggy[a-z.-]*' /tmp/pg.log | head -1); [ -n "$U" ] && break; sleep 2; done
  if [ -n "$U" ]; then for i in $(seq 1 10); do check "$U" && UPD_URL="$U" && break; sleep 3; done; fi
  echo "PINGGY_URL=$U picked=$UPD_URL"; tail -5 /tmp/pg.log
fi
export UPD_URL; echo "UPD_URL=$UPD_URL"
adb shell wm size 1080x2160; adb shell wm density 420; sleep 3
adb install -r old/app-debug.apk
for p in ACCESS_FINE_LOCATION ACCESS_COARSE_LOCATION POST_NOTIFICATIONS; do adb shell pm grant $PKG android.permission.$p || true; done
echo "default REQUEST_INSTALL_PACKAGES: $(adb shell appops get $PKG REQUEST_INSTALL_PACKAGES)"
adb shell monkey -p $PKG -c android.intent.category.LAUNCHER 1
sleep 20
node .ci/update-test2.mjs || echo "TEST SCRIPT FAILED"
adb logcat -d > logcat.txt
