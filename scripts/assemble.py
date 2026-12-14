import json
F='/root/.claude/projects/-home-claude/6d03da9e-b3ba-564a-a5a4-e848a5bf527c/tool-results/artifact-60c06d37-1793302227-a581.html'
L=open(F,encoding='utf-8').read().split('\n')
txt='\n'.join(L[2:]).replace('</body></html>','').rstrip()
D=json.load(open('data4.json'))
eng_start=txt.index('/* BI Pulse Dashboard Template, BI Pulse Dashboard layout (Oct. 29, 2026).')
eng_end=txt.index('</script>',eng_start)
ENGINE=open('engine.js').read().replace('__RAW__', open('raw_compact.json').read()).replace('__FIX__', open('fixed.json',encoding='utf-8').read().replace('<','\\u003c'))
txt=txt[:eng_start]+ENGINE+txt[eng_end:]
w_start=txt.index('/* BI Pulse Dashboard Template wiring (Oct. 29, 2026)')
w_end=txt.index('</script>',w_start)
txt=txt[:w_start]+open('wire.js').read()+txt[w_end:]
R=[("<title>BI Pulse Dashboard Template</title>","<title>Anaheim Luxury Hotel Performance</title>"),
("<h1>BI Pulse Dashboard Template</h1>","<h1>Anaheim Luxury Hotel Performance</h1>"),
("BI_Pulse_Dashboard","Anaheim_Luxury_Hotel_Performance"),
('<span class="badge">Prepared Oct. 29, 2026</span>','<span class="badge">Prepared Nov. 24, 2026</span>'),
("how Visit Anaheim BI checked it. Prepared Oct. 29, 2026.","how Visit Anaheim BI checked it. Prepared Nov. 24, 2026."),
("<div><dt>Calculations</dt><dd>Describe how each figure is calculated.</dd></div>",
 "<div><dt>Calculations</dt><dd>Twelve-month figures add up monthly room revenue, rooms sold and rooms available, then divide; they match CoStar's own 12-month figures. Year-to-date figures are CoStar's.</dd></div>"),
("<div><dt>Term</dt><dd>Plain-language definition.</dd></div>",
 "<div><dt>Average nightly rate (ADR)</dt><dd>Room revenue divided by rooms sold.</dd></div><div><dt>Occupancy</dt><dd>Rooms sold divided by rooms available.</dd></div><div><dt>Revenue per available room (RevPAR)</dt><dd>Room revenue divided by rooms available.</dd></div><div><dt>Luxury and upper upscale</dt><dd>CoStar (STR) hotel tiers; luxury is not published on its own in these submarkets.</dd></div><div><dt>Cap rate</dt><dd>CoStar's estimate of a hotel's yearly net operating income as a share of its value.</dd></div>"),
("async function buildPdf(ids, all) {\n  const full = b64Blob(ATTACH.pdf, 'application/pdf');",
 "async function buildPdf(ids, all) {\n  if (!ATTACH.pdf) throw Object.assign(new Error('nodeck'), {code:'nodeck'});\n  const full = b64Blob(ATTACH.pdf, 'application/pdf');"),
("  if (code==='declined') toast(`${what} cancelled.`);",
 "  if (code==='nodeck') toast('A full-report PDF or deck is not built for this edition. Choose Doc, Slides, Design (PDF) or Data instead.');\n  else if (code==='declined') toast(`${what} cancelled.`);"),
("const deck = b64Blob(ATTACH.deck,","if (!ATTACH.deck) throw Object.assign(new Error('nodeck'), {code:'nodeck'});\n        const deck = b64Blob(ATTACH.deck,"),
  ('<b>Pick a month, or year to date</b>','<b>Pick the months to show</b>'),
]
for a,b in R:
    n=txt.count(a); assert n>=1,(a[:60],n); txt=txt.replace(a,b)
txt=txt.replace('</style>','#p-s3 .art-nums .nums{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}@media (max-width:1000px){#p-s3 .art-nums .nums{grid-template-columns:repeat(2,minmax(0,1fr))}}#p-s5 .art-nums .nums{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px}@media (max-width:1000px){#p-s5 .art-nums .nums{grid-template-columns:repeat(2,minmax(0,1fr))}}@media (max-width:760px){#p-s3 .art-nums .nums{grid-template-columns:1fr}}</style>',1)
txt=txt.replace('The four core questions','The core questions')
open('index.html','w',encoding='utf-8').write(txt)
print(len(txt))
