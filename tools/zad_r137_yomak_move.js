  /* r137: the five feature screens live inside «يومك في زاد المؤمن», not on Home. Screens, storage and back behaviour are unchanged. */
  var zfSub = { 'zf-calendar': 'تاريخ اليوم والمناسبات', 'zf-fasting': 'العد التنازلي وقضاء الأيام', 'zf-wird': 'هدف اليوم وتقدم الختمة', 'zf-memorise': 'راجع آية آية', 'zf-mosques': 'يفتح تطبيق الخرائط' };
  var zfIco = {
    'zf-calendar': '<svg viewBox="0 0 24 24"><rect x="4" y="5" width="16" height="15" rx="2.5"/><path d="M8 3v4M16 3v4M4 10h16"/><circle cx="12" cy="15" r="1.3"/></svg>',
    'zf-fasting': '<svg viewBox="0 0 24 24"><path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/></svg>',
    'zf-wird': '<svg viewBox="0 0 24 24"><path d="M12 6c-2-1.3-5-1.6-8-1v13c3-.6 6-.3 8 1 2-1.3 5-1.6 8-1V5c-3-.6-6-.3-8 1zM12 6v13"/></svg>',
    'zf-memorise': '<svg viewBox="0 0 24 24"><path d="M12 21v-9M12 12c0-4-3-6-7-6 0 4 3 6 7 6zM12 14c0-3 2.5-5 6-5 0 3-2.5 5-6 5z"/></svg>',
    'zf-mosques': '<svg viewBox="0 0 24 24"><path d="M5 20v-7a7 7 0 0 1 14 0v7M3 20h18M12 3v3M9 20v-4a3 3 0 0 1 6 0v4"/></svg>'
  };
  var yv = document.getElementById('view-yomak');
  var zsec = zfNode('section', 'card zfl-sec'); zsec.setAttribute('aria-label', 'تقويم وعبادات');
  var zh = zfNode('h2'); zh.textContent = 'تقويم وعبادات'; zsec.appendChild(zh);
  zfScreens.forEach(function (a) {
    var r = zfNode('button', 'zfl-row'); r.type = 'button';
    var ic = zfNode('span', 'zfl-ico'); ic.innerHTML = zfIco[a[0]] || ''; r.appendChild(ic);
    var tx = zfNode('span', 'zfl-txt'); var b1 = zfNode('b'); b1.textContent = a[1]; var s1 = zfNode('span'); s1.textContent = zfSub[a[0]] || ''; tx.appendChild(b1); tx.appendChild(s1); r.appendChild(tx);
    var ch = zfNode('span', 'zfl-chev'); ch.textContent = '\u2039'; ch.setAttribute('aria-hidden', 'true'); r.appendChild(ch);
    r.addEventListener('click', function () { showView(a[0]); });
    zsec.appendChild(r);
  });
  var zn = zfNode('p', 'zfl-note'); zn.textContent = 'الورد والصيام في القائمة فوق بيفتحوا شاشاتهم الجديدة لو ضغطت عليهم.'; zsec.appendChild(zn);
  yv.appendChild(zsec);
  [['yWird', 'zf-wird'], ['yFast', 'zf-fasting']].forEach(function (p) {
    var el = document.getElementById(p[0]); var row = el && el.closest('.yomak-row');
    if (row) { row.classList.add('zfl-link'); row.addEventListener('click', function () { showView(p[1]); }); }
  });
