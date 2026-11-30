/* r134 feature screens, reusing saved app data and unchanged Quran text. */
var ZF = {};
try { ZF = JSON.parse(localStorage.getItem('zad-features-v1') || '{}') || {}; } catch (e) {}
function zfSave() { localStorage.setItem('zad-features-v1', JSON.stringify(ZF)); }
function zfNode(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
function zfBtn(t, fn, cls) { var b = zfNode('button', cls || 'btn', t); b.type = 'button'; b.onclick = fn; return b; }
function zfCard(root, title) { var c = zfNode('section', 'zf-card'); if (title) c.appendChild(zfNode('h3', '', title)); root.appendChild(c); return c; }
function zfParts(d) {
 var p = new Intl.DateTimeFormat('en-u-ca-islamic-umalqura', {year:'numeric',month:'numeric',day:'numeric',timeZone:ZTZ()}).formatToParts(new Date(d.getTime() + state.hijriShift * 86400000));
 var o={}; p.forEach(function(x){if(x.type==='day'||x.type==='month'||x.type==='year')o[x.type]=+x.value;});return o;
}
function zfFuture(month, day) { var n = new Date(), out = null; for(var i=0;i<390;i++){var d=new Date(n.getTime()+i*86400000),p=zfParts(d);if(p.month===month&&p.day===day){out={date:d,days:i};break;}}return out; }
function zfRender(name) {
 var root=views[name]; if(!root)return;root.textContent='';
 var back=zfBtn('رجوع',function(){showView('prayer');},'btn ghost');root.appendChild(back);
 if(name==='zf-calendar') {
  var now=new Date(),p=zfParts(now),card=zfCard(root,'تقويم هجري');
  card.appendChild(zfNode('p','',new Intl.DateTimeFormat('ar-SA-u-ca-islamic-umalqura',{weekday:'long',day:'numeric',month:'long',year:'numeric',timeZone:ZTZ()}).format(new Date(now.getTime()+state.hijriShift*86400000))));
  card.appendChild(zfNode('p','muted',fmtDate.format(now)));
  var grid=zfNode('div','zf-calendar');['س','ح','ن','ث','ر','خ','ج'].forEach(function(t){grid.appendChild(zfNode('b','',t));});
  var start=new Date(now.getTime()-(p.day-1)*86400000),wk=new Intl.DateTimeFormat('en',{weekday:'short',timeZone:ZTZ()}).format(start),off=['Sat','Sun','Mon','Tue','Wed','Thu','Fri'].indexOf(wk);
  for(var z=0;z<off;z++)grid.appendChild(zfNode('span','',''));
  for(var j=1;j<=30;j++){var hp=zfParts(new Date(start.getTime()+(j-1)*86400000));if(hp.month!==p.month)break;grid.appendChild(zfNode('span',j===p.day?'today':(j>=13&&j<=15?'white-days':''),arNum(j)));}card.appendChild(grid);
  var cc=zfCard(root,'العد التنازلي');[['رمضان',9,1],['عيد الفطر',10,1],['يوم عرفة',12,9],['عاشوراء',1,10]].forEach(function(a){var f=zfFuture(a[1],a[2]);if(f)cc.appendChild(zfNode('p','zf-row',a[0]+' · '+arNum(f.days)+' يوم'));});
  root.appendChild(zfNode('p','muted','بحسب تقويم أم القرى وإزاحة التاريخ في إعداداتك. بداية الشهور تتبع الرؤية المحلية. الأيام المميزة: ١٣ و١٤ و١٥.'));
 } else if(name==='zf-fasting') {
  var f=zfFuture(9,1),top=zfCard(root,'رمضان والصيام');if(f)top.appendChild(zfNode('strong','zf-big','باقي على رمضان '+arNum(f.days)+' يوم'));
  top.appendChild(zfNode('p','muted','تقدير تقويمي، وتحديد بداية رمضان يتبع الرؤية المحلية.'));
  var q=zfCard(root,'قضاء رمضان');var total=zfNode('input','');total.type='number';total.min='0';total.max='365';total.value=String(ZF.qadaTotal||0);total.setAttribute('aria-label','عدد أيام القضاء');q.appendChild(zfNode('label','','عدد الأيام المطلوب قضاؤها'));q.appendChild(total);
  total.onchange=function(){ZF.qadaTotal=Math.max(0,Math.min(365,parseInt(total.value,10)||0));zfSave();zfRender(name);};
  var done=ZF.qadaDays||[],n=done.length;q.appendChild(zfNode('p','',arNum(n)+' من '+arNum(ZF.qadaTotal||0)+' · الباقي '+arNum(Math.max(0,(ZF.qadaTotal||0)-n))));
  var today=cairoDayKey(new Date());q.appendChild(zfBtn(done.indexOf(today)>=0?'إلغاء تسجيل قضاء اليوم':'صمت اليوم قضاءً +',function(){if(done.indexOf(today)<0&&done.length>=(ZF.qadaTotal||0)){alert('حدد عدد أيام القضاء أولًا، أو زوّده إن احتجت.');return;}ZF.qadaDays=done.indexOf(today)>=0?done.filter(function(d){return d!==today;}):done.concat([today]);zfSave();zfRender(name);}));
  if(n)q.appendChild(zfNode('p','muted','الأيام المسجلة: '+done.map(arNum).join('، ')));
  var tim=zfCard(root,'السحور والإفطار اليوم'),c=currentCity();prayerTimes(cairoDayStartUTC(new Date()),c.lat,c.lon,state.asr).forEach(function(p){if(p.i==='fajr'||p.i==='maghrib')tim.appendChild(zfNode('p','zf-row',(p.i==='fajr'?'ينتهي السحور عند الفجر: ':'الإفطار عند المغرب: ')+fmtHM(p.t)));});
  var vol=zfCard(root,'صيام التطوع');vol.appendChild(zfNode('p','','تسجيل الصيام موجود في بطاقة يومك، ويظل محفوظًا كما هو. لا تنبيهات جديدة.'));vol.appendChild(zfBtn('افتح يومك',function(){showView('yomak');}));
 } else if(name==='zf-wird') {
  var kh=khInfo(),n=wirdToday().length,goal=kh?kh.target:WD.goal,card=zfCard(root,'وردي من المصحف');
  card.appendChild(zfNode('p','',kh?'خطة ختمة في '+arNum(KH.plan)+' يوم':'هدف اليوم '+arNum(goal)+' صفحة'));
  var prog=zfNode('progress','');prog.max=goal;prog.value=n;card.appendChild(prog);
  card.appendChild(zfNode('p','',arNum(n)+' من '+arNum(goal)+' صفحة فتحتها اليوم'+(wirdConfirmed()?' · أكدت قراءتها ✓':' · لم تؤكد القراءة بعد')));
  card.appendChild(zfBtn('كمّل من صفحة '+arNum(MQ.p),function(){showView('mushaf');}));
  card.appendChild(zfBtn(wirdConfirmed()?'إلغاء تأكيد القراءة':'أتممت قراءة صفحات اليوم',function(){wirdConfirmToggle();zfRender(name);},'btn ghost'));
  var plan=zfCard(root,'خطة الختمة');plan.appendChild(zfNode('p','muted','تغيير الخطة وتأكيده من خيارات المصحف، مع حفظ أرشيف الخطة الحالية.'));plan.appendChild(zfBtn('خيارات الورد والختمة',function(){showView('mushaf');document.getElementById('mqMenuBtn').click();}));
  var streak=0;for(var i=0;i<370;i++){var dt=new Date(Date.now()-i*86400000),key=khKey(dt);if(KH.log[key]>0)streak++;else if(i>0)break;}zfCard(root,'أيام متواصلة').appendChild(zfNode('strong','zf-big',arNum(streak)));
  root.appendChild(zfNode('p','muted','فتح الصفحة وحده لا يثبت القراءة. تقدم الخطة لا يحتسب إلا بعد تأكيدك.'));
 } else if(name==='zf-memorise') { zfMemory(root); }
 else if(name==='zf-mosques') {
  var c=zfCard(root,'مساجد قريبة');c.appendChild(zfNode('p','','افتح تطبيق الخرائط للبحث عن المساجد القريبة منك.'));
  c.appendChild(zfBtn('افتح في الخرائط',function(){window.location.href='geo:0,0?q='+encodeURIComponent('مساجد قريبة');}));
  c.appendChild(zfNode('p','muted','النتائج والمسافات من تطبيق الخرائط. لا توجد قائمة أو خريطة وهمية، ولا إذن موقع جديد داخل زاد. قد يحتاج تطبيق الخرائط إلى الإنترنت والموقع.'));
 }
}
function zfMemory(root) {
 var data=window.MUSHAF_DATA||MUSHAF_DATA;var sur=ZF.memSur||112,vs=ZF.memVerse||1,level=ZF.memLevel||'half';
 var card=zfCard(root,'حفظ القرآن'),sel=zfNode('select','');sel.setAttribute('aria-label','السورة');data.S.forEach(function(s,i){var o=zfNode('option','',s.name);o.value=String(i+1);sel.appendChild(o);});sel.value=String(sur);card.appendChild(sel);
 sel.onchange=function(){ZF.memSur=+sel.value;ZF.memVerse=1;zfSave();zfRender('zf-memorise');};
 var line='';data.P.forEach(function(pg){pg.forEach(function(a){if(a[0]===sur&&a[1]===vs)line+=(line?' ':'')+a[2];});});
 card.appendChild(zfNode('p','muted','آية '+arNum(vs)+' من '+arNum(data.S[sur-1].count)));
 [['few','كلمات قليلة'],['half','نصف الآية'],['all','كل الآية']].forEach(function(a){card.appendChild(zfBtn(a[1],function(){ZF.memLevel=a[0];zfSave();zfRender('zf-memorise');},'btn ghost'));});
 var box=zfCard(root,''),words=line.split(/\s+/),hidden=[];box.classList.add('zf-verse');
 words.forEach(function(w,i){var hide=level==='all'||(level==='half'?i%2===1:i%4===2),b=zfBtn(w,function(){b.classList.remove('zf-hidden');b.setAttribute('aria-label',w);},'zf-word'+(hide?' zf-hidden':''));if(hide){hidden.push(b);b.setAttribute('aria-label','كلمة مخفية، اضغط لإظهارها');}box.appendChild(b);});
 box.appendChild(zfNode('p','muted','سورة '+data.S[sur-1].name+' · الآية '+arNum(vs)+' · نص المصحف كما هو'));
 root.appendChild(zfBtn('أظهر كلمة',function(){var b=hidden.shift();if(b)b.classList.remove('zf-hidden');}));
 root.appendChild(zfBtn('حفظتها ✓',function(){ZF.memDone=ZF.memDone||{};ZF.memDone[sur+':'+vs]=true;if(vs<data.S[sur-1].count)ZF.memVerse=vs+1;zfSave();zfRender('zf-memorise');}));
 root.appendChild(zfBtn('السابق',function(){ZF.memVerse=Math.max(1,vs-1);zfSave();zfRender('zf-memorise');},'btn ghost'));
 var done=Object.keys(ZF.memDone||{}).length;zfCard(root,'تقدم الحفظ').appendChild(zfNode('p','',arNum(done)+' آية علّمت أنك حفظتها. يمكنك الرجوع لأي آية ومراجعتها.'));
}
