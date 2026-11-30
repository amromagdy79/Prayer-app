PKG=com.zaidalmumin.app
mkdir -p shots
shot() { adb exec-out screencap -p > shots/$1.png; echo "SHOT $1 $(python3 .ci/ds.py shots/$1.png | tr -d '\n')"; }
adb root; sleep 3
adb shell wm size 1080x2160; adb shell wm density 420
unzip -l new/app-debug.apk | grep -i "near_" || echo "NO near clips in apk"
adb install -r new/app-debug.apk
for p in ACCESS_FINE_LOCATION ACCESS_COARSE_LOCATION POST_NOTIFICATIONS; do adb shell pm grant $PKG android.permission.$p || true; done
adb shell settings put global auto_time 0
adb shell monkey -p $PKG -c android.intent.category.LAUNCHER 1; sleep 20
node .ci/near-test.mjs || echo "NODE PART FAILED"
sleep 5
adb pull /data/data/$PKG/shared_prefs/adhan.xml /tmp/adhan.xml; grep -i "nearOn\|nearSilent\|preAnnOn" /tmp/adhan.xml
adb shell dumpsys alarm > /tmp/alarm.txt
python3 - <<'PY'
import re
t=open('/tmp/alarm.txt').read()
ws=sorted(set(int(x) for x in re.findall(r'Alarm\{\w+ type 0 when (\d+) com\.zaidalmumin\.app\}',t)))
p=open('/tmp/adhan.xml',encoding='utf8').read()
t0=int(re.search(r'name="times">(\d+)\|',p).group(1))
print('ALARMS',ws,'first prayer',t0,'expected near',t0-900000,'FOUND' if (t0-900000) in ws else 'NOT FOUND')
open('/tmp/near.txt','w').write(str(t0-900000) if (t0-900000) in ws else '')
PY
N=$(cat /tmp/near.txt)
if [ -n "$N" ]; then
S=$(( N/1000 - 45 ))
adb shell "cmd alarm set-time $((S*1000))" || adb shell "date -s @$S"
sleep 2; echo "clock: $(adb shell date)"
adb logcat -c
sleep 75
echo "=== fired? logcat"
adb logcat -d | grep -i "AdhanService\|MediaFocusControl\|AudioTrack: stop\|InterruptionStateProvider.*zaidal" | tail -15
echo "=== notification"
adb shell dumpsys notification --noredact | grep -A14 "pkg=$PKG.*id=510" | grep -i "id=\|android.title\|android.text\|channel" | head -8
adb shell cmd statusbar expand-notifications; sleep 2; shot 62_shade_near
fi
adb logcat -d > logcat.txt
