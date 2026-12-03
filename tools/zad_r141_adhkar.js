#!/usr/bin/env node
// r141: every Quran quote inside the adhkar screens carries its surah and ayah numbers, and the
// numbers inside a source line are Arabic-Indic like the rest of the app.
// The 11 quotes that had no label at all were checked word for word against the app's own MUSHAF_DATA
// (6236 ayahs): the text and the ayah numbers were already correct, only the label was missing.
const fs = require('fs');
const p = process.argv[2] || 'index.html';
let s = fs.readFileSync(p, 'utf8');
const MARK = 'var ADHKAR = ';
const i = s.indexOf(MARK);
if (i < 0) throw new Error('ADHKAR not found');
const start = i + MARK.length;
let j = start, depth = 0, instr = false, esc = false;
for (; j < s.length; j++) {
  const ch = s[j];
  if (instr) { if (esc) esc = false; else if (ch === '\\') esc = true; else if (ch === '"') instr = false; continue; }
  if (ch === '"') instr = true;
  else if (ch === '{') depth++;
  else if (ch === '}') { depth--; if (depth === 0) { j++; break; } }
}
let lit = s.slice(start, j);
const PAIRS = [["اللَّهُ لَا إِلَٰهَ إِلَّا هُوَ الْحَيُّ الْقَيُّومُ ۚ لَا تَأْخُذُهُ سِنَةٌ وَلَا نَوْمٌ ۚ لَّهُ مَا فِي السَّمَاوَاتِ وَمَا فِي الْأَرْضِ ۗ مَن ذَا الَّذِي يَشْفَعُ عِندَهُ إِلَّا بِإِذْنِهِ ۚ يَعْلَمُ مَا بَيْنَ أَيْدِيهِمْ وَمَا خَلْفَهُمْ ۖ وَلَا يُحِيطُونَ بِشَيْءٍ مِّنْ عِلْمِهِ إِلَّا بِمَا شَاءَ ۚ وَسِعَ كُرْسِيُّهُ السَّمَاوَاتِ وَالْأَرْضَ ۖ وَلَا يَئُودُهُ حِفْظُهُمَا ۚ وَهُوَ الْعَلِيُّ الْعَظِيمُ", "الْبَقَرَةِ: 255"], ["قُلْ هُوَ اللَّهُ أَحَدٌ ۝ اللَّهُ الصَّمَدُ ۝ لَمْ يَلِدْ وَلَمْ يُولَدْ ۝ وَلَمْ يَكُن لَّهُ كُفُوًا أَحَدٌ", "الْإِخْلَاصِ: 1–4"], ["قُلْ أَعُوذُ بِرَبِّ الْفَلَقِ ۝ مِن شَرِّ مَا خَلَقَ ۝ وَمِن شَرِّ غَاسِقٍ إِذَا وَقَبَ ۝ وَمِن شَرِّ النَّفَّاثَاتِ فِي الْعُقَدِ ۝ وَمِن شَرِّ حَاسِدٍ إِذَا حَسَدَ", "الْفَلَقِ: 1–5"], ["قُلْ أَعُوذُ بِرَبِّ النَّاسِ ۝ مَلِكِ النَّاسِ ۝ إِلَٰهِ النَّاسِ ۝ مِن شَرِّ الْوَسْوَاسِ الْخَنَّاسِ ۝ الَّذِي يُوَسْوِسُ فِي صُدُورِ النَّاسِ ۝ مِنَ الْجِنَّةِ وَالنَّاسِ", "النَّاسِ: 1–6"], ["حَسْبِيَ اللَّهُ لَا إِلَٰهَ إِلَّا هُوَ، عَلَيْهِ تَوَكَّلْتُ، وَهُوَ رَبُّ الْعَرْشِ الْعَظِيمِ", "التَّوْبَةِ: 129"]];
let added = 0, skipped = 0;
for (const [text, label] of PAIRS) {
  const needle = 't: "' + text + '"';
  let out = '', from = 0, k;
  while ((k = lit.indexOf(needle, from)) >= 0) {
    const end = k + needle.length;
    const tail = lit.slice(end, end + 200);
    const close = tail.indexOf('}');
    const hasSrc = close >= 0 && tail.slice(0, close).indexOf('src:') >= 0;
    out += lit.slice(from, end);
    if (!hasSrc) { out += ', src: "' + label + '"'; added++; } else { skipped++; }
    from = end;
  }
  out += lit.slice(from);
  lit = out;
}
if (added !== 11) throw new Error('expected 11 unlabelled Quran quotes, labelled ' + added);
const AR = '٠١٢٣٤٥٦٧٨٩';
let digits = 0;
lit = lit.replace(/src: "([^"]*)"/g, function (m, body) {
  if (!/[0-9]/.test(body)) return m;
  digits++;
  return 'src: "' + body.replace(/[0-9]/g, function (d) { return AR.charAt(+d); }) + '"';
});
s = s.slice(0, start) + lit + s.slice(j);
fs.writeFileSync(p, s);
console.log('r141 adhkar: labelled', added, 'quotes (' + skipped + ' already labelled), arabic digits in', digits, 'source lines');
