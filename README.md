# Anaheim Luxury Hotel Performance

A Visit Anaheim Business Intelligence (BI Pulse) dashboard that answers the City of Garden Grove's request for luxury hotel data from the past two years. It also covers the Symphony luxury campaign attribution that the CMO asked to include.

Prepared by Visit Anaheim Business Intelligence, Nov. 24, 2026.

## What it answers

| Section | Question | Source and period |
|---|---|---|
| Luxury hotels | How have luxury hotels performed? | CoStar (STR), Nov 2025–Oct 2026 vs. the same months a year earlier; monthly table covers Nov 2024–Oct 2026 |
| Supply and value | How many luxury rooms are there, is more coming, and what are they worth? | CoStar (STR), as of Oct 2026 (values are CoStar estimates) |
| Luxury marketing | Which luxury campaigns and vendors drove visits to Anaheim? | Symphony media attribution (Azira), US, exposures Dec 14, 2024–Sep 30, 2026 |
| Marketing and hotels | How did luxury marketing line up with luxury hotel results over the same months? | CoStar and Symphony, Dec 2024–Sep 2026 |

The page also has an Overview (BI Pulse Summary and key takeaways), Questions answered, and Sources (methods, definitions and data notes).

### Headline figures

- Luxury and upper upscale hotels, Disneyland submarket (22 hotels, 10,058 rooms): revenue per available room (RevPAR) was $250.78 for Nov 2025–Oct 2026, up 10.4%.
- All hotels, Nov 2025–Oct 2026: Disneyland submarket $200.25 (up 8.4%), Anaheim submarket $93.41 (up 5.8%), both combined $178.49 (up 8.4%).
- 496 luxury and upper upscale rooms are under construction.
- Luxury campaigns: 38,888,132 measurable impressions and 583,491 observed visits (15.0 per 1,000 impressions).

## Using the page

- **Submarket** (header): switches the hotel benchmark between the Disneyland submarket, the Anaheim submarket, or both combined. The choice is kept in the address, e.g. `?submarket=an`.
- **Highlight** (Overview): picks which section leads the BI Pulse Summary. It is also kept in the address, e.g. `?hl=p-s3`.
- **Export**: Doc (Word), Slides (PowerPoint), Design (PDF or image) and Data (Excel or CSV), built from the page in the browser. The "full report" PDF/deck option is not built for this edition.
- Every card, chart and table row opens the figures behind it.

## Data notes

- CoStar does not publish the luxury tier on its own. It is reported combined with upper upscale, and only for the Disneyland submarket.
- Disneyland-submarket upper upscale on its own is left out, so the suppressed luxury tier can't be worked out by subtraction.
- 12-month totals add up monthly room revenue, rooms sold and rooms available, then divide. For each single submarket they match CoStar's own 12-month and year-to-date figures. Combined figures add both submarkets.
- Symphony figures were read from the Media Attribution (Tabular) view on Nov. 24, 2026, with luxury campaigns selected, US audiences, and at least 3 days from exposure to visit. A visitor who saw more than one campaign or vendor is counted under each, so the rows add up to more than the total. No media spend is included.
- The Marketing and hotels section puts the two sources side by side. It does not show that the campaigns caused the hotel results.
- Value per room, cap rate and asset value are CoStar model estimates.

## Repository layout

```
index.html                         The dashboard (single self-contained page, fonts embedded)
vercel.json                        Static hosting settings
data/costar_monthly_full.json      CoStar monthly rows used by the page, Nov 2023–Oct 2026, with the script that made them
data/costar_monthly_compact.json   The same rows in the compact form embedded in index.html
data/symphony_and_text.json        Symphony attribution section and shared text embedded in index.html
scripts/build_costar_v2.py         CoStar export (.xlsx) to data/costar_monthly_full.json
scripts/symphony_attribution.py    Symphony campaign and vendor figures, as read from the dashboard
scripts/engine.js                  Page engine: builds every hotel figure from the monthly rows in the browser
scripts/wire.js                    Header wiring: Submarket picker and Highlight picker
scripts/build_data2.py, merge.py, merge2.py, assemble.py
                                   Build steps used to assemble index.html from the BI Pulse Dashboard Template
```

## Updating for a new month

1. Export the CoStar Analytic data (all fields) for the Anaheim and Disneyland submarkets.
2. Run `python3 scripts/build_costar_v2.py <export.xlsx> data/costar_monthly_full.json`, then rebuild the compact file and index.html with the scripts.
3. If campaign results change, re-read the Symphony Media Attribution (Tabular) view and update `scripts/symphony_attribution.py`.
4. Commit and push; Vercel redeploys automatically.

## Contact

Visit Anaheim Business Intelligence: bi@visitanaheim.org
