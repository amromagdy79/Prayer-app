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

await attach();
await ev("localStorage.setItem('r126test','keepme')");
step('start', { versionBefore: ver(), hook: await ev('typeof window.__zadUpdate'), methods: await ev("Object.keys((window.Capacitor&&Capacitor.Plugins&&Capacitor.Plugins.AdhanNotifier)||{}).filter(k=>/update|install|Install/i.test(k))") });
step('canInstall before', { r: await ev('Capacitor.Plugins.AdhanNotifier.canInstallApk().then(r=>JSON.stringify(r))') });
await ev("window.__zadUpdate.show('"+process.env.UPD_URL+"/app-debug.apk', 80000000)");
await sleep(600);
step('banner available', { b: await banner() });
shot('30_available');
step('tap download', { tapped: await tapSel('.upd-go') });
await sleep(1500);
step('second download call while busy', { r: await ev("Capacitor.Plugins.AdhanNotifier.downloadUpdate({url:'"+process.env.UPD_URL+"/app-debug.apk'}).then(()=>'resolved').catch(e=>String(e.message||e))") });
let shotMid = false; const samples = [];
const t0 = Date.now();
while (Date.now() - t0 < 120000) {
  const b = await banner(); if (b) samples.push(Math.round((Date.now() - t0) / 100) / 10 + 's ' + b.w);
  if (!shotMid && b && /\d+٪/.test(b.text)) { shotMid = true; shot('31_downloading'); }
  if (b && /جاهز/.test(b.text)) break; await sleep(500);
}
step('download progress samples', { n: samples.length, first: samples.slice(0, 3), mid: samples.slice(Math.floor(samples.length / 2), Math.floor(samples.length / 2) + 2), last: samples.slice(-2) });
step('banner ready', { b: await banner(), ready: await ev('Capacitor.Plugins.AdhanNotifier.updateReady().then(r=>JSON.stringify(r))') });
shot('32_ready');
step('tap install (permission off)', { tapped: await tapSel('.upd-go') });
await sleep(1200);
step('banner after tap', { b: await banner(), focus: sh('adb shell dumpsys window | grep mCurrentFocus').trim().slice(0, 140) });
shot('33_need_permission');
step('tap open settings', { tapped: await tapSel('.upd-go') });
await sleep(3000);
let xml = ui();
step('settings screen', { focus: sh('adb shell dumpsys window | grep mCurrentFocus').trim().slice(0, 160), texts: texts(xml) });
shot('34_settings');
const sw = tapUi(xml, /Allow from this source|Allow app installs|Install unknown apps/i) ; 
await sleep(1500);
step('toggle permission in settings', { tapped: sw, appop: sh(`adb shell appops get ${PKG} REQUEST_INSTALL_PACKAGES`).trim() });
if (!/allow/i.test(sh(`adb shell appops get ${PKG} REQUEST_INSTALL_PACKAGES`))) {
  const sw2 = tapUi(ui(), /android.widget.Switch/); await sleep(1500);
  step('toggle retry (switch node)', { tapped: sw2, appop: sh(`adb shell appops get ${PKG} REQUEST_INSTALL_PACKAGES`).trim() });
}
shot('35_after_toggle');
sh('adb shell input keyevent KEYCODE_BACK'); await sleep(2500);
const alive = sh(`adb shell pidof ${PKG}`).trim();
step('back to app', { processAlive: !!alive && !alive.startsWith('ERR'), focus: sh('adb shell dumpsys window | grep mCurrentFocus').trim().slice(0, 140) });
if (!alive || alive.startsWith('ERR')) { sh(`adb shell monkey -p ${PKG} -c android.intent.category.LAUNCHER 1`); await sleep(8000); }
else { sh(`adb shell monkey -p ${PKG} -c android.intent.category.LAUNCHER 1`); await sleep(2500); }
try { ws.close(); } catch (e) {} await attach();
const rb = await waitBanner(/جاهز|ثبّت/, 20000);
step('banner after returning', { b: rb, canInstall: await ev('Capacitor.Plugins.AdhanNotifier.canInstallApk().then(r=>JSON.stringify(r))') });
shot('36_back_ready');
if (!rb) { await ev("window.__zadUpdate.show('"+process.env.UPD_URL+"/app-debug.apk', 80000000)"); }
step('tap install now', { tapped: await tapSel('.upd-go') });
await sleep(3500);
xml = ui();
step('system installer', { focus: sh('adb shell dumpsys window | grep mCurrentFocus').trim().slice(0, 160), texts: texts(xml) });
shot('37_installer');
const inst = tapUi(xml, /text="Install"|text="INSTALL"|ok_button/);
step('tap Install in system dialog', { tapped: inst });
let v = ver(); for (let k = 0; k < 40 && v === res.steps[0].versionBefore; k++) { await sleep(2000); v = ver(); }
step('installed over old app', { versionBefore: res.steps[0].versionBefore, versionAfter: v });
shot('38_after_install');
sh(`adb shell monkey -p ${PKG} -c android.intent.category.LAUNCHER 1`); await sleep(12000);
try { ws.close(); } catch (e) {} await attach();
step('user data kept', { value: await ev("localStorage.getItem('r126test')") });
fs.writeFileSync('results.json', JSON.stringify(res, null, 1));
console.log('DONE');
ws.close();
