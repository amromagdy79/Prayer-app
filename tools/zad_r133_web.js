/* r133: widgets use existing app data and existing reviewed Quran/dhikr text. */
(function () {
  var last = '';
  function syncWidgets() {
    var AN = anPlugin(); if (!AN || !AN.widgetData) return;
    var now = new Date(), c = currentCity(), start = cairoDayStartUTC(now);
    var ps = prayerTimes(start, c.lat, c.lon, state.asr), fajr = '', mag = '';
    ps.forEach(function (p) { if (p.i === 'fajr') fajr = fmtHM(p.t); if (p.i === 'maghrib') mag = fmtHM(p.t); });
    var day = prayed[cairoDayKey(now)] || {}, count = 0, marks = [];
    PRAY_ORDER.forEach(function (k) { if (day[k]) count++; marks.push(PRAY_NAME[k] + (day[k] ? ' ✓' : ' ○')); });
    var pool = []; Object.keys(ADHKAR).forEach(function(k){ADHKAR[k].items.forEach(function(it){if(it.src && it.t.length<160 && !/خِلَاف|أَبُو دَاوُدَ$/.test(it.src))pool.push(it);});}); var idx = Math.floor(start / 86400000); var dk = pool[idx % pool.length];
    var text = '', sur = 112 + Math.floor(start / 86400000) % 3, verse = 1;
    MUSHAF_DATA.P.forEach(function (pg) { pg.forEach(function (ln) { if (ln[0] === sur && ln[1] === verse) text += (text ? ' ' : '') + ln[2]; }); });
    var obj = {widgetDate: new Intl.DateTimeFormat("en-CA",{year:"numeric",month:"2-digit",day:"2-digit",timeZone:ZTZ()}).format(now), widgetDhikr: dk ? dk.t : '', widgetDhikrSource: dk ? dk.src : '', widgetAyah: text, widgetAyahSource: 'سورة ' + MUSHAF_DATA.S[sur - 1].name + ' · الآية ١', widgetTracker: arNum(count) + ' من ٥\n' + marks.join(' · '), widgetFasting: 'الفجر ' + fajr + '\nالمغرب ' + mag};
    var sig = JSON.stringify(obj); if (sig === last) return; last = sig;
    AN.widgetData(obj).catch(function () { last = ''; });
  }
  setTimeout(syncWidgets, 2000);
  setInterval(syncWidgets, 60000);
  document.addEventListener('visibilitychange', function () { if (!document.hidden) syncWidgets(); });
  document.addEventListener('click', function () { setTimeout(syncWidgets, 200); });
})();
