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
const clickJs = (js) => ev(js);
await sleep(1500);
step('state', { near: await ev('JSON.parse(localStorage.getItem(Object.keys(localStorage).find(k=>/zad|state/i.test(k))||"x")||"{}").nearOn'), keys: await ev('Object.keys(localStorage).join(",")') });
await ev(`(() => { const b = [...document.querySelectorAll('button,a,[role=tab]')].find(x => /الإعدادات/.test(x.innerText || '') && x.offsetParent); if (b) b.click(); return !!b; })()`);
await sleep(1500);
await sleep(800);
shot('60_settings_prompt');
await ev(`document.getElementById('alertPromptOk').click()`);
await sleep(500);
await ev(`document.querySelector('[data-sg-open="adhan"]').click()`);
await sleep(1200);
await ev(`document.getElementById('nearOn').click()`);
await sleep(400);
await ev(`(()=>{const e=document.getElementById('nearOn'); e.scrollIntoView({block:'center'}); return e.checked})()`);
await sleep(800);
step('toggles', { nearOn: await ev(`document.getElementById('nearOn').checked`), silent: await ev(`document.getElementById('alertSilent').checked`), preAnn: await ev(`document.getElementById('preAnnOn').checked`), promptHidden: await ev(`document.getElementById('alertPrompt').hidden`) });
shot('61_settings_near_on');
await sleep(3000);
fs.writeFileSync('res.json', JSON.stringify(res));
try { ws.close(); } catch (e) {}
