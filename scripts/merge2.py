import json, copy
rows = json.load(open('/home/claude/work/out/costar_full_v3.json'))['rows']
D = json.load(open('data3.json'))
idx = {(r['submarket'], r['tier'], r['month']): r for r in rows}
MON = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
ml = lambda m: f"{MON[int(m[5:])-1]} {m[:4]}"
win = [m for m in sorted({r['month'] for r in rows}) if '2024-12' <= m <= '2026-09']
pm = lambda m: f"{int(m[:4])-1}{m[4:]}"
def agg(sub, tier, ms):
    rs = [idx[(sub, tier, m)] for m in ms]
    a = {k: sum(r[k] for r in rs) for k in ['revenue', 'demand', 'supply']}; a['demand'] = int(a['demand']); a['supply'] = int(a['supply'])
    a['adr'] = a['revenue']/a['demand']; a['occ'] = 100*a['demand']/a['supply']; a['revpar'] = a['revenue']/a['supply']; return a
L = agg('Disneyland', 'Luxury & Upper Upscale', win); LP = agg('Disneyland', 'Luxury & Upper Upscale', [pm(m) for m in win])
A = agg('Disneyland', 'All', win); AP = agg('Disneyland', 'All', [pm(m) for m in win])
IMP, VIS, HOTEL = 38888132, 583491, 14.6
hv = round(VIS*HOTEL/100)
g = lambda a, b, k: 100*(a[k]/b[k]-1)
sg = lambda v: ('+' if v > 0 else '−') + f"{abs(v):.1f}%"
usd2 = lambda v: f"${v:,.2f}"; money = lambda v: f"${v/1e9:.2f}B" if v >= 1e9 else f"${v/1e6:.1f}M"
SRC = 'CoStar (STR), Disneyland submarket; Symphony media attribution (Azira), US; Dec 2024–Sep 2026'
lux = [idx[('Disneyland', 'Luxury & Upper Upscale', m)] for m in win]
sec = dict(id='p-s9', tab='Marketing and hotels', q='How did luxury marketing line up with luxury hotel results over the same months?',
  period='Dec 2024–Sep 2026, each month vs. the same month a year earlier · ' + SRC, kind='News report', dateline='ANAHEIM, Calif. (Nov. 24, 2026):',
  head=f"Luxury hotel revenue per room {'up' if g(L, LP, 'revpar') > 0 else 'down'} {abs(g(L, LP, 'revpar')):.1f}% during luxury campaign months",
  dek=f"Over the same 22 months, luxury campaigns were followed by {VIS:,} observed visits.",
  ans=f"From Dec 2024 to Sep 2026, while luxury campaigns delivered {IMP:,} measurable impressions and {VIS:,} observed visits, luxury and upper upscale hotels in the Disneyland submarket earned {usd2(L['revpar'])} in revenue per available room, {sg(g(L, LP, 'revpar'))} vs. the same months a year earlier, and sold {L['demand']:,} room nights.",
  ans_src=SRC, hv=sg(g(L, LP, 'revpar')), hl='luxury revenue per room, same months as the campaigns',
  nut='Putting the two sources on the same months shows marketing reach and hotel results together. It does not show that the campaigns caused the hotel results.',
  cards=[['Luxury campaigns', 'Observed visits', f"{VIS:,}", f"{IMP:,} impressions", 'Symphony media attribution'],
         ['Luxury and upper upscale hotels', 'Revenue per available room', usd2(L['revpar']), f"{sg(g(L, LP, 'revpar'))} vs. same months a year earlier", 'CoStar (STR)'],
         ['Luxury and upper upscale hotels', 'Room nights sold', f"{L['demand']:,}", f"{sg(g(L, LP, 'demand'))} vs. same months a year earlier", 'CoStar (STR)'],
         ['Campaign visitors seen at a hotel', 'Estimated visitors', f"about {hv:,}", f"{HOTEL}% of {VIS:,} observed visits", 'Symphony media attribution (estimate)']],
  card_calc=['Reported', f"{money(L['revenue'])} ÷ {L['supply']:,} rooms available", 'Sum of 22 months', f"{VIS:,} × {HOTEL}%"],
  feature=[{'kind': 'line', 'title': 'Luxury revenue per available room during the campaign months', 'sub': 'Luxury and upper upscale, Disneyland submarket, Dec 2024–Sep 2026, with the same month a year earlier', 'x': [ml(m) for m in win], 'yfmt': {'pre': '$', 'dec': 0},
    'series': [{'name': 'Campaign months', 'v': [round(r['revpar'], 2) for r in lux], 'focal': True}, {'name': 'Year earlier', 'v': [round(idx[('Disneyland', 'Luxury & Upper Upscale', pm(m))]['revpar'], 2) for m in win]}], 'src': 'CoStar (STR)'}],
  more_charts=[{'kind': 'bars', 'title': 'Change vs. the same months a year earlier, Dec 2024–Sep 2026', 'sub': 'Disneyland submarket', 'rows': [
     {'l': 'Luxury: revenue per available room', 'v': round(g(L, LP, 'revpar'), 1), 't': sg(g(L, LP, 'revpar')), 'hi': True}, {'l': 'Luxury: average nightly rate', 'v': round(g(L, LP, 'adr'), 1), 't': sg(g(L, LP, 'adr')), 'hi': False},
     {'l': 'Luxury: room nights sold', 'v': round(g(L, LP, 'demand'), 1), 't': sg(g(L, LP, 'demand')), 'hi': False}, {'l': 'All hotels: revenue per available room', 'v': round(g(A, AP, 'revpar'), 1), 't': sg(g(A, AP, 'revpar')), 'hi': False},
     {'l': 'All hotels: room nights sold', 'v': round(g(A, AP, 'demand'), 1), 't': sg(g(A, AP, 'demand')), 'hi': False}], 'src': 'CoStar (STR)'}],
  tables=[{'title': 'Marketing and hotel results, same months', 'sub': 'Dec 2024–Sep 2026', 'cols': [['Measure', 0], ['Source', 0], ['Dec 2024–Sep 2026', 1], ['Same months a year earlier', 1], ['Change', 1]], 'rows': [
     ['Luxury campaign measurable impressions', 'Symphony', f"{IMP:,}", '—', '—'], ['Luxury campaign observed visits', 'Symphony', f"{VIS:,}", '—', '—'], ['Campaign visitors seen at a hotel (estimate)', 'Symphony', f"about {hv:,}", '—', '—'],
     ['Luxury hotels: revenue per available room', 'CoStar', usd2(L['revpar']), usd2(LP['revpar']), {'t': sg(g(L, LP, 'revpar')), 'd': 1 if g(L, LP, 'revpar') > 0 else -1}],
     ['Luxury hotels: average nightly rate', 'CoStar', usd2(L['adr']), usd2(LP['adr']), {'t': sg(g(L, LP, 'adr')), 'd': 1 if g(L, LP, 'adr') > 0 else -1}],
     ['Luxury hotels: occupancy', 'CoStar', f"{L['occ']:.1f}%", f"{LP['occ']:.1f}%", {'t': f"{'+' if L['occ'] > LP['occ'] else '−'}{abs(L['occ']-LP['occ']):.1f} points", 'd': 1 if L['occ'] > LP['occ'] else -1}],
     ['Luxury hotels: room nights sold', 'CoStar', f"{L['demand']:,}", f"{LP['demand']:,}", {'t': sg(g(L, LP, 'demand')), 'd': 1 if g(L, LP, 'demand') > 0 else -1}],
     ['Luxury hotels: room revenue', 'CoStar', money(L['revenue']), money(LP['revenue']), {'t': sg(g(L, LP, 'revenue')), 'd': 1 if g(L, LP, 'revenue') > 0 else -1}],
     ['All Disneyland-submarket hotels: revenue per available room', 'CoStar', usd2(A['revpar']), usd2(AP['revpar']), {'t': sg(g(A, AP, 'revpar')), 'd': 1 if g(A, AP, 'revpar') > 0 else -1}]], 'hi': 3, 'full': True, 'src': SRC, 'wide': True}],
  info=[], notes=['Both sources are lined up on the campaign window, Dec 2024–Sep 2026 (22 months); each hotel month is compared with the same month a year earlier.',
    'Symphony attribution has no monthly split in this view, so marketing appears as totals for the window.',
    f'Campaign visitors seen at a hotel is an estimate: {HOTEL}% of observed visits ({VIS:,}). It counts visitors, not room nights, and cannot be matched to CoStar room nights.',
    'This compares the two sources side by side; it does not show that the campaigns caused the hotel results.',
    'Luxury hotel figures are the Disneyland submarket only, because CoStar does not publish them for Anaheim.'],
  for_ocv={'enhance': [{'tag': 'Same months', 'text': f"Luxury room revenue was {money(L['revenue'])} in the campaign months, {sg(g(L, LP, 'revenue'))} vs. a year earlier.", 'src': 'CoStar (STR)'}],
           'need': [{'tag': 'Next step', 'text': 'A monthly attribution export would let BI line up campaign flights with hotel months.', 'src': 'Visit Anaheim BI'}]},
  cc=[{'type': 'Explanation', 'point': 'Side by side, not cause and effect.', 'solution': None, 'src': SRC}],
  calc_steps=[['Luxury revenue per available room', f"{money(L['revenue'])} ÷ {L['supply']:,}", usd2(L['revpar']), 'CoStar (STR)'], ['Campaign visitors seen at a hotel', f"{VIS:,} × {HOTEL}%", f"{hv:,}", 'Symphony (estimate)']],
  details=[{'k': 'When', 'fig': 'Dec 2024–Sep 2026', 'fig_l': '22 months', 'text': 'The window set in Symphony; CoStar months matched to it.', 'src': SRC}], next=None)
MKT_NOTE = {'dl': '', 'an': ' Luxury hotel figures here are for the Disneyland submarket, because CoStar does not publish them for Anaheim.', 'both': ' Luxury hotel figures cover the Disneyland submarket only.'}
mk_sent = f"Luxury campaigns delivered {IMP:,} measurable impressions and {VIS:,} observed visits to Anaheim from Dec 2024 to Sep 2026 (15.0 visits per 1,000 impressions)."
for v, V in D['views'].items():
    s9 = copy.deepcopy(sec); s9['ans'] += MKT_NOTE[v]
    secs = V['secs']; secs[-1]['next'] = {'id': 'p-s9', 'tab': s9['tab'], 'bridge': s9['q']}; secs.append(s9)
    c = s9['feature'][0]; sv = c['series'][0]['v']
    V['mains']['p-s9'] = {'head': s9['head'], 'dek': s9['dek'], 'lede': s9['ans'], 'paras': [s9['nut'], secs[0]['ans']], 'stats': [[x[2], f"{x[1]}, {x[0]}", x[4]] for x in s9['cards']], 'stat_calc': [],
        'chart': {'title': c['title'] + ', last six months', 'src': c['src'], 'rows': [[n, x, f"${x:,.0f}", i == 5] for i, (n, x) in enumerate(zip(c['x'][-6:], sv[-6:]))]}, 'srcs': [SRC]}
    for k, mn in V['mains'].items():   # every summary now also carries the marketing fact
        if k not in ('p-s8', 'p-s9') and mk_sent not in mn['paras'][-1]: mn['paras'][-1] = mn['paras'][-1] + ' ' + mk_sent
        if 'Symphony' not in ' '.join(mn['srcs']): mn['srcs'] = mn['srcs'] + ['Symphony media attribution (Azira), US, Dec 2024–Sep 2026']
    items = V['ask']['items']
    items.insert(8, {'id': 'q10', 'topic': 'Marketing', 'q': s9['q'], 'a': s9['ans'], 'key': s9['hv'], 'key_l': s9['hl'], 'geo': [[x[0], x[2], x[3], x[4]] for x in s9['cards']],
        'viz': {'kind': 'bars', 'title': s9['more_charts'][0]['title'], 'rows': s9['more_charts'][0]['rows']}, 'how': ' '.join(f"{r[0]}: {r[1]} = {r[2]}." for r in s9['calc_steps']), 'caveat': ' '.join(s9['notes'][2:4]), 'files': [], 'go': 'p-s9', 'links': []})
    V['ask']['core'] = ['q1', 'q2', 'q9', 'q10']
    V['takeaways'].append(f"{s9['head']}. (Sources: CoStar and Symphony, Dec 2024–Sep 2026)")
D['DQ'].append('Combined CoStar and Symphony figures use the campaign window, Dec 2024–Sep 2026; they sit side by side and do not show cause and effect.')
json.dump(D, open('data4.json', 'w'), ensure_ascii=False)
print(sec['head'], '|', len(sec['head'].split()), '|', sec['ans'])
print(L['revpar'], LP['revpar'], g(L, LP, 'revpar'), L['demand'], g(L, LP, 'demand'), A['revpar'], g(A, AP, 'revpar'), hv)
