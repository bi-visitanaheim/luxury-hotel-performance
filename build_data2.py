import json
rows = json.load(open('/home/claude/work/out/costar_full_v3.json'))['rows']
SRC_S = 'CoStar (STR), data through Oct. 2026'
SRC = 'CoStar (STR), Orange County CA market, Disneyland and Anaheim submarkets, data through Oct. 2026'
MON = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
Y = ['Nov 2023-Oct 2024', 'Nov 2024-Oct 2025', 'Nov 2025-Oct 2026']; YL = {y: y.replace('-', '–') for y in Y}
def ml(m): y, mo = m.split('-'); return f"{MON[int(mo)-1]} {y}"
def usd2(v): return f"${v:,.2f}"
def usd0(v): return f"${v:,.0f}"
def money(v): return f"${v/1e9:.2f}B" if abs(v) >= 1e9 else f"${v/1e6:.1f}M"
def sg(v): return '+' if v > 0 else ('−' if v < 0 else '')
def pct(v): return f"{sg(v)}{abs(v):.1f}%"
def pts(v): return f"{sg(v)}{abs(v):.1f} points"
def ch(v, k='pct'): return {'t': pct(v) if k == 'pct' else pts(v), 'd': 1 if v > 0 else (-1 if v < 0 else 0)} if v is not None else '—'
def word(v): return 'up' if v > 0 else 'down'
TIERS = ['All', 'Luxury & Upper Upscale', 'Upscale', 'Upscale & Upper Midscale', 'Upper Midscale']
TL = {'All': 'All hotels', 'Luxury & Upper Upscale': 'Luxury and upper upscale', 'Upscale': 'Upscale', 'Upscale & Upper Midscale': 'Upscale and upper midscale', 'Upper Midscale': 'Upper midscale'}
MK = {'dl': ['Disneyland'], 'an': ['Anaheim'], 'both': ['Anaheim', 'Disneyland']}
MKN = {'dl': 'Disneyland submarket', 'an': 'Anaheim submarket', 'both': 'Anaheim and Disneyland submarkets combined'}
MKS = {'dl': 'Disneyland', 'an': 'Anaheim', 'both': 'both submarkets'}
idx = {(r['submarket'], r['tier'], r['month']): r for r in rows}
monthsAll = sorted({r['month'] for r in rows})
# ---------- series builder: sum additive fields over the view's submarkets
ADD = ['revenue', 'demand', 'supply']
def mrow(v, tier, m):
    subs = MK[v]; rs = [idx.get((s, tier, m)) for s in subs]
    if any(r is None for r in rs): return None
    o = {'month': m}
    perf = all(r['revenue'] is not None for r in rs)
    if perf:
        for f in ADD: o[f] = sum(r[f] for r in rs)
        o['adr'] = o['revenue']/o['demand']; o['occ'] = 100*o['demand']/o['supply']; o['revpar'] = o['revenue']/o['supply']
    o['perf'] = perf
    for f in ['hotels', 'rooms', 'rooms_uc', 'rooms_opened_12mo', 'sales_volume_12mo', 'transactions_12mo', 'asset_value']:
        vals = [r[f] for r in rs]
        o[f] = None if all(x is None for x in vals) else sum(x or 0 for x in vals)
    if len(subs) == 1:
        o['sale_price_room'] = rs[0]['sale_price_room']; o['cap_rate'] = rs[0]['cap_rate']; o['price_derived'] = False
    else:
        o['sale_price_room'] = (o['asset_value']/o['rooms']) if o['asset_value'] and o['rooms'] else None; o['cap_rate'] = None; o['price_derived'] = True
    return o
def series(v, tier): return {m: mrow(v, tier, m) for m in monthsAll}
def prior(m): y, mo = m.split('-'); return f"{int(y)-1}-{mo}"
def agg(sr, ms):
    rs = [sr[m] for m in ms]
    if any(r is None or not r['perf'] for r in rs): return None
    a = {f: sum(r[f] for r in rs) for f in ADD}
    a['adr'] = a['revenue']/a['demand']; a['occ'] = 100*a['demand']/a['supply']; a['revpar'] = a['revenue']/a['supply']; return a
def ywin(y):
    s, e = {'Nov 2023-Oct 2024': ('2023-11', '2024-10'), 'Nov 2024-Oct 2025': ('2024-11', '2025-10'), 'Nov 2025-Oct 2026': ('2025-11', '2026-10')}[y]
    return [m for m in monthsAll if s <= m <= e]
YTD26 = [f"2026-{i:02d}" for i in range(1, 11)]; YTD25 = [f"2025-{i:02d}" for i in range(1, 11)]
def growth(a, b): return None if a is None or b is None else {'revpar': 100*(a['revpar']/b['revpar']-1), 'adr': 100*(a['adr']/b['adr']-1), 'occ': a['occ']-b['occ'], 'rev': 100*(a['revenue']/b['revenue']-1), 'dem': 100*(a['demand']/b['demand']-1)}
M24 = [m for m in monthsAll if '2024-11' <= m <= '2026-10']
# check: single-market YTD equals CoStar's
for s in ['Disneyland', 'Anaheim']:
    sr = series('dl' if s == 'Disneyland' else 'an', 'All'); a = agg(sr, YTD26); assert abs(a['revpar'] - idx[(s, 'All', '2026-10')]['ytd_revpar']) < 0.02, s

def build_view(v):
    S = {t: series(v, t) for t in TIERS}
    A = {t: {y: agg(S[t], ywin(y)) for y in Y} for t in TIERS}
    G = {t: {y: growth(A[t][y], A[t][Y[i-1]]) if i else None for i, y in enumerate(Y)} for t in TIERS}
    YT = {t: (agg(S[t], YTD26), agg(S[t], YTD25)) for t in TIERS}
    perfT = [t for t in TIERS if A[t][Y[2]]]
    O = {t: S[t]['2026-10'] for t in TIERS}
    mk, mks = MKN[v], MKS[v]
    dl = f"ANAHEIM, Calif. (Nov. 24, 2026):"
    note_combo = ['Combined figures add room revenue, rooms sold and rooms available across both submarkets, then divide.'] if v == 'both' else []
    secs = []
    # ---- 1. market overview
    a2, a1 = A['All'][Y[2]], A['All'][Y[1]]; g2, g1 = G['All'][Y[2]], G['All'][Y[1]]
    sr = S['All']
    def line(field, title, yfmt, scale=1):
        return {'kind': 'line', 'title': title, 'sub': f"All hotels, {mk}, Nov 2024–Oct 2026, with the same month a year earlier", 'x': [ml(m) for m in M24], 'yfmt': yfmt,
                'series': [{'name': 'This year', 'v': [round(sr[m][field]*scale, 2) for m in M24], 'focal': True}, {'name': 'Year earlier', 'v': [round(sr[prior(m)][field]*scale, 2) for m in M24]}], 'src': SRC_S}
    tab1 = {'dl': 'Disneyland submarket', 'an': 'Anaheim submarket', 'both': 'Both submarkets'}[v]
    hp = {'dl': 'Disneyland submarket', 'an': 'Anaheim submarket', 'both': 'Combined'}[v]
    secs.append(dict(id='p-s1', tab=tab1, q=f"How are hotels in the {mk} performing?" if v != 'both' else 'How are hotels in the Anaheim and Disneyland submarkets performing together?',
      period=f"Nov 2025–Oct 2026 vs. Nov 2024–Oct 2025 · {SRC_S}", kind='News report', dateline=dl,
      head=f"{hp} hotel revenue per room {word(g2['revpar'])} {abs(g2['revpar']):.1f}% in latest year",
      dek=f"Average nightly rate {pct(g2['adr'])} and occupancy {pts(g2['occ'])} from Nov 2025 to Oct 2026.",
      ans=f"All hotels in the {mk} earned {usd2(a2['revpar'])} in revenue per available room from Nov 2025 to Oct 2026, {word(g2['revpar'])} {abs(g2['revpar']):.1f}% from {usd2(a1['revpar'])} the year before, on an average nightly rate of {usd2(a2['adr'])} and occupancy of {a2['occ']:.1f}%.",
      ans_src=SRC, hv=pct(g2['revpar']), hl='revenue per available room vs. last year',
      nut=f"This is the broad view of the {mk}; every tier in later sections is part of it.",
      cards=[['All hotels', 'Average nightly rate', usd2(a2['adr']), f"{pct(g2['adr'])} vs. {usd2(a1['adr'])} last year", SRC_S],
             ['All hotels', 'Occupancy', f"{a2['occ']:.1f}%", f"{pts(g2['occ'])} vs. {a1['occ']:.1f}% last year", SRC_S],
             ['All hotels', 'Revenue per available room', usd2(a2['revpar']), f"{pct(g2['revpar'])} vs. {usd2(a1['revpar'])} last year", SRC_S],
             ['All hotels', 'Room revenue', money(a2['revenue']), f"{pct(g2['rev'])} vs. {money(a1['revenue'])} last year", SRC_S],
             ['All hotels', 'Rooms sold', f"{a2['demand']:,}", f"{pct(g2['dem'])} vs. {a1['demand']:,} last year", SRC_S]],
      card_calc=[f"{money(a2['revenue'])} ÷ {a2['demand']:,} rooms sold", f"{a2['demand']:,} rooms sold ÷ {a2['supply']:,} rooms available", f"{money(a2['revenue'])} ÷ {a2['supply']:,} rooms available", 'Sum of 12 months', 'Sum of 12 months'],
      feature=[line('revpar', 'Revenue per available room by month', {'pre': '$', 'dec': 0})],
      more_charts=[line('adr', 'Average nightly rate by month', {'pre': '$', 'dec': 0}), line('occ', 'Occupancy by month', {'suf': '%', 'dec': 1}),
                   line('revenue', 'Room revenue by month ($ millions)', {'pre': '$', 'suf': 'M', 'dec': 0}, 1e-6), line('demand', 'Rooms sold by month (thousands)', {'suf': 'K', 'dec': 0}, 1e-3)],
      tables=[{'title': f"All hotels by month, {mk}", 'sub': 'Nov 2024–Oct 2026', 'cols': [['Month', 0], ['Average nightly rate', 1], ['Occupancy', 1], ['Revenue per available room', 1], ['Change vs. last year', 1], ['Room revenue', 1], ['Rooms sold', 1]],
        'rows': [[ml(m), usd2(sr[m]['adr']), f"{sr[m]['occ']:.1f}%", usd2(sr[m]['revpar']), ch(100*(sr[m]['revpar']/sr[prior(m)]['revpar']-1)), money(sr[m]['revenue']), f"{sr[m]['demand']:,}"] for m in reversed(M24)], 'hi': 0, 'full': False, 'src': SRC_S, 'wide': True},
        {'title': '12-month totals', 'sub': f"All hotels, {mk}", 'cols': [['12-month period', 0], ['Average nightly rate', 1], ['Occupancy', 1], ['Revenue per available room', 1], ['Change vs. last year', 1], ['Room revenue', 1], ['Rooms sold', 1]],
        'rows': [[YL[y], usd2(A['All'][y]['adr']), f"{A['All'][y]['occ']:.1f}%", usd2(A['All'][y]['revpar']), ch(G['All'][y]['revpar']) if G['All'][y] else '—', money(A['All'][y]['revenue']), f"{A['All'][y]['demand']:,}"] for y in Y], 'hi': 2, 'full': True, 'src': SRC_S}],
      info=[], notes=['Twelve-month figures add up monthly room revenue, rooms sold and rooms available, then divide; for each single submarket they match CoStar\'s own 12-month figures.'] + note_combo,
      for_ocv={'enhance': [{'tag': 'Growth', 'text': f"Revenue per available room {pct(g2['revpar'])} after {pct(g1['revpar'])} the year before.", 'src': SRC_S}],
               'need': [{'tag': 'Watch', 'text': f"October 2026 revenue per available room was {pct(100*(sr['2026-10']['revpar']/sr['2025-10']['revpar']-1))} vs. October 2025.", 'src': SRC_S}]},
      cc=[{'type': 'Growth', 'point': f"Latest year {pct(g2['revpar'])}; prior year {pct(g1['revpar'])}.", 'solution': None, 'src': SRC_S}],
      calc_steps=[['Room revenue', 'Sum of 12 months', money(a2['revenue']), SRC_S], ['Rooms available', 'Sum of 12 months', f"{a2['supply']:,}", SRC_S], ['Revenue per available room', f"{money(a2['revenue'])} ÷ {a2['supply']:,}", usd2(a2['revpar']), SRC_S], ['Change vs. last year', f"{usd2(a2['revpar'])} ÷ {usd2(a1['revpar'])} − 1", pct(g2['revpar']), SRC_S]],
      details=[{'k': 'Who', 'fig': f"{int(O['All']['hotels'])} hotels", 'fig_l': f"{int(O['All']['rooms']):,} rooms", 'text': f"All hotels CoStar tracks in the {mk}.", 'src': SRC_S}, {'k': 'When', 'fig': 'Nov 2024–Oct 2026', 'fig_l': 'two 12-month periods', 'text': 'Each period ends in October, the latest month CoStar has processed.', 'src': SRC_S}],
      _g=g2['revpar'], _auto=True))
    # ---- 2. luxury
    L = 'Luxury & Upper Upscale'
    if v == 'an':
        secs.append(dict(id='p-s2', tab='Luxury hotels', q='How did luxury hotels in the Anaheim submarket perform?', period=f"Nov 2024–Oct 2026 · {SRC_S}", kind='News report', dateline=dl,
          head='Luxury hotel performance is not published for the Anaheim submarket', dek=f"CoStar lists {int(O[L]['hotels'])} upper upscale hotels ({int(O[L]['rooms']):,} rooms) here but does not publish their results.",
          ans=f"CoStar does not publish luxury or upper upscale performance for the Anaheim submarket because too few hotels report. It lists {int(O[L]['hotels'])} upper upscale hotels with {int(O[L]['rooms']):,} rooms. Upscale is the top tier with published results; see Tier comparison.",
          ans_src=SRC, hv='Not published', hl='luxury performance, Anaheim submarket', nut='Switch Submarket to Disneyland submarket or Both submarkets combined to see the luxury view CoStar does publish.',
          cards=[[TL[L], 'Hotels', f"{int(O[L]['hotels'])}", 'As of Oct. 2026', SRC_S], [TL[L], 'Rooms', f"{int(O[L]['rooms']):,}", 'As of Oct. 2026', SRC_S], [TL[L], 'Revenue per available room', '—', 'Not published by CoStar', SRC_S]],
          card_calc=[], feature=[], more_charts=[], tables=[{'title': 'Luxury and upper upscale, Anaheim submarket', 'sub': 'As of Oct. 2026', 'cols': [['Measure', 0], ['Value', 1]], 'rows': [['Hotels', f"{int(O[L]['hotels'])}"], ['Rooms', f"{int(O[L]['rooms']):,}"], ['Revenue per available room', 'Not published']], 'hi': -1, 'full': True, 'src': SRC_S}],
          info=[], notes=['CoStar suppresses performance when too few hotels report.'], for_ocv=None, cc=None, calc_steps=None, details=[], _g=-999, _auto=False))
    else:
        ls = S[L]; la2, la1 = A[L][Y[2]], A[L][Y[1]]; lg2, lg1 = G[L][Y[2]], G[L][Y[1]]
        extra = ' Luxury figures cover the Disneyland submarket only, because CoStar does not publish them for Anaheim.' if v == 'both' else ''
        if v == 'both':  # combined luxury performance = Disneyland only
            ls = series('dl', L); la2, la1 = agg(ls, ywin(Y[2])), agg(ls, ywin(Y[1])); lg2, lg1 = growth(la2, la1), growth(la1, agg(ls, ywin(Y[0])))
        secs.append(dict(id='p-s2', tab='Luxury hotels', q='How did luxury hotels perform over the past two years?', period=f"Nov 2024–Oct 2026 · {SRC_S}" + (' · Disneyland submarket only' if v == 'both' else ''), kind='News report', dateline=dl,
          head=f"Luxury hotel revenue per room {'rises' if lg2['revpar'] > 0 else 'falls'} {abs(lg2['revpar']):.1f}% in latest year",
          dek=f"Nightly rates and occupancy both grew from Nov 2025 to Oct 2026, after a {abs(lg1['revpar']):.1f}% dip the year before.",
          ans=f"Luxury and upper upscale hotels in the Disneyland submarket earned {usd2(la2['revpar'])} in revenue per available room from Nov 2025 to Oct 2026, {word(lg2['revpar'])} {abs(lg2['revpar']):.1f}% from {usd2(la1['revpar'])} the year before.{extra}",
          ans_src=SRC, hv=pct(lg2['revpar']), hl='luxury revenue per available room vs. last year',
          nut='Luxury and upper upscale combined is the closest view of luxury hotels that CoStar publishes for this area.',
          cards=[[TL[L], 'Average nightly rate', usd2(la2['adr']), f"{pct(lg2['adr'])} vs. {usd2(la1['adr'])} last year", SRC_S], [TL[L], 'Occupancy', f"{la2['occ']:.1f}%", f"{pts(lg2['occ'])} vs. {la1['occ']:.1f}% last year", SRC_S],
                 [TL[L], 'Revenue per available room', usd2(la2['revpar']), f"{pct(lg2['revpar'])} vs. {usd2(la1['revpar'])} last year", SRC_S], [TL[L], 'Room revenue', money(la2['revenue']), f"{pct(lg2['rev'])} vs. last year", SRC_S], [TL[L], 'Rooms sold', f"{la2['demand']:,}", f"{pct(lg2['dem'])} vs. last year", SRC_S]],
          card_calc=[],
          feature=[{'kind': 'line', 'title': 'Luxury revenue per available room by month', 'sub': 'Luxury and upper upscale, Disneyland submarket, with the same month a year earlier', 'x': [ml(m) for m in M24], 'yfmt': {'pre': '$', 'dec': 0},
                    'series': [{'name': 'This year', 'v': [round(ls[m]['revpar'], 2) for m in M24], 'focal': True}, {'name': 'Year earlier', 'v': [round(ls[prior(m)]['revpar'], 2) for m in M24]}], 'src': SRC_S}],
          more_charts=[{'kind': 'line', 'title': 'Luxury average nightly rate by month', 'sub': 'Disneyland submarket', 'x': [ml(m) for m in M24], 'yfmt': {'pre': '$', 'dec': 0}, 'series': [{'name': 'This year', 'v': [round(ls[m]['adr'], 2) for m in M24], 'focal': True}, {'name': 'Year earlier', 'v': [round(ls[prior(m)]['adr'], 2) for m in M24]}], 'src': SRC_S},
                       {'kind': 'line', 'title': 'Luxury occupancy by month', 'sub': 'Disneyland submarket', 'x': [ml(m) for m in M24], 'yfmt': {'suf': '%', 'dec': 1}, 'series': [{'name': 'This year', 'v': [round(ls[m]['occ'], 1) for m in M24], 'focal': True}, {'name': 'Year earlier', 'v': [round(ls[prior(m)]['occ'], 1) for m in M24]}], 'src': SRC_S}],
          tables=[{'title': 'Luxury and upper upscale by month', 'sub': 'Disneyland submarket, Nov 2024–Oct 2026', 'cols': [['Month', 0], ['Average nightly rate', 1], ['Occupancy', 1], ['Revenue per available room', 1], ['Change vs. last year', 1], ['Room revenue', 1], ['Rooms sold', 1]],
            'rows': [[ml(m), usd2(ls[m]['adr']), f"{ls[m]['occ']:.1f}%", usd2(ls[m]['revpar']), ch(100*(ls[m]['revpar']/ls[prior(m)]['revpar']-1)), money(ls[m]['revenue']), f"{ls[m]['demand']:,}"] for m in reversed(M24)], 'hi': 0, 'full': False, 'src': SRC_S, 'wide': True}],
          info=[], notes=['CoStar does not publish luxury hotels on their own in either market, so luxury is shown combined with upper upscale.', 'Disneyland-submarket upper upscale on its own is left out so the suppressed luxury tier cannot be worked out by subtraction.'],
          for_ocv={'enhance': [{'tag': 'Rate and demand', 'text': f"Average nightly rate {pct(lg2['adr'])} and occupancy {pts(lg2['occ'])}.", 'src': SRC_S}], 'need': [{'tag': 'Watch', 'text': f"October 2026 was {pct(100*(ls['2026-10']['revpar']/ls['2025-10']['revpar']-1))} vs. October 2025.", 'src': SRC_S}]},
          cc=[{'type': 'Growth', 'point': f"Latest year {pct(lg2['revpar'])} after {pct(lg1['revpar'])}.", 'solution': None, 'src': SRC_S}],
          calc_steps=[['Revenue per available room', f"{money(la2['revenue'])} ÷ {la2['supply']:,}", usd2(la2['revpar']), SRC_S]],
          details=[{'k': 'Who', 'fig': f"{int(idx[('Disneyland', L, '2026-10')]['hotels'])} hotels", 'fig_l': 'Disneyland submarket', 'text': 'Luxury and upper upscale hotels in CoStar\'s Disneyland submarket.', 'src': SRC_S}],
          _g=lg2['revpar'], _auto=True))
    # ---- 3. 2026 so far
    yrows = []
    for t in perfT:
        c, p = YT[t]
        if c and p: yrows.append((t, c, p, growth(c, p)))
    ya = next(x for x in yrows if x[0] == 'All')
    srA = S['All']
    secs.append(dict(id='p-s3', tab='2026 so far', q=f"How is 2026 going so far in the {mk}?" if v != 'both' else 'How is 2026 going so far across both submarkets?',
      period=f"Jan–Oct 2026 vs. Jan–Oct 2025 · {SRC_S}", kind='News report', dateline=dl,
      head=f"{hp} hotel revenue per room {word(ya[3]['revpar'])} {abs(ya[3]['revpar']):.1f}% through October",
      dek=f"October 2026 on its own was {pct(100*(srA['2026-10']['revpar']/srA['2025-10']['revpar']-1))} vs. October 2025.",
      ans=f"From January to October 2026, all hotels in the {mk} earned {usd2(ya[1]['revpar'])} in revenue per available room, {word(ya[3]['revpar'])} {abs(ya[3]['revpar']):.1f}% from the same months of 2025, with average nightly rate {pct(ya[3]['adr'])} and occupancy {pts(ya[3]['occ'])}.",
      ans_src=SRC, hv=pct(ya[3]['revpar']), hl='year-to-date revenue per available room',
      nut='The calendar-year view shows how much of the 12-month change came in 2026 and how recent months are trending.',
      cards=[['Jan–Oct 2026', 'Revenue per available room', usd2(ya[1]['revpar']), f"{pct(ya[3]['revpar'])} vs. Jan–Oct 2025", SRC_S], ['Jan–Oct 2026', 'Average nightly rate', usd2(ya[1]['adr']), f"{pct(ya[3]['adr'])} vs. Jan–Oct 2025", SRC_S], ['Jan–Oct 2026', 'Occupancy', f"{ya[1]['occ']:.1f}%", f"{pts(ya[3]['occ'])} vs. Jan–Oct 2025", SRC_S]],
      card_calc=[], feature=[{'kind': 'bars', 'title': 'Change in revenue per available room by month, 2026', 'sub': f"All hotels, {mk}, vs. the same month in 2025",
        'rows': [{'l': ml(m), 'v': round(100*(srA[m]['revpar']/srA[prior(m)]['revpar']-1), 1), 't': pct(100*(srA[m]['revpar']/srA[prior(m)]['revpar']-1)), 'hi': m == '2026-10'} for m in YTD26], 'src': SRC_S}],
      more_charts=[{'kind': 'bars', 'title': 'Year-to-date revenue per available room by tier', 'sub': f"Jan–Oct 2026, {mk}", 'rows': sorted([{'l': TL[t], 'v': round(c['revpar'], 2), 't': usd2(c['revpar']), 'hi': t == 'All'} for t, c, p, g in yrows], key=lambda x: -x['v']), 'src': SRC_S}],
      tables=[{'title': 'Year to date by tier', 'sub': f"Jan–Oct 2026 vs. Jan–Oct 2025, {mk}", 'cols': [['Tier', 0], ['Revenue per available room', 1], ['Change', 1], ['Average nightly rate', 1], ['Change', 1], ['Occupancy', 1], ['Change', 1]],
        'rows': [[TL[t], usd2(c['revpar']), ch(g['revpar']), usd2(c['adr']), ch(g['adr']), f"{c['occ']:.1f}%", ch(g['occ'], 'pts')] for t, c, p, g in yrows], 'hi': 0, 'full': True, 'src': SRC_S, 'wide': True}],
      info=[], notes=['Year-to-date figures add up January to October; for each single submarket they match CoStar\'s own year-to-date figures.'] + note_combo + (['Luxury and upper upscale is not included here because the Anaheim submarket does not publish it.'] if v != 'dl' else []),
      for_ocv={'enhance': [{'tag': 'Momentum', 'text': f"{sum(1 for m in YTD26 if srA[m]['revpar'] > srA[prior(m)]['revpar'])} of 10 months in 2026 beat the same month of 2025.", 'src': SRC_S}], 'need': [{'tag': 'Watch', 'text': 'November and December will show whether October\'s pace continues.', 'src': SRC_S}]},
      cc=None, calc_steps=[['Year-to-date revenue per available room', 'Room revenue ÷ rooms available, Jan–Oct', usd2(ya[1]['revpar']), SRC_S]], details=[], _g=ya[3]['revpar'], _auto=True))
    # ---- 4. tier comparison
    tiers = sorted(perfT, key=lambda t: -A[t][Y[2]]['revpar'])
    top = tiers[0]
    secs.append(dict(id='p-s4', tab='Tier comparison', q=f"How do hotel tiers compare in the {mk}?" if v != 'both' else 'How do hotel tiers compare across both submarkets?',
      period=f"Nov 2025–Oct 2026 vs. Nov 2024–Oct 2025 · {SRC_S}", kind='News report', dateline=dl,
      head=f"{TL[top]} hotels earn the most per room",
      dek=f"{usd2(A[top][Y[2]]['revpar'])} in revenue per available room vs. {usd2(A['All'][Y[2]]['revpar'])} for all hotels.",
      ans=f"{TL[top]} hotels earned {usd2(A[top][Y[2]]['revpar'])} in revenue per available room from Nov 2025 to Oct 2026 ({pct(G[top][Y[2]]['revpar'])}), compared with {usd2(A['All'][Y[2]]['revpar'])} for all hotels in the {mk} ({pct(G['All'][Y[2]]['revpar'])}).",
      ans_src=SRC, hv=usd2(A[top][Y[2]]['revpar']), hl=f"{TL[top].lower()} revenue per available room",
      nut='Comparing tiers shows how much more higher-end hotels earn per room and whether their growth keeps pace.',
      cards=[[TL[t], 'Revenue per available room', usd2(A[t][Y[2]]['revpar']), f"{pct(G[t][Y[2]]['revpar'])} vs. last year", SRC_S] for t in tiers[:3]], card_calc=[],
      feature=[{'kind': 'bars', 'title': 'Revenue per available room by tier', 'sub': f"Nov 2025–Oct 2026, {mk}", 'rows': [{'l': TL[t], 'v': round(A[t][Y[2]]['revpar'], 2), 't': usd2(A[t][Y[2]]['revpar']), 'hi': t == top} for t in tiers], 'src': SRC_S}],
      more_charts=[{'kind': 'bars', 'title': 'Change in revenue per available room by tier', 'sub': 'Nov 2025–Oct 2026 vs. Nov 2024–Oct 2025', 'rows': sorted([{'l': TL[t], 'v': round(G[t][Y[2]]['revpar'], 1), 't': pct(G[t][Y[2]]['revpar']), 'hi': t == top} for t in tiers], key=lambda x: -x['v']), 'src': SRC_S}],
      tables=[{'title': 'Every tier, latest two 12-month periods', 'sub': mk, 'cols': [['Tier', 0], ['Period', 0], ['Average nightly rate', 1], ['Occupancy', 1], ['Revenue per available room', 1], ['Change vs. last year', 1], ['Room revenue', 1], ['Rooms sold', 1]],
        'rows': [[TL[t], YL[y], usd2(A[t][y]['adr']), f"{A[t][y]['occ']:.1f}%", usd2(A[t][y]['revpar']), ch(G[t][y]['revpar']), money(A[t][y]['revenue']), f"{A[t][y]['demand']:,}"] for t in tiers for y in [Y[2], Y[1]]], 'hi': 0, 'full': False, 'src': SRC_S, 'wide': True}],
      info=[], notes=(['Luxury and upper upscale is not included in the combined view because the Anaheim submarket does not publish it.'] if v == 'both' else []) + (['CoStar does not publish luxury or upper upscale performance for the Anaheim submarket.'] if v == 'an' else []) + note_combo or ['Tiers are CoStar (STR) chain-scale groups.'],
      for_ocv={'enhance': [{'tag': 'Premium', 'text': f"{TL[top]} revenue per available room is {A[top][Y[2]]['revpar']/A['All'][Y[2]]['revpar']:.2f} times the all-hotel figure.", 'src': SRC_S}], 'need': [{'tag': 'Context', 'text': 'Tiers differ in size and location; compare growth rates as well as dollar levels.', 'src': SRC_S}]},
      cc=None, calc_steps=[['Gap to all hotels', f"{usd2(A[top][Y[2]]['revpar'])} − {usd2(A['All'][Y[2]]['revpar'])}", usd2(A[top][Y[2]]['revpar']-A['All'][Y[2]]['revpar']), SRC_S]], details=[], _g=0, _auto=False))
    # ---- 5. supply
    st = [t for t in TIERS if O[t] and O[t]['rooms']]
    oL, oA = O[L], O['All']
    uc = int(oA['rooms_uc'] or 0)
    secs.append(dict(id='p-s5', tab='Hotel supply', q=f"How many hotel rooms are in the {mk}, and is more being built?" if v != 'both' else 'How many hotel rooms are in both submarkets, and is more being built?',
      period=f"As of Oct. 2026 · {SRC_S}", kind='News report', dateline=dl,
      head=f"{uc:,} rooms under construction in the {mks}" if uc else f"No rooms under construction in the {mks}",
      dek=f"{int(oA['hotels'])} hotels with {int(oA['rooms']):,} rooms as of October 2026; {int(oL['rooms']):,} rooms are luxury or upper upscale.",
      ans=f"As of October 2026 the {mk} {'have' if v == 'both' else 'has'} {int(oA['hotels'])} hotels with {int(oA['rooms']):,} rooms, including {int(oL['hotels'])} luxury and upper upscale hotels with {int(oL['rooms']):,} rooms. " + (f"{uc:,} rooms are under construction." if uc else 'No rooms are under construction.'),
      ans_src=SRC, hv=f"{uc:,} rooms", hl='under construction', nut='New rooms add capacity the market must fill; the pipeline helps read future occupancy and rates.',
      cards=[['All hotels', 'Hotels', f"{int(oA['hotels'])}", 'As of Oct. 2026', SRC_S], ['All hotels', 'Rooms', f"{int(oA['rooms']):,}", 'As of Oct. 2026', SRC_S], ['All hotels', 'Rooms under construction', f"{uc:,}", 'As of Oct. 2026', SRC_S], ['Luxury and upper upscale', 'Rooms', f"{int(oL['rooms']):,}", f"{int(oL['hotels'])} hotels", SRC_S]],
      card_calc=[], feature=[{'kind': 'bars', 'title': 'Rooms by tier', 'sub': f"As of Oct. 2026, {mk}", 'rows': [{'l': TL[t], 'v': O[t]['rooms'], 't': f"{int(O[t]['rooms']):,}", 'hi': t == L} for t in sorted(st, key=lambda t: -O[t]['rooms'])], 'src': SRC_S}],
      more_charts=[],
      tables=[{'title': 'Supply and pipeline by tier', 'sub': f"As of Oct. 2026, {mk}", 'cols': [['Tier', 0], ['Hotels', 1], ['Rooms', 1], ['Rooms under construction', 1], ['Rooms opened (12 months)', 1]],
        'rows': [[TL[t], f"{int(O[t]['hotels'])}", f"{int(O[t]['rooms']):,}", f"{int(O[t]['rooms_uc'] or 0):,}", f"{int(O[t]['rooms_opened_12mo'] or 0):,}"] for t in st], 'hi': 0, 'full': True, 'src': SRC_S}],
      info=[], notes=['Where CoStar reports no rooms under construction or opened, the table shows 0.'] + note_combo,
      for_ocv=None, cc=None, calc_steps=[['Rooms under construction', 'Reported' if v != 'both' else 'Anaheim + Disneyland', f"{uc:,}", SRC_S]], details=[], _g=0, _auto=False))
    # ---- 6. values
    pr = [S[L][m]['sale_price_room'] for m in M24]
    vt = [t for t in st if O[t]['sale_price_room']]
    capnote = 'Cap rates are not combined across submarkets.' if v == 'both' else ''
    secs.append(dict(id='p-s6', tab='Hotel values', q=f"What are hotels in the {mk} estimated to be worth?" if v != 'both' else 'What are hotels in both submarkets estimated to be worth?',
      period=f"As of Oct. 2026 · CoStar estimates", kind='News report', dateline=dl,
      head=f"CoStar values luxury and upper upscale hotels at about {usd0(oL['sale_price_room'])} per room",
      dek=(f"Market cap rate {oL['cap_rate']:.2f}% as of October 2026." if oL['cap_rate'] else 'Per-room value derived from CoStar\'s asset value and room counts for both submarkets.'),
      ans=f"CoStar estimates luxury and upper upscale hotels in the {mk} at about {usd0(oL['sale_price_room'])} per room as of October 2026, and all hotels at about {usd0(oA['sale_price_room'])} per room. These are model estimates, not recorded sales.",
      ans_src='CoStar (STR) market estimates, Oct. 2026', hv=usd0(oL['sale_price_room']), hl='luxury estimated value per room', nut='Value per room shows how investors price the area\'s hotels and how that has moved over two years.',
      cards=[['Luxury and upper upscale', 'Estimated value per room', usd0(oL['sale_price_room']), f"{pct(100*(pr[-1]/pr[0]-1))} since Nov 2024", 'CoStar estimate'], ['All hotels', 'Estimated value per room', usd0(oA['sale_price_room']), 'As of Oct. 2026', 'CoStar estimate'],
             ['All hotels', 'Estimated asset value', money(oA['asset_value']), 'As of Oct. 2026', 'CoStar estimate']],
      card_calc=[], feature=[{'kind': 'line', 'title': 'Estimated value per room by month', 'sub': f"Luxury and upper upscale, {mk}, Nov 2024–Oct 2026", 'x': [ml(m) for m in M24], 'yfmt': {'pre': '$', 'dec': 0}, 'series': [{'name': 'Per room', 'v': [round(x) for x in pr], 'focal': True}], 'src': 'CoStar estimate'}],
      more_charts=[],
      tables=[{'title': 'Value and sales by tier', 'sub': 'As of Oct. 2026; sales cover the prior 12 months', 'cols': [['Tier', 0], ['Value per room (est.)', 1], ['Cap rate (est.)', 1], ['Asset value (est.)', 1], ['Sales volume, 12 months', 1], ['Sales, 12 months', 1]],
        'rows': [[TL[t], usd0(O[t]['sale_price_room']), f"{O[t]['cap_rate']:.2f}%" if O[t]['cap_rate'] else '—', money(O[t]['asset_value']), money(O[t]['sales_volume_12mo']) if O[t]['sales_volume_12mo'] else 'None', f"{int(O[t]['transactions_12mo'] or 0)}"] for t in vt], 'hi': 1 if len(vt) > 1 else 0, 'full': True, 'src': 'CoStar estimates and recorded sales'}],
      info=[], notes=['Value per room, cap rate and asset value are CoStar model estimates; sales are CoStar recorded sales.'] + ([f"Combined value per room is total estimated asset value ÷ total rooms. {capnote}"] if v == 'both' else []),
      for_ocv=None, cc=None, calc_steps=[['Value per room', 'Reported' if v != 'both' else 'Asset value ÷ rooms', usd0(oL['sale_price_room']), 'CoStar estimate']], details=[], _g=0, _auto=False))
    # ---- 7. market comparison
    dA, aA = A_ = (agg(series('dl', 'All'), ywin(Y[2])), agg(series('an', 'All'), ywin(Y[2])))
    dP, aP = agg(series('dl', 'All'), ywin(Y[1])), agg(series('an', 'All'), ywin(Y[1]))
    bA, bP = agg(series('both', 'All'), ywin(Y[2])), agg(series('both', 'All'), ywin(Y[1]))
    gd, ga, gb = growth(dA, dP), growth(aA, aP), growth(bA, bP)
    secs.append(dict(id='p-s7', tab='Submarket comparison', q='How do the Anaheim and Disneyland submarkets compare?', period=f"Nov 2025–Oct 2026 vs. Nov 2024–Oct 2025 · {SRC_S}", kind='News report', dateline=dl,
      head=f"Disneyland-submarket hotels earn {dA['revpar']/aA['revpar']:.1f} times Anaheim's revenue per room",
      dek=f"Disneyland {pct(gd['revpar'])} and Anaheim {pct(ga['revpar'])} in the latest 12 months.",
      ans=f"All hotels in the Disneyland submarket earned {usd2(dA['revpar'])} in revenue per available room from Nov 2025 to Oct 2026 ({pct(gd['revpar'])}); the Anaheim submarket earned {usd2(aA['revpar'])} ({pct(ga['revpar'])}). Combined, the two submarkets earned {usd2(bA['revpar'])} ({pct(gb['revpar'])}).",
      ans_src=SRC, hv=usd2(dA['revpar']-aA['revpar']), hl='revenue per room gap, Disneyland vs. Anaheim', nut='The two CoStar submarkets differ sharply in price and demand; reading them separately avoids blending resort and non-resort results.',
      cards=[['Disneyland submarket', 'Revenue per available room', usd2(dA['revpar']), f"{pct(gd['revpar'])} vs. last year", SRC_S], ['Anaheim submarket', 'Revenue per available room', usd2(aA['revpar']), f"{pct(ga['revpar'])} vs. last year", SRC_S], ['Both submarkets combined', 'Revenue per available room', usd2(bA['revpar']), f"{pct(gb['revpar'])} vs. last year", SRC_S]],
      card_calc=['', '', f"{money(bA['revenue'])} ÷ {bA['supply']:,} rooms available"],
      feature=[{'kind': 'bars', 'title': 'Revenue per available room by submarket', 'sub': 'All hotels, Nov 2025–Oct 2026', 'rows': [{'l': 'Disneyland submarket', 'v': round(dA['revpar'], 2), 't': usd2(dA['revpar']), 'hi': v == 'dl'}, {'l': 'Both submarkets combined', 'v': round(bA['revpar'], 2), 't': usd2(bA['revpar']), 'hi': v == 'both'}, {'l': 'Anaheim submarket', 'v': round(aA['revpar'], 2), 't': usd2(aA['revpar']), 'hi': v == 'an'}], 'src': SRC_S}],
      more_charts=[{'kind': 'line', 'title': 'Revenue per available room by month, by submarket', 'sub': 'All hotels, Nov 2024–Oct 2026', 'x': [ml(m) for m in M24], 'yfmt': {'pre': '$', 'dec': 0},
                    'series': [{'name': 'Disneyland submarket', 'v': [round(series('dl', 'All')[m]['revpar'], 2) for m in M24], 'focal': v != 'an'}, {'name': 'Anaheim submarket', 'v': [round(series('an', 'All')[m]['revpar'], 2) for m in M24], 'focal': v == 'an'}], 'src': SRC_S}],
      tables=[{'title': 'Submarkets side by side', 'sub': 'All hotels, Nov 2025–Oct 2026', 'cols': [['Submarket', 0], ['Average nightly rate', 1], ['Occupancy', 1], ['Revenue per available room', 1], ['Change vs. last year', 1], ['Room revenue', 1], ['Rooms sold', 1]],
        'rows': [[n, usd2(a['adr']), f"{a['occ']:.1f}%", usd2(a['revpar']), ch(g['revpar']), money(a['revenue']), f"{a['demand']:,}"] for n, a, g in [('Disneyland submarket', dA, gd), ('Anaheim submarket', aA, ga), ('Both submarkets combined', bA, gb)]], 'hi': {'dl': 0, 'an': 1, 'both': 2}[v], 'full': True, 'src': SRC_S, 'wide': True}],
      info=[], notes=['Combined figures add room revenue, rooms sold and rooms available across both submarkets, then divide.'], for_ocv=None, cc=None,
      calc_steps=[['Combined revenue per available room', f"{money(bA['revenue'])} ÷ {bA['supply']:,}", usd2(bA['revpar']), SRC_S]], details=[], _g=-999, _auto=False))
    for i, s in enumerate(secs):
        s['next'] = {'id': secs[i+1]['id'], 'tab': secs[i+1]['tab'], 'bridge': secs[i+1]['q']} if i + 1 < len(secs) else None
        if s.get('for_ocv') is None: s.pop('for_ocv')
        if s.get('cc') is None: s.pop('cc')
        if s.get('calc_steps') is None: s.pop('calc_steps')
    autoId = max([s for s in secs if s['_auto']], key=lambda s: s['_g'])['id']
    def mainFor(s):
        c = (s['feature'] or [None])[0]
        if c is None: rows_ = [[x[1], 1, x[2], i == 0] for i, x in enumerate(s['cards'])]; title, src = s['tab'], SRC_S
        elif c['kind'] == 'bars': rows_ = [[r['l'], r['v'], r['t'], r['hi']] for r in c['rows']]; title, src = c['title'], c['src']
        else:
            sv = c['series'][0]['v']; pre = c['yfmt'].get('pre', ''); suf = c['yfmt'].get('suf', '')
            rows_ = [[n, x, f"{pre}{x:,.0f}{suf}", i == 5] for i, (n, x) in enumerate(zip(c['x'][-6:], sv[-6:]))]; title, src = c['title'] + ', last six months', c['src']
        others = [x for x in secs if x['id'] != s['id'] and x['_g'] != -999][:2]
        return {'head': s['head'], 'dek': s['dek'], 'lede': s['ans'], 'paras': [s['nut'], ' '.join(o['ans'] for o in others)], 'stats': [[cc[2], f"{cc[1]}, {cc[0]}", cc[4]] for cc in s['cards'][:4]], 'stat_calc': [],
                'chart': {'title': title, 'src': src, 'rows': rows_}, 'srcs': [SRC]}
    mains = {s['id']: mainFor(s) for s in secs}
    items = []
    for k, s in enumerate(secs):
        c = (s['feature'] or [None])[0]
        items.append({'id': f'q{k+1}', 'topic': 'Performance' if s['id'] in ('p-s1', 'p-s2', 'p-s3', 'p-s4', 'p-s7') else 'Supply and value', 'q': s['q'], 'a': s['ans'], 'key': s['hv'], 'key_l': s['hl'],
          'geo': [[cc[0], cc[2], cc[3], cc[4]] for cc in s['cards']], 'viz': {'kind': 'bars', 'title': c['title'], 'rows': c['rows'][:6]} if c and c['kind'] == 'bars' else None,
          'how': ' '.join(f"{r[0]}: {r[1]} = {r[2]}." for r in s.get('calc_steps') or []), 'caveat': ' '.join(s['notes']), 'files': [], 'go': s['id'], 'links': []})
    items.append({'id': 'q8', 'topic': 'About the data', 'q': 'Why are there two submarkets, and what does combined mean?', 'a': 'CoStar splits the area into the Anaheim and Disneyland submarkets. Use Submarket at the top to view either one or both combined; combined figures add room revenue, rooms sold and rooms available, then divide.',
      'key': '2 submarkets', 'key_l': 'Anaheim and Disneyland', 'geo': [], 'viz': None, 'how': 'Combined revenue per available room = total room revenue ÷ total rooms available.', 'caveat': 'Luxury performance exists only for the Disneyland submarket.', 'files': [], 'go': 'p-s7', 'links': []})
    for s in secs: s.pop('_auto'); s.pop('_g')
    takeaways = [f"{s['head']}. (Source: {SRC_S})" for s in secs]
    return {'secs': secs, 'mains': mains, 'autoId': autoId, 'ask': {'items': items, 'order': ['Performance', 'Supply and value', 'About the data'], 'core': ['q1', 'q2', 'q3', 'q7'], 'compare': None, 'mix': None}, 'takeaways': takeaways}
views = {v: build_view(v) for v in ['dl', 'an', 'both']}
common = {'DQ': ['CoStar splits the area into two submarkets, Anaheim and Disneyland. Each is shown on its own; Both submarkets combined adds them together.',
  'CoStar suppresses the stand-alone luxury tier in both submarkets; luxury is shown combined with upper upscale, and only the Disneyland submarket publishes its performance.',
  'Disneyland-submarket upper upscale on its own is left out so the suppressed luxury tier cannot be worked out by subtraction.',
  'Twelve-month and year-to-date figures are rebuilt from monthly data; for each single submarket they match CoStar\'s own figures. Forecast months after Oct. 2026 are not used.',
  'Combined value per room is total estimated asset value ÷ total rooms; cap rates are not combined.',
  'Value per room, cap rate and asset value are CoStar model estimates.'],
  'sources': [['CoStar (STR) Hospitality Analytics', 'Monthly hotel performance, year-to-date and 12-month figures, supply and pipeline, sales and value estimates by tier for the Anaheim and Disneyland submarkets , Nov 2023–Oct 2026, constant current US dollars.']],
  'register': [['CoStar (STR)', 'Analytic export, all fields', 'Nov 2023–Oct 2026', 'Pulled Nov. 24, 2026', 'Every figure in this dashboard', 'Twelve-month and year-to-date totals rebuilt and matched to CoStar\'s figures']],
  'schedule': {'last': 'Nov. 24, 2026', 'next': '', 'line': 'Data through Oct. 2026 · Prepared Nov. 24, 2026', 'lede': 'Visit Anaheim Business Intelligence prepared this edition from the CoStar export processed through October 2026.',
    'details': [{'k': 'Who', 'fig': 'Visit Anaheim BI', 'fig_l': 'Business Intelligence team', 'text': 'Prepared and checked every figure. Questions go to bi@visitanaheim.org.', 'src': 'Visit Anaheim BI'}, {'k': 'When', 'fig': 'Oct. 2026', 'fig_l': 'latest processed month', 'text': 'CoStar processes each month a few weeks after it ends.', 'src': 'CoStar'}],
    'table': {'title': 'What each source covers', 'cols': [['Source', 0], ['How often BI updates it', 0], ['In this edition', 0]], 'rows': [['CoStar (STR)', 'Monthly', 'Nov 2023–Oct 2026']], 'src': 'Visit Anaheim BI source register'},
    'planned': {'title': 'Planned data sources', 'cols': [['Source', 0], ['What it would add', 0], ['How it would tie in', 0]], 'rows': [['Symphony attribution', 'Vendor and creative results', 'Marketing context beside hotel results']], 'src': 'Visit Anaheim BI'}}}
json.dump({'views': views, **common}, open('data2.json', 'w'), ensure_ascii=False)
for v in views:
    print(v, views[v]['autoId'], [(s['tab'], len(s['head'].split()), len(s['ans'].split())) for s in views[v]['secs']])
