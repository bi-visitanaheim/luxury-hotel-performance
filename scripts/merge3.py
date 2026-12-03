# Adds the luxury vs. all paid media comparison (BIREPORTS-1218) to the Luxury marketing section.
import json
F = json.load(open('fixed.json', encoding='utf-8'))
s = F['s8']
SRC = 'Symphony media attribution (Azira), Dec 2024–Sep 2026'
LUX = dict(imp=38888132, vis=583491, days=42.7, hotel=14.6)
ALL = dict(imp=154495236, vis=1511348, days=42.2, hotel=14.9)
lk = LUX['vis'] / LUX['imp'] * 1000; ak = ALL['vis'] / ALL['imp'] * 1000
assert f'{lk:.1f}' == '15.0' and f'{ak:.1f}' == '9.8'
diff = round(lk, 1) - round(ak, 1); dd = LUX['days'] - ALL['days']
ratio = lk / ak
LT = [("1–7 days", 16.1), ("8–14 days", 14.5), ("15–30 days", 22.4), ("31–60 days", 28.2), ("61–90 days", 19.4)]
AT = [("1–7 days", 16.6), ("8–14 days", 15.2), ("15–30 days", 23.2), ("31–60 days", 28.7), ("61–90 days", 18.6)]
s['q'] = 'Which luxury campaigns and vendors drove visits to Anaheim, and how do they compare with all paid media?'
s['head'] = 'Luxury campaigns returned 15.0 visits per 1,000 impressions, vs. 9.8 for all paid media'
s['dek'] = f'About {ratio:.1f} times the rate of all paid media, with about the same time from exposure to visit (42.7 vs. 42.2 days), Dec 2024–Sep 2026.'
s['ans'] = (f"Visit Anaheim's luxury campaigns returned 15.0 visits per 1,000 impressions (583,491 observed visits from 38,888,132 measurable impressions), "
            f"compared with 9.8 for all paid media in Symphony (1,511,348 visits from 154,495,236 impressions): {diff:.1f} more visits per 1,000, about {ratio:.1f} times the rate. "
            f"Luxury visitors arrived on average 42.7 days after exposure, compared with 42.2 days for all paid media, so timing is about the same (half a day longer).")
s['ans_src'] = 'Symphony media attribution (Azira attribution feed), US audiences, exposures Dec 14, 2024–Sep 30, 2026, at least 3 days from exposure to visit; luxury campaigns read Nov. 24, 2026, all campaigns read Dec. 3, 2026'
s['cards'] = [
    ['Luxury campaigns', 'Visits per 1,000 impressions', '15.0', 'Visit rate 1.50% · 583,491 visits from 38,888,132 impressions', SRC],
    ['All paid media', 'Visits per 1,000 impressions', '9.8', 'Visit rate 0.98% · 1,511,348 visits from 154,495,236 impressions', SRC],
    ['Luxury vs. all paid media', 'Difference in visits per 1,000 impressions', f'▲ +{diff:.1f}', f'Luxury returns about {ratio:.1f} times as many visits per 1,000 impressions', SRC],
    ['Luxury campaigns', 'Average days from exposure to visit', '42.7 days', 'First visit after exposure', SRC],
    ['All paid media', 'Average days from exposure to visit', '42.2 days', 'First visit after exposure', SRC],
    ['Luxury vs. all paid media', 'Difference in days from exposure to visit', f'▲ +{dd:.1f} days', 'About the same: luxury visitors arrive half a day later on average', SRC]]
s['card_calc'] = ['583,491 ÷ 38,888,132 × 1,000', '1,511,348 ÷ 154,495,236 × 1,000', '15.0 − 9.8', 'Reported', 'Reported', '42.7 − 42.2']
s['hv'] = '15.0 vs. 9.8'
s['hl'] = 'visits per 1,000 impressions, luxury vs. all paid media'
s['calc_steps'] = [['Luxury visits per 1,000 impressions', '583,491 ÷ 38,888,132 × 1,000', '15.0', SRC],
                   ['All paid media visits per 1,000 impressions', '1,511,348 ÷ 154,495,236 × 1,000', '9.8', SRC],
                   ['Difference', '15.0 − 9.8', f'+{diff:.1f}', SRC], ['Difference in days from exposure to visit', '42.7 − 42.2', f'+{dd:.1f} days', SRC]]
cmp = {'title': 'Luxury campaigns vs. all paid media', 'sub': 'US audiences, exposures Dec 14, 2024–Sep 30, 2026, at least 3 days from exposure to visit',
       'cols': [['Measure', 0], ['Luxury campaigns', 1], ['All paid media', 1], ['Difference', 1]],
       'rows': [['Measurable impressions', '38,888,132', '154,495,236', 'Luxury is 25.2% of all'],
                ['Observed visits', '583,491', '1,511,348', 'Luxury-exposed visitors are 38.6% of all'],
                ['Visit rate', '1.50%', '0.98%', '+0.52 points'],
                ['Visits per 1,000 impressions', '15.0', '9.8', f'+{diff:.1f}'],
                ['Average days from exposure to visit', '42.7', '42.2', f'+{dd:.1f} days'],
                ['Converted visitors seen at a hotel', '14.6%', '14.9%', '−0.3 points']]
               + [[f'Visits {a[0]} after exposure', f'{a[1]:.1f}%', f'{b[1]:.1f}%', ('+' if a[1] - b[1] > 0 else '−') + f'{abs(a[1] - b[1]):.1f} points'] for a, b in zip(LT, AT)],
       'hi': 3, 'full': True, 'src': SRC, 'wide': True}
s['tables'] = [cmp] + [t for t in s['tables'] if t['title'] != cmp['title']]
s['feature'] = [{'kind': 'bars', 'title': 'Visits per 1,000 impressions: luxury vs. all paid media', 'sub': 'Exposures Dec 14, 2024–Sep 30, 2026',
                 'rows': [{'l': 'Luxury campaigns', 'v': 15.0, 't': '15.0', 'hi': True}, {'l': 'All paid media', 'v': 9.8, 't': '9.8', 'hi': False}], 'src': SRC}] + \
                [c for c in s['feature'] if not c['title'].startswith('Visits per 1,000 impressions: luxury')]
s['notes'] = [n for n in s['notes'] if not n.startswith('All paid media')] + [
    'All paid media is every campaign in Symphony Media Attribution with the same filters (Campaign: All), read Dec. 3, 2026. It includes the luxury campaigns, so the comparison is luxury vs. the full paid program.',
    'Luxury-exposed visitors are a subset of all observed visitors, so 583,491 ÷ 1,511,348 = 38.6% is a fair share; the reverse subtraction is not exact because a visitor can be exposed to several campaigns.']
s['details'] = [d for d in s['details'] if d.get('k') != 'Compared with'] + [{'k': 'Compared with', 'fig': '9.8', 'fig_l': 'visits per 1,000, all paid media', 'text': 'All campaigns in Symphony Media Attribution, same window and filters.', 'src': SRC}]
F['common']['DQ'] = [d for d in F['common']['DQ'] if not d.startswith('All paid media')] + ['All paid media comparison: every campaign in Symphony Media Attribution (Campaign: All), US, exposures Dec 14, 2024–Sep 30, 2026, at least 3 days from exposure to visit, read Dec. 3, 2026.']
F['cmp'] = dict(lux=LUX, all=ALL, lux_k=round(lk, 2), all_k=round(ak, 2), ratio=round(ratio, 2), lux_t=LT, all_t=AT)
json.dump(F, open('fixed.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('ok', diff, dd, ratio)
