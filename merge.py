import json, copy
D = json.load(open('data2.json')); S8 = json.load(open('/home/claude/work/sym/sec8.json'))
SRC_ALL = 'CoStar (STR) and Symphony media attribution'
for v, V in D['views'].items():
    s8 = copy.deepcopy(S8); secs = V['secs']
    secs[-1]['next'] = {'id': 'p-s8', 'tab': s8['tab'], 'bridge': s8['q']}; s8['next'] = None
    secs.append(s8)
    c = s8['feature'][0]
    V['mains']['p-s8'] = {'head': s8['head'], 'dek': s8['dek'], 'lede': s8['ans'], 'paras': [s8['nut'], secs[1]['ans']],
        'stats': [[x[2], f"{x[1]}, {x[0]}", x[4]] for x in s8['cards']], 'stat_calc': [], 'chart': {'title': c['title'], 'src': c['src'], 'rows': [[r['l'], r['v'], r['t'], r['hi']] for r in c['rows']]}, 'srcs': ['Symphony media attribution (Azira attribution feed), US, Dec 14, 2024–Sep 30, 2026']}
    items = V['ask']['items']
    items.insert(7, {'id': 'q9', 'topic': 'Marketing', 'q': s8['q'], 'a': s8['ans'], 'key': s8['hv'], 'key_l': s8['hl'], 'geo': [[x[0], x[2], x[1], x[4]] for x in s8['cards']],
        'viz': {'kind': 'bars', 'title': c['title'], 'rows': c['rows'][:6]}, 'how': 'Visits per 1,000 impressions = observed visits ÷ measurable impressions × 1,000.', 'caveat': ' '.join(s8['notes'][:2]), 'files': [], 'go': 'p-s8', 'links': []})
    V['ask']['order'] = ['Performance', 'Supply and value', 'Marketing', 'About the data']
    V['takeaways'].append(f"{s8['head']}. (Source: Symphony media attribution, Dec 2024–Sep 2026)")
D['sources'].append(['Symphony (Tourism Economics) media attribution', 'Azira attribution feed: measurable impressions, observed visits and visit rates for Visit Anaheim luxury campaigns by campaign and by vendor and media type, US audiences, exposures Dec 14, 2024–Sep 30, 2026.'])
D['register'].append(['Symphony (Tourism Economics)', 'Website and Media Attribution: Media Attribution (Tabular)', 'Dec 14, 2024–Sep 30, 2026', 'Read Nov. 24, 2026', 'Luxury marketing section', 'Totals checked against the dashboard summary; campaign rows overlap'])
D['DQ'].append('Symphony attribution counts a visitor once per campaign or vendor they were exposed to, so rows add to more than the total of 583,491 observed visits. Attribution covers Anaheim overall, not one submarket.')
D['schedule']['table']['rows'].append(['Symphony media attribution', 'On request', 'Exposures Dec 14, 2024–Sep 30, 2026'])
D['schedule']['planned']['rows'] = [['None listed', '—', '—']]
json.dump(D, open('data3.json', 'w'), ensure_ascii=False)
print('ok', [len(V['secs']) for V in D['views'].values()])
