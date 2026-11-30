from pathlib import Path
p=Path('index.html');s=p.read_text()
s=s.replace('</style>','\n'+Path('tools/zad_r134_features.css').read_text()+'\n</style>',1)
# Register screens in the existing navigation to retain Android/header back behavior.
mark='  window.__showView = function (n) { showView(n); };'
setup='''
  var zfScreens = [['zf-calendar','التقويم الهجري'],['zf-fasting','رمضان والصيام'],['zf-wird','وردي من المصحف'],['zf-memorise','حفظ القرآن'],['zf-mosques','مساجد قريبة']];
  var zfHome = zfNode('div','zf-home');
  zfScreens.forEach(function(a){
    var e=zfNode('section','zf-screen');e.id='view-'+a[0];e.hidden=true;
    views.prayer.parentNode.insertBefore(e,views.prayer.nextSibling);views[a[0]]=e;
    zfHome.appendChild(zfBtn(a[1],function(){showView(a[0]);}));
  });
  var zfAnchor=document.getElementById('mqHome');zfAnchor.parentNode.parentNode.insertBefore(zfHome,zfAnchor.parentNode);
'''
assert s.count(mark)==1;s=s.replace(mark,Path('tools/zad_r134_features.js').read_text()+'\n'+setup+'\n'+mark)
a='    document.getElementById("pageTitle").textContent = titles[name] || "";'
b='    zfScreens.forEach(function(a){ titles[a[0]]=a[1]; });\n'+a
assert s.count(a)==1;s=s.replace(a,b)
a='    if (name === "mushaf") { sizeTasbeeh(); renderMushaf(); }';assert s.count(a)==1;s=s.replace(a,'    if (name.indexOf("zf-")===0) zfRender(name);\n'+a)
s=s.replace('"ayah-marks-v1"];','"ayah-marks-v1", "zad-features-v1"];',1)
p.write_text(s)
print('r134 feature screens installed')
