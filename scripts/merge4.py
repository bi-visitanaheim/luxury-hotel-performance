# Dec 14, 2026: restore the Luxury marketing answer, add the Luxury vs. leisure page (slide data, Jan-Jul 2026).
import json
F = json.load(open('fixed.json', encoding='utf-8')); B = json.load(open('fixed_v1_backup.json', encoding='utf-8'))
s, b = F['s8'], B['s8']
s['q'] = 'Which luxury campaigns and vendors drove visits?'
s['head'], s['dek'], s['hv'], s['hl'] = b['head'], b['dek'], b['hv'], b['hl']
s['ans'] = ('38.9 million measurable impressions (38,888,132), followed by 583,491 observed visits to Anaheim (15.0 per 1,000 impressions). '
            'Adgenuity was the strongest vendor (41.6 to 50.3 visits per 1,000). The Greatest Luxury of All general and online video creative returned about 62 to 64 per 1,000.')
for k in ('cards', 'card_calc', 'calc_steps'):
    if k in b: s[k] = b[k]
cmp_f = [f for f in s['feature'] if f['title'].startswith('Visits per 1,000 impressions: luxury')]
s['feature'] = b['feature'] + cmp_f
cmp_t = [t for t in s['tables'] if t['title'] == 'Luxury campaigns vs. all paid media']
s['tables'] = [t for t in s['tables'] if t['title'] != 'Luxury campaigns vs. all paid media'] + cmp_t

SRC = 'Tourism Economics attribution platform (04 MarCom + BI Update slide), Jan 1–Jul 31, 2026'
G = {'all': ('Total – all campaigns', 25296754, 348560, '1.38%', '13.8', '41.7', 'Jan 1–Jul 31, 2026'),
     'lei': ('Leisure – Here We Go + 100 Days', 14965245, 238023, '1.65%', '16.5', '42.8', 'Here We Go + 100 Days'),
     'lux': ('Luxury', 4433179, 99811, '2.25%', '22.5', '43.9', 'Feb 1–Jul 31, 2026'),
     'hwg': ('Here We Go', 5374427, 99227, '1.85%', '18.5', '42.9', 'Jan 1–Jul 31, 2026'),
     'hd': ('100 Days', 9590818, 138796, '1.45%', '14.5', '42.7', 'Mar 17–Jul 31, 2026')}
def cards(k, yoy=False):
    n, i, v, r, kk, d, dt = G[k]
    return [[n, 'Impressions', f'{i:,}', dt, SRC], [n, 'Observed visits', f'{v:,}', dt, SRC],
            [n, 'Visit rate', r, '+22.1% vs. last year' if yoy else ('Simple average of the two campaigns' if k == 'lei' else 'Observed visits ÷ impressions'), SRC],
            [n, 'Visits per 1,000 impressions', kk, '+2.5 vs. last year' if yoy else ('Simple average of the two campaigns' if k == 'lei' else dt), SRC],
            [n, 'Average days from exposure to visit', d + ' days', 'Simple average of the two campaigns' if k == 'lei' else 'First visit after exposure', SRC]]
s10 = {
  'tab': 'Luxury vs. leisure', 'q': 'How do luxury campaigns compare with leisure campaigns and all campaigns?',
  'period': 'Jan 1–Jul 31, 2026 · ' + SRC, 'kind': 'News report', 'dateline': 'ANAHEIM, Calif. (Dec. 14, 2026):',
  'head': 'Luxury campaigns returned 22.5 visits per 1,000 impressions, vs. 16.5 for leisure',
  'dek': 'Jan–Jul 2026: luxury beat the leisure campaigns (Here We Go and 100 Days) and all campaigns (13.8); luxury visitors arrived about a day later.',
  'ans': ('From January to July 2026, luxury campaigns returned 22.5 visits per 1,000 impressions (2.25% visit rate), compared with 16.5 for the leisure campaigns, Here We Go and 100 Days (1.65%), '
          'and 13.8 for all campaigns (1.38%). Luxury visitors arrived on average 43.9 days after exposure, compared with 42.8 days for leisure and 41.7 for all campaigns.'),
  'ans_src': SRC, 'hv': '22.5 vs. 16.5', 'hl': 'visits per 1,000 impressions, luxury vs. leisure',
  'nut': 'Luxury drew 99,811 of the 348,560 observed visits (28.6%) from 4,433,179 of the 25,296,754 impressions (17.5%).',
  'cards': cards('all', True) + cards('lei') + cards('lux'),
  'card_calc': ['Reported'] * 15,
  'calc_steps': [['Luxury visits per 1,000 impressions', '99,811 ÷ 4,433,179 × 1,000', '22.5', SRC],
                 ['Leisure visits per 1,000 impressions', '(18.5 + 14.5) ÷ 2', '16.5', SRC],
                 ['Luxury minus leisure', '22.5 − 16.5', '+6.0', SRC],
                 ['Luxury minus leisure, days to visit', '43.9 − 42.8', '+1.1 days', SRC]],
  'feature': [{'kind': 'bars', 'title': 'Visits per 1,000 impressions by campaign, Jan–Jul 2026', 'sub': SRC,
               'rows': [{'l': 'Luxury', 'v': 22.5, 't': '22.5', 'hi': True}, {'l': 'Here We Go', 'v': 18.5, 't': '18.5', 'hi': False},
                        {'l': 'Leisure (average)', 'v': 16.5, 't': '16.5', 'hi': False}, {'l': '100 Days', 'v': 14.5, 't': '14.5', 'hi': False},
                        {'l': 'All campaigns', 'v': 13.8, 't': '13.8', 'hi': False}], 'src': SRC},
              {'kind': 'bars', 'title': 'Average days from exposure to visit, Jan–Jul 2026', 'sub': SRC,
               'rows': [{'l': 'Luxury', 'v': 43.9, 't': '43.9', 'hi': True}, {'l': 'Here We Go', 'v': 42.9, 't': '42.9', 'hi': False},
                        {'l': 'Leisure (average)', 'v': 42.8, 't': '42.8', 'hi': False}, {'l': '100 Days', 'v': 42.7, 't': '42.7', 'hi': False},
                        {'l': 'All campaigns', 'v': 41.7, 't': '41.7', 'hi': False}], 'src': SRC}],
  'tables': [{'title': 'Campaign performance, Jan 1–Jul 31, 2026', 'sub': 'Impressions and visits are sums; leisure rates and days are simple averages of the two campaigns, as on the slide',
              'cols': [['Campaign', 0], ['Dates', 0], ['Impressions', 1], ['Observed visits', 1], ['Visit rate', 1], ['Visits per 1,000 impressions', 1], ['Average days from exposure to visit', 1]],
              'rows': [[G[k][0], G[k][6], f'{G[k][1]:,}', f'{G[k][2]:,}', G[k][3], G[k][4], G[k][5]] for k in ('all', 'lei', 'hwg', 'hd', 'lux')],
              'hi': 4, 'full': True, 'src': SRC, 'wide': True},
             {'title': 'Luxury vs. leisure and all campaigns', 'sub': 'Jan 1–Jul 31, 2026',
              'cols': [['Measure', 0], ['Luxury', 1], ['Leisure', 1], ['All campaigns', 1], ['Luxury vs. leisure', 1], ['Luxury vs. all', 1]],
              'rows': [['Visit rate', '2.25%', '1.65%', '1.38%', '▲ +0.60 points', '▲ +0.87 points'],
                       ['Visits per 1,000 impressions', '22.5', '16.5', '13.8', '▲ +6.0', '▲ +8.7'],
                       ['Average days from exposure to visit', '43.9', '42.8', '41.7', '▲ +1.1 days', '▲ +2.2 days'],
                       ['Share of all impressions', '17.5%', '59.2%', '100%', '—', '—'],
                       ['Share of all observed visits', '28.6%', '68.3%', '100%', '—', '—']],
              'hi': 1, 'full': True, 'src': SRC, 'wide': True}],
  'notes': ['Figures are from the 04 MarCom + BI Update slide "Measurable Marketing Impressions", Jan 1–Jul 31, 2026, Tourism Economics attribution platform.',
            'Impressions and visits are sums; leisure visit rate, visits per 1,000 impressions and days are simple averages of Here We Go and 100 Days, as on the slide.',
            'This page covers Jan–Jul 2026; the Luxury marketing page covers exposures Dec 14, 2024–Sep 30, 2026.',
            'The total includes campaigns beyond leisure and luxury (5,898,330 impressions and 10,726 visits, worked out as the total minus the three campaigns).'],
  'details': [{'k': 'Leisure campaigns', 'fig': '16.5', 'fig_l': 'visits per 1,000, simple average', 'text': 'Here We Go 18.5 and 100 Days 14.5.', 'src': SRC}],
  'info': []
}
for k in s:
    if k not in s10: s10[k] = type(s[k])() if isinstance(s[k], (list, dict)) else s[k]
F['s10'] = s10
F['common']['DQ'] = [d for d in F['common']['DQ'] if not d.startswith('Luxury vs. leisure')] + ['Luxury vs. leisure page: 04 MarCom + BI Update slide, Tourism Economics attribution platform, Jan 1–Jul 31, 2026; leisure rates are simple averages of Here We Go and 100 Days.']
json.dump(F, open('fixed.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('ok', [k for k in s10 if s10[k] in ([], {}, '')])
