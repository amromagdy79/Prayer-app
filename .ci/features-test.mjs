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
await attach();
await ev(`document.getElementById('welcome').hidden=true;window.__showView('prayer')`);
await ev(`window.__errs=[];window.addEventListener('error',e=>window.__errs.push(String(e.message).slice(0,160)));window.addEventListener('unhandledrejection',e=>window.__errs.push('rej '+String(e.reason).slice(0,160)))`);
const goto = async (n) => { await ev(`window.__showView(${JSON.stringify(n)})`); for (let k = 0; k < 20; k++) { const ok = await ev(`(()=>{const v=document.getElementById('view-${n}');return !!v&&!v.hidden&&v.getBoundingClientRect().height>0})()`); if (ok) break; await sleep(250); } await sleep(1400); };
const tour = ['prayer','mushaf','adhkar','sira','lib','fajr','yomak','zm','athar','qibla','tasbeeh','settings','pod'];
for (const n of tour) { try { await goto(n); shot('tour_' + n); step('tour_' + n, await ev(`(()=>{const v=document.getElementById('view-${n}');return {exists:!!v,hidden:v?v.hidden:null,overflowX:document.documentElement.scrollWidth>innerWidth,len:v?v.innerText.length:0}})()`)); } catch (e) { step('tour_' + n, { error: String(e).slice(0, 200) }); } }
for (const n of ['zf-calendar','zf-fasting','zf-wird','zf-memorise','zf-mosques']) {
 await goto(n); shot('feature_'+n.replace('zf-',''));
 step(n,await ev(`(()=>{const r=document.getElementById('view-${n}');return {text:r.innerText,overflow:document.documentElement.scrollWidth>innerWidth}})()`));
}
/* r137: the five features live inside yomak and are gone from Home */
await goto('yomak'); await ev(`document.querySelector('#view-yomak .zfl-sec').scrollIntoView({block:'end'})`); await sleep(500); shot('r137_yomak');
step('r137_yomak_sec', await ev(`(()=>{const s=document.querySelector('#view-yomak .zfl-sec');return {sec:!!s,rows:s?s.querySelectorAll('.zfl-row').length:0,note:!!(s&&s.querySelector('.zfl-note')),links:document.querySelectorAll('#view-yomak .yomak-row.zfl-link').length,overflow:document.documentElement.scrollWidth>innerWidth}})()`));
const zfOrder = ['zf-calendar','zf-fasting','zf-wird','zf-memorise','zf-mosques'];
for (const t of zfOrder) {
  await goto('yomak');
  const ok = await ev(`(()=>{const rows=document.querySelectorAll('#view-yomak .zfl-sec .zfl-row');const i=${JSON.stringify(zfOrder)}.indexOf(${JSON.stringify(t)});if(!rows[i])return false;rows[i].click();return true})()`);
  await sleep(900);
  const vis = await ev(`(()=>{const v=document.getElementById('view-${t}');return !!v&&!v.hidden})()`);
  step('r137_nav_' + t, { tapped: ok, viewVisible: vis });
}
await goto('prayer'); await sleep(400); shot('r137_home');
step('r137_home_clean', await ev(`({zfHomeInDom: !!document.querySelector('.zf-home')})`));
await goto('zf-fasting');await ev(`const i=document.querySelector('[aria-label="عدد أيام القضاء"]');i.value='3';i.dispatchEvent(new Event('change'));[...document.querySelectorAll('#view-zf-fasting button')].find(b=>b.textContent.includes('صمت اليوم')).click();`);
step('qada',await ev(`JSON.parse(localStorage.getItem('zad-features-v1'))`));
await goto('zf-memorise');await ev(`[...document.querySelectorAll('#view-zf-memorise button')].find(b=>b.textContent.includes('حفظتها')).click()`);await sleep(800);shot('feature_memorised');
step('memorised',await ev(`JSON.parse(localStorage.getItem('zad-features-v1'))`));
await goto('prayer');await ev(`document.getElementById('snHomeCard').scrollIntoView()`);await sleep(500);shot('sn_home');
await goto('sunnah');shot('sn_1');
step('sn_state',await ev(`(()=>{const r=document.getElementById('view-sunnah');return {text:r.innerText.slice(0,500),rows:r.querySelectorAll('.sn-row').length,locked:r.querySelectorAll('.sn-row[disabled]').length,overflow:document.documentElement.scrollWidth>innerWidth}})()`));
await ev(`document.querySelector('#view-sunnah .sn-btn.p').click()`);await sleep(600);shot('sn_done');
step('sn_after',await ev(`JSON.parse(localStorage.getItem('zad-sunnah-v1'))`));
await ev(`window.scrollTo(0,document.body.scrollHeight)`);await sleep(500);shot('sn_bottom');
const T=["تحريم سب المسلم", "التصوير", "الحوقلة", "الدعاء للميت بعد دفنه", "رمي الجمار", "الحلم المفزع", "إذا عصفت الريح", "دخول القرية", "الركوع", "تشميت العاطس", "دعاء الكرب"];
step('hadith11',await ev(`(()=>{const H=(window.__ZAID_OLD||{}).hadith||[];const T=${JSON.stringify(T)};return T.map(t=>{const o=H.find(x=>x.t===t);return o?{t:t,heads:o.sections.map(s=>s.h),srcLen:o.src.length}:{t:t,missing:true}})})()`));
await goto('prayer');shot('feature_home');
/* r138: reminder TTL janitor (native auto-dismiss) */
step('r138_bridge', await ev(`(()=>{const AN=window.Capacitor&&window.Capacitor.Plugins&&window.Capacitor.Plugins.AdhanNotifier;return {hasArm:!!(AN&&AN.armReminderTtl)}})()`));
const TTLID = 424242;
await ev(`(async()=>{const N=window.Capacitor.Plugins.LocalNotifications;try{await N.requestPermissions()}catch(e){};await N.schedule({notifications:[{id:${TTLID},title:"ttl test",body:"x",schedule:{at:new Date(Date.now()+3000),allowWhileIdle:true}}]})})()`);
await sleep(7000);
const ttlPosted = sh(`adb shell dumpsys notification | grep -c "id=${TTLID}"; true`).trim();
await ev(`window.Capacitor.Plugins.AdhanNotifier.armReminderTtl({items:[{id:${TTLID},exp:Date.now()+15000}]})`);
await sleep(9000);
const ttlMid = sh(`adb shell dumpsys notification | grep -c "id=${TTLID}"; true`).trim();
await sleep(26000);
const ttlGone = sh(`adb shell dumpsys notification | grep -c "id=${TTLID}"; true`).trim();
step('r138_ttl', { posted: ttlPosted, after9s: ttlMid, after35s: ttlGone });
step('js_errors',await ev(`window.__errs`));
console.log('WIDGET_PROVIDERS '+sh('adb shell dumpsys appwidget').slice(0,12000));
fs.writeFileSync('features-results.json',JSON.stringify(res,null,2));ws.close();
