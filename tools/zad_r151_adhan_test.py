import re, sys
p = sys.argv[1] if len(sys.argv) > 1 else "index.html"
s = open(p, encoding="utf-8").read()
n = 0

def rep(old, new, why, count=1):
    global s, n
    assert s.count(old) == count, "r151: %s -> found %d" % (why, s.count(old))
    s = s.replace(old, new)
    n += 1

_ANCHOR = ('      <button class="btn ghost" id="adhanNotifTest" type="button">\u062a\u062c\u0631\u0628\u0629 \u0625\u0634\u0639\u0627\u0631 \u0627\u0644\u0623\u0630\u0627\u0646</button>\n'
           '      <input id="adhanFile" type="file" accept="audio/*" multiple hidden>\n'
           '    </div>\n')

_NEW = (_ANCHOR +
        '    <div class="row" style="margin-top:10px;flex-wrap:wrap">\n'
        '      <select class="field" id="adhanScreenPick" aria-label="\u0627\u062e\u062a\u0631 \u0627\u0644\u0635\u0644\u0627\u0629 \u0644\u0634\u0627\u0634\u0629 \u0627\u0644\u0623\u0630\u0627\u0646" style="max-width:132px;font-weight:700">\n'
        '        <option value="\u0627\u0644\u0641\u062c\u0631">\u0627\u0644\u0641\u062c\u0631</option>\n'
        '        <option value="\u0627\u0644\u0638\u0647\u0631">\u0627\u0644\u0638\u0647\u0631</option>\n'
        '        <option value="\u0627\u0644\u0639\u0635\u0631">\u0627\u0644\u0639\u0635\u0631</option>\n'
        '        <option value="\u0627\u0644\u0645\u063a\u0631\u0628">\u0627\u0644\u0645\u063a\u0631\u0628</option>\n'
        '        <option value="\u0627\u0644\u0639\u0634\u0627\u0621">\u0627\u0644\u0639\u0634\u0627\u0621</option>\n'
        '      </select>\n'
        '      <button class="btn ghost" id="adhanScreenTest" type="button">\u062c\u0631\u0651\u0628 \u0634\u0627\u0634\u0629 \u0627\u0644\u0623\u0630\u0627\u0646</button>\n'
        '    </div>\n'
        '    <p class="muted" style="margin-top:8px">\u0627\u0644\u0632\u0631 \u062f\u0647 \u0628\u064a\u0641\u062a\u062d \u0634\u0627\u0634\u0629 \u0627\u0644\u0623\u0630\u0627\u0646 \u0628\u0627\u0644\u0638\u0628\u0637 \u0632\u064a \u0645\u0627 \u0628\u062a\u0641\u062a\u062d \u0648\u0642\u062a \u0627\u0644\u0623\u0630\u0627\u0646\u060c \u0645\u0646 \u063a\u064a\u0631 \u0645\u0627 \u062a\u0633\u062a\u0646\u0649 \u0623\u0630\u0627\u0646.</p>\n')
rep(_ANCHOR, _NEW, "adhan screen test row")

_JS = ('<script>\n'
       '/* r151: test the adhan screen on demand, exactly as a real adhan opens it */\n'
       '(function () {\n'
       '  var btn = document.getElementById("adhanScreenTest");\n'
       '  var pick = document.getElementById("adhanScreenPick");\n'
       '  if (!btn) return;\n'
       '  btn.addEventListener("click", function () {\n'
       '    var name = (pick && pick.value) || "\u0627\u0644\u0641\u062c\u0631";\n'
       '    try { if (typeof window.adhanScreenShow === "function") { window.adhanScreenShow(name, Date.now(), "test"); return; } } catch (e) {}\n'
       '    try { if (typeof window.zaidRoute === "function") window.zaidRoute("adhan:" + name); } catch (e) {}\n'
       '  });\n'
       '})();\n'
       '</script>\n')
m = re.search(r"</body>", s)
assert m, "r151: no </body>"
s = s[: m.start()] + _JS + s[m.start():]
n += 1

open(p, "w", encoding="utf-8").write(s)
print("r151: %d edits applied" % n)
