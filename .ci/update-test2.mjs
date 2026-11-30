import WebSocket from 'ws';
import { execSync } from 'node:child_process';
import fs from 'node:fs';
const PKG = 'com.zaidalmumin.app';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sh = (c) => { try { return execSync(c, { shell: '/bin/bash', maxBuffer: 1 << 27 }).toString(); } catch (e) { return 'ERR ' + e.message; } };
const res = { steps: [] };
const step = (name, o) => { res.steps.push({ name, ...o }); console.log('STEP ' + JSON.stringify({ name, ...o })); };
const shot = (n) => { fs.mkdirSync('shots', { recursive: true }); sh(`adb exec-out screencap -p > shots/${n}.png`); console.log('SHOT ' + n + ' ' + sh(`python3 .ci/ds.py shots/${n}.png`).trim()); };
let ws, id = 0; const pend = new Map();
const attach = async () => {
  for (let k = 0; k < 20; k++) {
    const pid = sh(`adb shell pidof ${PKG}`).trim();
    if (pid && !pid.startsWith('ERR')) {
      sh(`adb forward tcp:9222 localabstract:webview_devtools_remote_${pid}`);
      try {
        const list = await (await fetch('http://127.0.0.1:9222/json/list')).json();
        const t = list.find((x) => x.type === 'page' && x.webSocketDebuggerUrl);
        if (t) {
          ws = new WebSocket(t.webSocketDebuggerUrl);
          await new Promise((r, j) => { ws.on('open', r); ws.on('error', j); });
          ws.on('message', (m) => { const d = JSON.parse(m); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); } });
          await send('Runtime.enable');
          return pid;
        }
      } catch (e) {}
    }
    await sleep(2000);
  }
  throw new Error('no webview target');
};
const send = (method, params = {}) => new Promise((r) => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const ev = async (expr) => { const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true }); if (r.result?.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 300)); return r.result?.result?.value; };
const tapSel = async (sel) => { const box = await ev(`(() => { const b = document.querySelector(${JSON.stringify(sel)}); if (!b || b.offsetParent === null && getComputedStyle(b).position !== 'fixed') return null; const r = b.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; })()`); if (!box) return false; for (const type of ['mousePressed', 'mouseReleased']) await send('Input.dispatchMouseEvent', { type, x: box.x, y: box.y, button: 'left', clickCount: 1 }); return true; };
const banner = () => ev(`(() => { const t = document.querySelector('.upd-banner .upd-txt'); const f = document.querySelector('.upd-banner .upd-bar > i'); const g = document.querySelector('.upd-banner .upd-go'); return t ? { text: t.textContent, w: f ? f.style.width : '', btn: g && g.style.display !== 'none' ? g.textContent : '' } : null; })()`);
const waitBanner = async (re, ms, samples) => { const t0 = Date.now(); let b; while (Date.now() - t0 < ms) { b = await banner(); if (samples && b) samples.push(Math.round((Date.now() - t0) / 100) / 10 + 's ' + b.w + ' ' + b.text.slice(0, 30)); if (b && re.test(b.text)) return b; await sleep(400); } return b; };
const ui = () => { sh('adb shell uiautomator dump /sdcard/u.xml >/dev/null'); return sh('adb shell cat /sdcard/u.xml'); };
const tapUi = (xml, re) => { const nodes = xml.split('<node ').filter((n) => re.test(n)); for (const n of nodes) { const m = n.match(/bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"/); if (m) { const x = Math.round((+m[1] + +m[3]) / 2), y = Math.round((+m[2] + +m[4]) / 2); sh(`adb shell input tap ${x} ${y}`); return [x, y, (n.match(/text="([^"]*)"/) || [])[1]]; } } return null; };
const texts = (xml) => (xml.match(/text="[^"]+"/g) || []).slice(0, 14);
const ver = () => (sh(`adb shell dumpsys package ${PKG}`).match(/versionCode=(\d+)/) || [])[1];


const shade = async () => { sh('adb shell cmd statusbar expand-notifications'); await sleep(1800); };
const unshade = async () => { sh('adb shell cmd statusbar collapse'); await sleep(800); };
const hasText = (xml, re) => re.test(xml);
await attach();
await ev("localStorage.setItem('r130test','keepme')");
const URLAPK = process.env.UPD_URL + '/app-debug.apk';
step('start', { versionBefore: ver(), hook: await ev('typeof window.__zadUpdate'), methods: await ev("Object.keys((window.Capacitor&&Capacitor.Plugins&&Capacitor.Plugins.AdhanNotifier)||{}).filter(k=>/update|install|Install|notif/i.test(k))") });
step('notifEnabled real', { r: await ev('Capacitor.Plugins.AdhanNotifier.notifEnabled().then(r=>JSON.stringify(r))') });

// ---- A. fallback: notifications reported OFF (stubbed in the page; the emulator is API 30 so a real denial cannot be set) ----
await ev("Capacitor.Plugins.AdhanNotifier.notifEnabled = function(){ return Promise.resolve({ok:false}); }; window.__zadUpdate.show('" + URLAPK + "', 80000000)");
await sleep(700);
step('A pill', { b: await banner(), cls: await ev("document.querySelector('.upd-banner').className") });
shot('40_pill');
step('A tap update', { tapped: await tapSel('.upd-go') });
let sa = []; const ta = Date.now(); let gotProg = false;
while (Date.now() - ta < 120000) {
  const b = await banner();
  if (!gotProg && b && /[\d٠-٩]+٪/.test(b.text)) { gotProg = true; shot('41_fallback_progress'); }
  if (b && /جاهز/.test(b.text)) break; await sleep(500);
}
step('A fallback banner ready', { b: await banner(), sawProgressInApp: gotProg });
shot('42_fallback_ready');
await ev("window.__zadUpdate.show('http://127.0.0.1:9/none.apk', 1000)");
await sleep(700);
step('A2 tap bad update', { tapped: await tapSel('.upd-go') });
for (let i = 0; i < 40; i++) { const b = await banner(); if (b && /فشل|مقدرناش/.test(b.text)) break; await sleep(500); }
step('A2 error banner', { b: await banner() });
shot('42b_error');
await unshade();
sh(`adb shell run-as ${PKG} rm -rf cache/updates`);
try { await ev('location.reload()'); } catch (e) {}
await sleep(6000); try { ws.close(); } catch (e) {} await attach();

// ---- B. notifications ON: pill disappears, notification carries progress, then ready ----
step('B stub gone', { notifEnabled: await ev('Capacitor.Plugins.AdhanNotifier.notifEnabled().then(r=>JSON.stringify(r))') });
await ev("window.__zadUpdate.show('" + URLAPK + "', 80000000)");
await sleep(700);
shot('43_pill_again');
step('B tap update', { tapped: await tapSel('.upd-go') });
await sleep(600);
await shade();
let xml = ui(); let sawProg = hasText(xml, /بنحمّل النسخة الجديدة/);
step('B shade progress (early)', { sawProgressNotification: sawProg, texts: texts(xml) });
shot('45_shade_progress');
await unshade();
step('B pill after tap', { banner: await ev("(() => { const b = document.querySelector('.upd-banner'); return b ? getComputedStyle(b).display : 'none-no-element'; })()") });
shot('44_pill_gone');
const notifs = () => { const d = sh('adb shell dumpsys notification --noredact'); return d.split('NotificationRecord').filter((x) => x.includes('pkg=' + PKG) && /zad_update/.test(x)).map((x) => ((x.match(/android\.title=([^\n]*)/) || [])[1] || '') + ' | ' + ((x.match(/android\.text=([^\n]*)/) || [])[1] || '') + ' | prog=' + ((x.match(/android\.progress=(\d+)/) || [])[1] || '')); };
step('B notification list (dumpsys) during download', { n: notifs() });
await unshade();
const tb = Date.now(); let ready = false;
while (Date.now() - tb < 150000) {
  const st = await ev('Capacitor.Plugins.AdhanNotifier.updateStatus().then(r=>JSON.stringify(r))');
  if (/"state":"done"/.test(st)) { ready = true; break; } await sleep(1500);
}
step('B download finished', { ready });
await sleep(1000);
step('B notification list (dumpsys) when ready', { n: notifs() });
await shade();
xml = ui();
step('B shade ready', { sawReady: hasText(xml, /التحديث جاهز للتثبيت/), texts: texts(xml) });
shot('46_shade_ready');
step('appop before', { v: sh(`adb shell appops get ${PKG} REQUEST_INSTALL_PACKAGES`).trim() });
let tp = tapUi(xml, /التحديث جاهز للتثبيت/);
const focus = () => sh('adb shell dumpsys window | grep mCurrentFocus').trim().slice(0, 160);
for (let y = 900; !tp && y <= 1900; y += 100) {
  sh(`adb shell input tap 540 ${y}`); await sleep(1800);
  const f = focus();
  if (/nstaller|nstall/i.test(f)) { tp = [540, y, 'coordinate']; break; }
  if (!/NotificationShade|StatusBar/i.test(f)) { sh('adb shell input keyevent KEYCODE_BACK'); await sleep(1200); await shade(); }
}
step('B tap ready notification', { tapped: tp });
await sleep(2500);
xml = ui();
step('after tap', { focus: focus(), texts: texts(xml) });
shot('47_after_tap');
let guard = 0;
while (guard++ < 3 && !hasText(xml, /text="Install"|text="INSTALL"|ok_button/)) {
  const s = tapUi(xml, /text="Settings"|text="SETTINGS"|Allow from this source|Allow app installs|android.widget.Switch/);
  step('permission prompt handling', { tapped: s, appop: sh(`adb shell appops get ${PKG} REQUEST_INSTALL_PACKAGES`).trim() });
  await sleep(2500); xml = ui();
  shot('48_perm_' + guard);
  if (!s) break;
  if (!hasText(xml, /text="Install"|text="INSTALL"|ok_button/) && /allow/i.test(sh(`adb shell appops get ${PKG} REQUEST_INSTALL_PACKAGES`))) { sh('adb shell input keyevent KEYCODE_BACK'); await sleep(2500); xml = ui(); }
}
step('installer screen', { focus: sh('adb shell dumpsys window | grep mCurrentFocus').trim().slice(0, 160), texts: texts(xml) });
shot('49_installer');
const inst = tapUi(xml, /text="Install"|text="INSTALL"|ok_button/);
step('tap Install in system dialog', { tapped: inst });
let v = ver(); for (let k = 0; k < 40 && v === res.steps[0].versionBefore; k++) { await sleep(2000); v = ver(); }
step('installed over old app', { versionBefore: res.steps[0].versionBefore, versionAfter: v });
shot('50_after_install');
sh(`adb shell monkey -p ${PKG} -c android.intent.category.LAUNCHER 1`); await sleep(12000);
try { ws.close(); } catch (e) {} await attach();
step('user data kept', { value: await ev("localStorage.getItem('r130test')") });
fs.writeFileSync('results.json', JSON.stringify(res, null, 1));
console.log('DONE');
ws.close();
