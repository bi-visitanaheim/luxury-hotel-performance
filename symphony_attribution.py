camp = [("GreatestLuxuryofAll_NewVisitors",5931807,92120),("GreatestLuxuryofAll_PastVisitors",5710104,89128),("VAFY26LUX:Visit Anaheim FY26 Luxury",4452419,99828),
("GreatestLuxuryofAll_Family_SPR_25",3135470,24057),("GLOA_EPSILON_GENERAL_DISP_SUM25",2739084,33438),("GreatestLuxuryofAll_Retargeting",2417076,65952),
("GreatestLuxuryofAll_Food_SPR_25",2069703,14885),("GreatestLuxuryofAll_DisneyFamilyRetargeting",1803745,44250),("GreatestLuxuryofAll_Chef",1803223,101914),
("GreatestLuxuryofAll_DisneyFamily",1796889,102050),("GLOA_GENERAL",943091,59385),("GLOA_GENERAL_Disney",937699,58584),("GLOA_15Sec_Food_OLV",655722,42182),
("GLOA_15Sec_Gen_OLV",655559,41926),("GLOA_15Sec_Fam_OLV",655180,41905),("GLOA_Disney_Family_Retargeting",504350,24946),("GLOA_30Sec_Gen_OLV",483285,30163),
("GreatestLuxuryofAll_SPR_25",400987,4587),("GLOA_EPSILON_15SEC_FAM_CDV_SUM25",355298,7298),("GLOA_EPSILON_30SEC_GEN_CDV_SUM25",328275,5552),
("GLOA_EPSILON_15SEC_FOOD_CDV_SUM25",269322,5847),("GreatestLuxuryofAll_15SEC_SPR_25",163837,5340),("GLOA_TradeDesk_DOOHRetargeting_SUM25",150272,5441),
("GreatestLuxuryofAll_Chef_SPR_25",137717,442),("GLOA_EPSILON_15SEC_GEN_CDV_SUM25",136950,3475),("GLOA_VIANT_FOOD_DISPLAY_SUM25",78207,262),
("GLOA_TradeDesk_DOOHRetargetingDisney_SUM25",27024,1888),("GLOA_VIANT_15SEC_FAM_OLV_SUM25",24606,947),("GLOA_VIANT_15SEC_FOOD_OLV_SUM25",24596,969),
("GLOA_VIANT_15SEC_FOOD_CTV_SUM25",22558,286),("GLOA_VIANT_15SEC_FAM_CTV_SUM25",22326,299),("GLOA_VIANT_30SEC_GEN_CTV_SUM25",21485,294),
("GLOA_VIANT_15SEC_GEN_OLV_SUM25",13067,506),("GLOA_VIANT_15SEC_GEN_CTV_SUM25",11329,192),("GLOA_VIANT_30SEC_GEN_OLV_SUM25",5850,147),("ModernLuxury_LuxuryTravel_Facebook_June",1,0)]
vend = [("Epsilon","Display",16798072,210020),("Epsilon","Cross-device display (FY26 Luxury)",2268873,31016),("Epsilon","Retargeting",1803745,44250),("Epsilon","Video",1089846,15468),
("Adgenuity","Native",3600113,149924),("Adgenuity","Online video",2449748,111137),("Adgenuity","Display",1880790,94514),("Adgenuity","Retargeting",504350,24946),
("Viant","Display",4204228,20590),("Viant","Retargeting",1216871,9782),("Viant","Connected TV",364538,1704),("Viant","Online video",346108,9445),
("Basis DSP Adgenuity","Native (FY26)",2183543,73286),("Basis DSP Adgenuity","Video (FY26 Luxury)",2,0),("TradeDesk","Display",177297,6417),("Modern Luxury","Facebook",1,0)]
print(sum(c[1] for c in camp), sum(c[2] for c in camp)); print(sum(v[2] for v in vend), sum(v[3] for v in vend))

import json
TOT = dict(imp=38888132, vis=583491, rate=1.50, per1k=15.0, days=42.7)
AREAS = [("Districts",87.3),("Neighborhood",26.8),("Hotel",14.6),("Attractions",13.8),("Transportation",0.9),("Shopping center",0.8),("Convention center",0.8),("Restaurant",0.1)]
TIMING = [("1–7 days",16.1),("8–14 days",14.5),("15–30 days",22.4),("31–60 days",28.2),("61–90 days",19.4)]
SRC = 'Symphony media attribution (Azira attribution feed), US audiences, exposures Dec 14, 2024–Sep 30, 2026, read Nov. 24, 2026'
SRCS = 'Symphony media attribution (Azira), Dec 2024–Sep 2026'
r1k = lambda i, v: 1000*v/i if i else 0
f0 = lambda x: f"{x:,.0f}"
vbig = [v for v in vend if v[2] >= 100000]
camps_big = sorted([c for c in camp if c[1] >= 500000], key=lambda c: -r1k(c[1], c[2]))
sec = dict(id='p-s8', tab='Luxury marketing', q='Which luxury marketing campaigns and vendors drove visits to Anaheim?',
  period=f"Exposures Dec 14, 2024–Sep 30, 2026 · {SRCS}", kind='News report', dateline='ANAHEIM, Calif. (Nov. 24, 2026):',
  head=f"Luxury campaigns linked to {f0(TOT['vis'])} observed visits to Anaheim",
  dek=f"38.9 million measurable impressions, or {TOT['per1k']:.1f} visits for every 1,000 impressions, from Dec 2024 to Sep 2026.",
  ans=f"Visit Anaheim's luxury campaigns reached US audiences with {f0(TOT['imp'])} measurable impressions from Dec 14, 2024 to Sep 30, 2026, followed by {f0(TOT['vis'])} observed visits to Anaheim, a {TOT['rate']:.2f}% visit rate, on average {TOT['days']} days after exposure.",
  ans_src=SRC, hv=f"{TOT['per1k']:.1f}", hl='visits per 1,000 impressions',
  nut='Attribution links marketing exposure to later visits, showing which luxury campaigns, vendors and creative brought people to Anaheim.',
  cards=[['Luxury campaigns', 'Measurable impressions', f0(TOT['imp']), 'Dec 14, 2024–Sep 30, 2026', SRCS], ['Luxury campaigns', 'Observed visits', f0(TOT['vis']), 'Visits after exposure', SRCS],
         ['Luxury campaigns', 'Visits per 1,000 impressions', f"{TOT['per1k']:.1f}", f"Visit rate {TOT['rate']:.2f}%", SRCS], ['Luxury campaigns', 'Average days from exposure to visit', f"{TOT['days']}", 'First visit after exposure', SRCS]],
  card_calc=['Reported', 'Reported', f"{f0(TOT['vis'])} ÷ {f0(TOT['imp'])} × 1,000", 'Reported'],
  feature=[{'kind': 'bars', 'title': 'Visits per 1,000 impressions by vendor and media type', 'sub': 'Vendor and media types with at least 100,000 impressions',
    'rows': [{'l': f"{v[0]}: {v[1]}", 'v': round(r1k(v[2], v[3]), 1), 't': f"{r1k(v[2], v[3]):.1f}", 'hi': i == 0} for i, v in enumerate(sorted(vbig, key=lambda v: -r1k(v[2], v[3])))], 'src': SRCS}],
  more_charts=[{'kind': 'bars', 'title': 'Observed visits by campaign, top 10', 'sub': 'Luxury campaigns, Dec 2024–Sep 2026', 'rows': [{'l': c[0], 'v': c[2], 't': f0(c[2]), 'hi': i == 0} for i, c in enumerate(sorted(camp, key=lambda c: -c[2])[:10])], 'src': SRCS},
               {'kind': 'bars', 'title': 'Visits per 1,000 impressions by campaign', 'sub': 'Campaigns with at least 500,000 impressions', 'rows': [{'l': c[0], 'v': round(r1k(c[1], c[2]), 1), 't': f"{r1k(c[1], c[2]):.1f}", 'hi': i == 0} for i, c in enumerate(camps_big)], 'src': SRCS},
               {'kind': 'bars', 'title': 'Time from exposure to visit', 'sub': 'Share of observed visits (first visit after exposure)', 'rows': [{'l': l, 'v': v, 't': f"{v:.1f}%", 'hi': v == max(x[1] for x in TIMING)} for l, v in TIMING], 'src': SRCS},
               {'kind': 'bars', 'title': 'Where converted visitors went', 'sub': 'Share of converted visitors seen in each type of area (a visitor can be seen in several)', 'rows': [{'l': l, 'v': v, 't': f"{v:.1f}%", 'hi': l == 'Hotel'} for l, v in AREAS], 'src': SRCS}],
  tables=[{'title': 'Performance by campaign', 'sub': 'Luxury campaigns, US, Dec 14, 2024–Sep 30, 2026', 'cols': [['Campaign', 0], ['Measurable impressions', 1], ['Observed visits', 1], ['Visit rate', 1], ['Visits per 1,000 impressions', 1]],
    'rows': [[c[0], f0(c[1]), f0(c[2]), f"{100*c[2]/c[1]:.2f}%" if c[1] else '0.00%', f"{r1k(c[1], c[2]):.1f}"] for c in camp], 'hi': 0, 'full': False, 'src': SRCS, 'wide': True},
    {'title': 'Performance by vendor and media type', 'sub': 'Luxury campaigns, US, Dec 14, 2024–Sep 30, 2026', 'cols': [['Vendor', 0], ['Media type', 0], ['Measurable impressions', 1], ['Observed visits', 1], ['Visit rate', 1], ['Visits per 1,000 impressions', 1]],
    'rows': [[v[0], v[1], f0(v[2]), f0(v[3]), f"{100*v[3]/v[2]:.2f}%" if v[2] else '0.00%', f"{r1k(v[2], v[3]):.1f}"] for v in vend], 'hi': -1, 'full': True, 'src': SRCS, 'wide': True}],
  info=[], notes=['Observed visits come from devices seen in Anaheim after an ad exposure (Azira attribution feed); they are a measured sample, not every visitor.',
    'A visitor exposed to more than one campaign or vendor is counted in each, so campaign and vendor rows add to more than the 583,491 total.',
    'Filters as set in Symphony: luxury campaigns only, US audiences, all metro areas, local and non-local, at least 3 days from exposure to visit.',
    'Attribution covers Anaheim visits overall, not a single submarket, so this section is the same in every Submarket view. No media spend is shown.',
    'Figures were read from the Symphony Media Attribution (Tabular) view on Nov. 24, 2026.'],
  for_ocv={'enhance': [{'tag': 'Strongest vendor', 'text': 'Adgenuity native, online video, display and retargeting returned 41.6 to 50.3 visits per 1,000 impressions, well above the 15.0 average.', 'src': SRCS},
                       {'tag': 'Strongest creative', 'text': 'Greatest Luxury of All general and online video creative (GLOA_GENERAL, 15-second and 30-second OLV) returned about 62 to 64 visits per 1,000 impressions.', 'src': SRCS}],
           'need': [{'tag': 'Watch', 'text': 'Viant display and connected TV returned under 5 visits per 1,000 impressions on more than 4.5 million impressions.', 'src': SRCS}]},
  cc=[{'type': 'Explanation', 'point': 'Visits per 1,000 impressions compares efficiency; total visits shows reach. Large campaigns can rank high on one and low on the other.', 'solution': None, 'src': SRCS}],
  calc_steps=[['Visits per 1,000 impressions', f"{f0(TOT['vis'])} ÷ {f0(TOT['imp'])} × 1,000", f"{TOT['per1k']:.1f}", SRCS]],
  details=[{'k': 'What', 'fig': f"{len(camp)} campaigns", 'fig_l': f"{len(set(v[0] for v in vend))} vendors", 'text': 'Greatest Luxury of All, FY26 Luxury and Modern Luxury campaigns.', 'src': SRCS},
           {'k': 'When', 'fig': 'Dec 2024–Sep 2026', 'fig_l': 'exposure dates', 'text': 'Exposures from Dec 14, 2024 to Sep 30, 2026.', 'src': SRCS}])
json.dump(sec, open('sec8.json', 'w'), ensure_ascii=False)
print(sec['head'], [r['l'] for r in sec['feature'][0]['rows']][:3])
