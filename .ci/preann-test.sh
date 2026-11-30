PKG=com.zaidalmumin.app
mkdir -p shots
shot() { adb exec-out screencap -p > shots/$1.png; echo "SHOT $1 $(python3 .ci/ds.py shots/$1.png | tr -d '\n')"; }
adb root; sleep 3
adb shell wm size 1080x2160; adb shell wm density 420
echo "=== raw clips in apk"; unzip -l new/app-debug.apk | grep -i "res/raw\|pre_ann" | grep -i "pre_ann" || echo "NO pre_ann clips in apk"
adb install -r new/app-debug.apk
for p in ACCESS_FINE_LOCATION ACCESS_COARSE_LOCATION POST_NOTIFICATIONS; do adb shell pm grant $PKG android.permission.$p || true; done
adb shell settings put global auto_time 0; adb shell settings put global auto_time_zone 0
adb shell service call alarm 3 s16 Africa/Cairo >/dev/null 2>&1 || true
adb shell setprop persist.sys.timezone Africa/Cairo
echo "=== A: fresh install default"
adb shell monkey -p $PKG -c android.intent.category.LAUNCHER 1; sleep 15
adb shell dumpsys alarm | grep -B1 -A3 "$PKG" | grep -i "pre\|type\|when" | head -20 > shots/alarm_default.txt; cat shots/alarm_default.txt
adb shell run-as $PKG cat shared_prefs/adhan.xml > shots/prefs_default.xml 2>&1; grep -i "preAnn\|adhanOn" shots/prefs_default.xml
echo "=== B: turn feature on (prefs as the toggle writes them), min=1"
adb shell am force-stop $PKG
adb pull /data/data/$PKG/shared_prefs/adhan.xml /tmp/adhan.xml
python3 - <<'PY'
import re
t=open('/tmp/adhan.xml',encoding='utf8').read()
t=t.replace('<boolean name="preAnnOn" value="false" />','<boolean name="preAnnOn" value="true" />')
t=re.sub(r'<int name="preAnnMin" value="\d+" />','<int name="preAnnMin" value="1" />',t)
open('/tmp/adhan2.xml','w',encoding='utf8').write(t)
PY
adb push /tmp/adhan2.xml /data/data/$PKG/shared_prefs/adhan.xml
adb shell "chown \$(stat -c %u /data/data/$PKG) /data/data/$PKG/shared_prefs/adhan.xml; chmod 660 /data/data/$PKG/shared_prefs/adhan.xml; restorecon /data/data/$PKG/shared_prefs/adhan.xml"
adb shell run-as $PKG cat shared_prefs/adhan.xml | grep -i "preAnn" | cut -c1-160
adb shell am start-foreground-service -n $PKG/.AdhanService; sleep 5
adb shell dumpsys alarm > /tmp/alarm.txt; grep -n "when.*$PKG" /tmp/alarm.txt | head
python3 - <<'PY'
import re
t=open('/tmp/alarm.txt').read()
ws=sorted(set(int(x) for x in re.findall(r'Alarm\{\w+ type 0 when (\d+) com\.zaidalmumin\.app\}',t)))
print('ALARMS',ws)
p=open('/tmp/adhan2.xml',encoding='utf8').read()
t0=int(re.search(r'name="times">(\d+)\|',p).group(1))
print('first prayer',t0,'expected pre alarm',t0-60000,'FOUND' if (t0-60000) in ws else 'NOT FOUND')
open('/tmp/times.txt','w').write(str(t0-60000) if (t0-60000) in ws else '')
PY
echo "=== C: jump the clock to 45s before the pre-announcement alarm"
PRE=$(sort -n /tmp/times.txt | head -1)
if [ -z "$PRE" ]; then echo "NO ALARM FOUND for the app (feature not scheduled)"; else
echo "pre alarm epoch ms: $PRE  now: $(adb shell date +%s)"
S=$(( PRE/1000 - 45 ))
adb shell "cmd alarm set-time $((S*1000))" || adb shell "date -s @$S"
sleep 2; echo "clock now: $(adb shell date)"
adb logcat -c
sleep 100
echo "=== fired? logcat"
adb logcat -d | grep -i "AdhanService\|AdhanReceiver\|MediaPlayer\|AudioTrack\|zaidalmumin\|ActivityManager.*Adhan\|AlarmManager" | tail -40
echo "=== playback state"
adb shell dumpsys audio | grep -i -A3 "playback\|zaidalmumin" | head -30
echo "=== notification"
adb shell dumpsys notification --noredact | grep -A12 "pkg=$PKG" | grep -i "id=\|tickerText\|android.title\|android.text\|channel\|sound\|importance" | head -20
adb shell cmd statusbar expand-notifications; sleep 2; shot preann_shade
fi
adb logcat -d > logcat.txt
