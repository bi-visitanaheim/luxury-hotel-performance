/* Anaheim Luxury Hotel Performance: BI Pulse engine (dynamic dates).
   Every hotel figure is worked out in this script from the monthly CoStar export (all fields, data through Oct. 2026)
   for the latest 12 months (fixed) and the Submarket picked in the header, compared with the same months a year earlier.
   Symphony attribution figures are fixed totals for Dec 14, 2024–Sep 30, 2026 (the window set in Symphony). */
var SMG, DATA, DQ, ATTACH = { deck: '', pdf: '' }, PDFMAP = { n: 0, sections: [] }, IMGS = {}, RECS = [], RECS_T = [];
(function () {
  const RAW = __RAW__, FIX = __FIX__;
  const store = { get(k) { try { return JSON.parse(localStorage.getItem('va-lux-' + k)); } catch (_) { return null; } }, set(k, v) { try { localStorage.setItem('va-lux-' + k, JSON.stringify(v)); } catch (_) {} } };
  const MON = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'], MONL = ['January','February','March','April','May','June','July','August','September','October','November','December'];
  const APM = ['Jan.','Feb.','March','April','May','June','July','Aug.','Sept.','Oct.','Nov.','Dec.'];
  const MKT = { dl: 'Disneyland submarket', an: 'Anaheim submarket', both: 'Both submarkets combined' };
  const SUBS = { dl: ['D'], an: ['A'], both: ['A', 'D'] };
  const TIERS = ['All', 'Luxury & Upper Upscale', 'Upscale', 'Upscale & Upper Midscale', 'Upper Midscale'];
  const TL = { 'All': 'All hotels', 'Luxury & Upper Upscale': 'Luxury and upper upscale', 'Upscale': 'Upscale', 'Upscale & Upper Midscale': 'Upscale and upper midscale', 'Upper Midscale': 'Upper midscale' };
  const L = 'Luxury & Upper Upscale';
  // ---- raw index
  const F = RAW.F, IDX = new Map(), MONTHS = [...new Set(RAW.rows.map(r => r[2]))].sort();
  for (const r of RAW.rows) { const o = {}; F.forEach((f, i) => { o[f] = r[3 + i]; }); IDX.set(r[0] + '|' + r[1] + '|' + r[2], o); }
  const FIRST = MONTHS[12], LAST = MONTHS[MONTHS.length - 1];          // first month with a year-earlier month
  const SEL = MONTHS.filter(m => m >= FIRST);
  // ---- helpers
  const ml = m => MON[+m.slice(5) - 1] + ' ' + m.slice(0, 4);
  const pm = (m, k = 1) => (+m.slice(0, 4) - k) + m.slice(4);
  const add = (m, n) => { let y = +m.slice(0, 4), mo = +m.slice(5) - 1 + n; y += Math.floor(mo / 12); mo = ((mo % 12) + 12) % 12; return y + '-' + String(mo + 1).padStart(2, '0'); };
  const span = (a, b) => MONTHS.filter(m => m >= a && m <= b);
  const c2 = v => '$' + v.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const c0 = v => '$' + Math.round(v).toLocaleString('en-US');
  const n0 = v => Math.round(v).toLocaleString('en-US');
  const money = v => Math.abs(v) >= 1e9 ? '$' + (v / 1e9).toFixed(2) + 'B' : '$' + (v / 1e6).toFixed(1) + 'M';
  const sg = v => v > 0 ? '+' : v < 0 ? '−' : '';
  const pct = v => sg(v) + Math.abs(v).toFixed(1) + '%';
  const pts = v => sg(v) + Math.abs(v).toFixed(1) + ' points';
  const ch = (v, k) => v == null ? '—' : { t: k === 'pts' ? pts(v) : pct(v), d: v > 0 ? 1 : v < 0 ? -1 : 0 };
  const up = v => v > 0 ? 'up' : 'down';
  const SRC = 'CoStar (STR), Orange County CA market, Anaheim and Disneyland submarkets, data through Oct. 2026';
  const SRCS = 'CoStar (STR), data through Oct. 2026';
  // ---- range from store / URL
  const qp = new URLSearchParams(location.search);
  const qm = qp.get('submarket');
  const mkt = MKT[qm] ? qm : 'dl';
  const rg = { from: add(LAST, -11), to: LAST };   // fixed reporting window: latest 12 months vs. the same months a year earlier
  const W = span(rg.from, rg.to), WP = W.map(m => pm(m)), WPP = W.map(m => pm(m, 2));
  const hasPP = WPP.every(m => MONTHS.includes(m));
  const PL = W.length === 1 ? ml(W[0]) : ml(W[0]) + '–' + ml(W[W.length - 1]);
  const PPL = W.length === 1 ? ml(WP[0]) : ml(WP[0]) + '–' + ml(WP[WP.length - 1]);
  const P = PL + ' vs. ' + PPL;
  // ---- series builder (sums additive fields across the view's submarkets)
  function mrow(v, tier, m) {
    const rs = SUBS[v].map(s => IDX.get(s + '|' + tier + '|' + m));
    if (rs.some(r => !r)) return null;
    const o = { month: m, perf: rs.every(r => r.revenue != null) };
    if (o.perf) { ['revenue', 'demand', 'supply'].forEach(f => { o[f] = rs.reduce((a, r) => a + r[f], 0); }); o.adr = o.revenue / o.demand; o.occ = 100 * o.demand / o.supply; o.revpar = o.revenue / o.supply; }
    ['hotels', 'rooms', 'rooms_uc', 'rooms_opened_12mo', 'sales_volume_12mo', 'transactions_12mo', 'asset_value'].forEach(f => { const vs = rs.map(r => r[f]); o[f] = vs.every(x => x == null) ? null : vs.reduce((a, x) => a + (x || 0), 0); });
    if (rs.length === 1) { o.price = rs[0].sale_price_room; o.cap = rs[0].cap_rate; } else { o.price = o.asset_value && o.rooms ? o.asset_value / o.rooms : null; o.cap = null; }
    return o;
  }
  const S = (v, tier) => { const o = {}; MONTHS.forEach(m => { o[m] = mrow(v, tier, m); }); return o; };
  function agg(sr, ms) { const rs = ms.map(m => sr[m]); if (rs.some(r => !r || !r.perf)) return null; const a = { revenue: 0, demand: 0, supply: 0 }; rs.forEach(r => { a.revenue += r.revenue; a.demand += r.demand; a.supply += r.supply; }); a.adr = a.revenue / a.demand; a.occ = 100 * a.demand / a.supply; a.revpar = a.revenue / a.supply; return a; }
  const gr = (a, b) => a && b ? { revpar: 100 * (a.revpar / b.revpar - 1), adr: 100 * (a.adr / b.adr - 1), occ: a.occ - b.occ, rev: 100 * (a.revenue / b.revenue - 1), dem: 100 * (a.demand / b.demand - 1) } : null;
  const mchg = (sr, m, f = 'revpar') => sr[m] && sr[pm(m)] && sr[m].perf && sr[pm(m)].perf ? 100 * (sr[m][f] / sr[pm(m)][f] - 1) : null;
  const DL = 'ANAHEIM, Calif. (Nov. 24, 2026):';
  const PERIOD = P + ' · ' + SRCS;

  function buildView(v) {
    const mk = { dl: 'Disneyland submarket', an: 'Anaheim submarket', both: 'Anaheim and Disneyland submarkets combined' }[v];
    const endM = W[W.length - 1];
    const LS = S('dl', L), la2 = agg(LS, W), la1 = agg(LS, WP), lg = gr(la2, la1), lgp = hasPP ? gr(la1, agg(LS, WPP)) : null;
    const VS = { dl: S('dl', 'All'), an: S('an', 'All'), both: S('both', 'All') };
    const B = {}; ['dl', 'an', 'both'].forEach(k => { B[k] = { a: agg(VS[k], W), p: agg(VS[k], WP) }; B[k].g = gr(B[k].a, B[k].p); });
    const NM = { dl: 'All hotels, Disneyland submarket', an: 'All hotels, Anaheim submarket', both: 'All hotels, both submarkets combined' };
    const bm = B[v];
    const upN = W.filter(m => mchg(LS, m) > 0).length;
    const secs = [];
    // ---- 1. Luxury hotel performance (Greg's question), with the selected submarket as benchmark
    const benchRows = [['Luxury and upper upscale, Disneyland submarket', la2, la1, lg]].concat(['dl', 'an', 'both'].map(k => [NM[k], B[k].a, B[k].p, B[k].g]));
    const ADU = agg(S('dl', 'Upscale'), W), ADUp = agg(S('dl', 'Upscale'), WP), AAU = agg(S('an', 'Upscale'), W), AAUp = agg(S('an', 'Upscale'), WP);
    const tierRows = [['Luxury and upper upscale (Disneyland)', la2, lg], ['Upscale (Disneyland)', ADU, gr(ADU, ADUp)], ['Upscale (Anaheim)', AAU, gr(AAU, AAUp)], [NM.dl.replace('All hotels, ', 'All hotels (').replace(' submarket', ')'), B.dl.a, B.dl.g], ['All hotels (Anaheim)', B.an.a, B.an.g], ['All hotels (both combined)', B.both.a, B.both.g]];
    secs.push({ id: 'p-s1', tab: 'Luxury hotels', q: 'How have luxury hotels performed?', period: PERIOD + ' · luxury: Disneyland submarket', kind: 'News report', dateline: DL,
      head: `Luxury hotel revenue per room ${up(lg.revpar)} ${Math.abs(lg.revpar).toFixed(1)}% in ${PL}`,
      dek: `${c2(la2.revpar)} per available room, ${c2(la2.revpar - bm.a.revpar)} more than the average hotel in the ${{ dl: 'Disneyland submarket', an: 'Anaheim submarket', both: 'two submarkets combined' }[v]}.`,
      ans: `Luxury and upper upscale hotels earned ${c2(la2.revpar)} in revenue per available room in ${PL}, ${up(lg.revpar)} ${Math.abs(lg.revpar).toFixed(1)}% from the same months a year earlier, on an average nightly rate of ${c2(la2.adr)} (${pct(lg.adr)}) and occupancy of ${la2.occ.toFixed(1)}% (${pts(lg.occ)}). ${NM[v]}: ${c2(bm.a.revpar)} (${pct(bm.g.revpar)}).`,
      ans_src: SRC, hv: pct(lg.revpar), hl: 'luxury revenue per available room vs. a year earlier',
      nut: 'Luxury and upper upscale hotels in the Disneyland submarket are the only luxury group CoStar publishes for Anaheim; all-hotel figures for the selected submarket give the benchmark.',
      cards: [['Luxury and upper upscale', 'Revenue per available room', c2(la2.revpar), `${pct(lg.revpar)} vs. ${c2(la1.revpar)} a year earlier`, SRCS],
        ['Luxury and upper upscale', 'Average nightly rate', c2(la2.adr), `${pct(lg.adr)} vs. ${c2(la1.adr)} a year earlier`, SRCS],
        ['Luxury and upper upscale', 'Occupancy', la2.occ.toFixed(1) + '%', `${pts(lg.occ)} vs. ${la1.occ.toFixed(1)}% a year earlier`, SRCS],
        ['Luxury and upper upscale', 'Room revenue', money(la2.revenue), `${pct(lg.rev)} · ${n0(la2.demand)} rooms sold`, SRCS]],
      card_calc: [`${money(la2.revenue)} ÷ ${n0(la2.supply)} rooms available`, `${money(la2.revenue)} ÷ ${n0(la2.demand)} rooms sold`, `${n0(la2.demand)} ÷ ${n0(la2.supply)}`, `Sum of ${W.length} months`],
      feature: [{ kind: 'line', title: 'Luxury revenue per available room by month', sub: `Luxury and upper upscale, Disneyland submarket, ${PL}, with the same month a year earlier`, x: W.map(ml), yfmt: { pre: '$', dec: 0 },
        series: [{ name: 'Selected months', v: W.map(m => +LS[m].revpar.toFixed(2)), focal: true }, { name: 'Year earlier', v: W.map(m => +LS[pm(m)].revpar.toFixed(2)) }], src: SRCS }],
      more_charts: [{ kind: 'bars', title: 'Revenue per available room: luxury vs. other hotels', sub: PL, rows: tierRows.map(([n, a], i) => ({ l: n, v: +a.revpar.toFixed(2), t: c2(a.revpar), hi: i === 0 })), src: SRCS },
        { kind: 'bars', title: 'Luxury change by month vs. a year earlier', sub: `Revenue per available room; ${upN} of ${W.length} months were up`, rows: W.map(m => ({ l: ml(m), v: +mchg(LS, m).toFixed(1), t: pct(mchg(LS, m)), hi: m === endM })), src: SRCS }],
      tables: [{ title: 'Luxury and benchmarks', sub: P, cols: [['Hotels', 0], ['Average nightly rate', 1], ['Occupancy', 1], ['Revenue per available room', 1], ['Change vs. a year earlier', 1], ['Room revenue', 1]],
        rows: benchRows.map(([n, a, p, g]) => [n, c2(a.adr), a.occ.toFixed(1) + '%', c2(a.revpar), ch(g.revpar), money(a.revenue)]), hi: 0, full: true, src: SRCS, wide: true },
        { title: 'Luxury and upper upscale by month, past two years', sub: 'Disneyland submarket, ' + ml(add(LAST, -23)) + '–' + ml(LAST), cols: [['Month', 0], ['Average nightly rate', 1], ['Occupancy', 1], ['Revenue per available room', 1], ['Change vs. a year earlier', 1], ['Room revenue', 1], ['Rooms sold', 1]],
        rows: span(add(LAST, -23), LAST).reverse().map(m => [ml(m), c2(LS[m].adr), LS[m].occ.toFixed(1) + '%', c2(LS[m].revpar), ch(mchg(LS, m)), money(LS[m].revenue), n0(LS[m].demand)]), hi: 0, full: false, src: SRCS, wide: true }],
      info: [], notes: ['CoStar does not publish luxury hotels on their own, so luxury is shown with upper upscale; it is published only for the Disneyland submarket.', 'Disneyland-submarket upper upscale on its own is left out so the suppressed luxury tier cannot be worked out by subtraction.', 'Totals add up monthly room revenue, rooms sold and rooms available for the 12 months, then divide. Combined figures add both submarkets.'],
      for_ocv: { enhance: [{ tag: 'Rate and demand', text: `Average nightly rate ${pct(lg.adr)} and occupancy ${pts(lg.occ)}` + (lgp ? `; the year before, revenue per available room was ${pct(lgp.revpar)}.` : '.'), src: SRCS }],
        need: [{ tag: 'Latest month', text: `${ml(endM)} luxury revenue per available room was ${pct(mchg(LS, endM))} vs. ${ml(pm(endM))}.`, src: SRCS }] },
      calc_steps: [['Room revenue', `Sum of ${W.length} months`, money(la2.revenue), SRCS], ['Rooms available', `Sum of ${W.length} months`, n0(la2.supply), SRCS], ['Revenue per available room', `${money(la2.revenue)} ÷ ${n0(la2.supply)}`, c2(la2.revpar), SRCS], ['Change vs. a year earlier', `${c2(la2.revpar)} ÷ ${c2(la1.revpar)} − 1`, pct(lg.revpar), SRCS]],
      details: [{ k: 'Who', fig: n0(IDX.get('D|' + L + '|' + endM).hotels) + ' hotels', fig_l: n0(IDX.get('D|' + L + '|' + endM).rooms) + ' rooms', text: 'Luxury and upper upscale hotels in CoStar\'s Disneyland submarket.', src: SRCS }, { k: 'When', fig: PL, fig_l: W.length + ' months', text: 'Latest 12 months of CoStar data, compared with the same months a year earlier.', src: SRCS }],
      _g: lg.revpar, _auto: true });
    // ---- 2. Supply and value (as of the last selected month)
    const Lx = mrow(v === 'an' ? 'dl' : v, L, endM), Ax = mrow(v, 'All', endM), LxD = mrow('dl', L, endM);
    const pr = W.map(m => mrow('dl', L, m).price);
    const supT = TIERS.map(t => [t, mrow(v, t, endM)]).filter(([t, o]) => o && o.rooms);
    secs.push({ id: 'p-s2', tab: 'Supply and value', q: 'How many luxury rooms are there, is more coming, and what are they worth?', period: 'As of ' + ml(endM) + ' · ' + SRCS + ' (values are CoStar estimates)', kind: 'News report', dateline: DL,
      head: `${n0(LxD.rooms_uc || 0)} luxury and upper upscale rooms under construction`,
      dek: `${n0(LxD.hotels)} hotels with ${n0(LxD.rooms)} rooms in the Disneyland submarket as of ${ml(endM)}; CoStar values them at about ${c0(LxD.price)} per room.`,
      ans: `As of ${ml(endM)}, the Disneyland submarket has ${n0(LxD.hotels)} luxury and upper upscale hotels with ${n0(LxD.rooms)} rooms, and ${n0(LxD.rooms_uc || 0)} more rooms are under construction. CoStar estimates their value at about ${c0(LxD.price)} per room (cap rate ${LxD.cap.toFixed(2)}%). ${NM[v]}: ${n0(Ax.hotels)} hotels, ${n0(Ax.rooms)} rooms.`,
      ans_src: SRC, hv: n0(LxD.rooms_uc || 0) + ' rooms', hl: 'luxury rooms under construction', nut: 'New rooms add capacity the market must fill, and value per room shows how investors price the area\'s luxury hotels.',
      cards: [['Luxury and upper upscale', 'Rooms', n0(LxD.rooms), n0(LxD.hotels) + ' hotels, as of ' + ml(endM), SRCS], ['Luxury and upper upscale', 'Rooms under construction', n0(LxD.rooms_uc || 0), 'Opened in last 12 months: ' + n0(LxD.rooms_opened_12mo || 0), SRCS],
        ['Luxury and upper upscale', 'Estimated value per room', c0(LxD.price), `${pct(100 * (pr[pr.length - 1] / pr[0] - 1))} since ${ml(W[0])}`, 'CoStar estimate'], [NM[v].replace('All hotels, ', 'All hotels: '), 'Rooms', n0(Ax.rooms), n0(Ax.hotels) + ' hotels', SRCS]],
      card_calc: [], feature: [{ kind: 'line', title: 'Estimated value per luxury room by month', sub: 'Luxury and upper upscale, Disneyland submarket, ' + PL, x: W.map(ml), yfmt: { pre: '$', dec: 0 }, series: [{ name: 'Per room', v: pr.map(x => Math.round(x)), focal: true }], src: 'CoStar estimate' }],
      more_charts: [{ kind: 'bars', title: 'Rooms by tier', sub: `As of ${ml(endM)}, ${mk}`, rows: supT.slice().sort((a, b) => b[1].rooms - a[1].rooms).map(([t, o]) => ({ l: TL[t], v: o.rooms, t: n0(o.rooms), hi: t === L })), src: SRCS }],
      tables: [{ title: 'Supply, pipeline and value by tier', sub: `As of ${ml(endM)}, ${mk}`, cols: [['Tier', 0], ['Hotels', 1], ['Rooms', 1], ['Under construction', 1], ['Opened, 12 months', 1], ['Value per room (est.)', 1], ['Cap rate (est.)', 1]],
        rows: supT.map(([t, o]) => [TL[t], n0(o.hotels), n0(o.rooms), n0(o.rooms_uc || 0), n0(o.rooms_opened_12mo || 0), o.price ? c0(o.price) : '—', o.cap ? o.cap.toFixed(2) + '%' : '—']), hi: supT.findIndex(([t]) => t === L), full: true, src: SRCS }],
      info: [], notes: ['Counts are as of October 2026.', 'Value per room and cap rate are CoStar model estimates, not recorded sales.' + (v === 'both' ? ' Combined value per room is total estimated asset value ÷ total rooms; cap rates are not combined.' : '')], details: [], _g: -999, _auto: false });

    // 8 and 9: Symphony (fixed window)
    const fixNote = 'Symphony figures are totals for Dec 14, 2024–Sep 30, 2026, the window set in Symphony.';
    const s8 = JSON.parse(JSON.stringify(FIX.s8)); s8.id = 'p-s3'; s8.notes = [fixNote].concat(s8.notes); s8.next = null; secs.push(Object.assign(s8, { _g: -999, _auto: false }));
    const s9 = JSON.parse(JSON.stringify(FIX.s9[v])); s9.id = 'p-s4'; s9.notes = [fixNote.replace('Symphony figures are totals', 'both sources are lined up on the campaign window,').replace(', the window set in Symphony.', '.')].concat(s9.notes); secs.push(Object.assign(s9, { _g: -999, _auto: false }));
    const s10 = JSON.parse(JSON.stringify(FIX.s10)); s10.id = 'p-s5'; secs.push(Object.assign(s10, { _g: -999, _auto: false }));
    secs.forEach((s, i) => { s.next = i + 1 < secs.length ? { id: secs[i + 1].id, tab: secs[i + 1].tab, bridge: secs[i + 1].q } : null; });
    const autoId = secs.filter(s => s._auto).reduce((a, s) => s._g > a._g ? s : a).id;
    const mkSent = 'Luxury campaigns delivered 38,888,132 measurable impressions and 583,491 observed visits to Anaheim from Dec 2024 to Sep 2026 (15.0 visits per 1,000 impressions).';
    const mainFor = s => {
      const c = (s.feature || [])[0]; let rows_, title, src;
      if (!c) { rows_ = s.cards.map((x, i) => [x[1], 1, x[2], i === 0]); title = s.tab; src = SRCS; }
      else if (c.kind === 'bars') { rows_ = c.rows.slice(0, 12).map(r => [r.l, r.v, r.t, r.hi]); title = c.title; src = c.src; }
      else { const sv = c.series[0].v, pre = c.yfmt.pre || '', suf = c.yfmt.suf || ''; const k = Math.min(6, sv.length); rows_ = c.x.slice(-k).map((n, i) => [n, sv[sv.length - k + i], pre + Math.round(sv[sv.length - k + i]).toLocaleString('en-US') + suf, i === k - 1]); title = c.title + (k > 1 ? ', last ' + k + ' months' : ''); src = c.src; }
      const others = secs.filter(x => x.id !== s.id && x._auto).slice(0, 2);
      return { head: s.head, dek: s.dek, lede: s.ans, paras: [s.nut, others.map(o => o.ans).join(' ') + (['p-s3', 'p-s4', 'p-s5'].includes(s.id) ? '' : ' ' + mkSent)], stats: s.cards.slice(0, 4).map(x => [x[2], x[1] + ', ' + x[0], x[4]]), stat_calc: [], chart: { title, src, rows: rows_ }, srcs: [SRC, 'Symphony media attribution (Azira), US, Dec 2024–Sep 2026'] };
    };
    const mains = {}; secs.forEach(s => { mains[s.id] = mainFor(s); });
    const topic = id => ({ 'p-s2': 'Hotels', 'p-s3': 'Marketing', 'p-s4': 'Marketing', 'p-s5': 'Marketing' }[id] || 'Hotels');
    const items = secs.map((s, k) => { const c = (s.feature || [])[0]; return { id: s.id === 'p-s5' ? 'q9' : 'q' + (k + 1), topic: topic(s.id), q: s.q, a: s.ans, key: s.hv, key_l: s.hl, geo: s.cards.map(x => [x[0], x[2], x[3], x[4]]), viz: c && c.kind === 'bars' ? { kind: 'bars', title: c.title, rows: c.rows.slice(0, 8) } : null, how: (s.calc_steps || []).map(r => `${r[0]}: ${r[1]} = ${r[2]}.`).join(' '), caveat: s.notes.join(' '), files: [], go: s.id, links: [] }; });
    { const s3 = secs.find(s => s.id === 'p-s3'), vt = s3.tables.find(t => t.title === 'Performance by vendor and media type'), ct = s3.tables.find(t => t.title === 'Performance by campaign');
      items.push({ id: 'q5', topic: 'Marketing', q: 'Which vendors and media types drove the most visits per impression?', a: 'Adgenuity was strongest: its display, retargeting, online video and native placements returned 41.6 to 50.3 visits per 1,000 impressions, against a 15.0 average. Viant display and connected TV were weakest, under 5 per 1,000.', key: '50.3', key_l: 'best vendor: visits per 1,000 impressions (Adgenuity display)', geo: vt.rows.filter(r => +r[2].replace(/,/g, '') >= 100000).map(r => [r[0] + ': ' + r[1], r[5], r[3] + ' visits', 'Symphony media attribution']), viz: { kind: 'bars', title: s3.feature[0].title, rows: s3.feature[0].rows.slice(0, 8) }, how: 'Visits per 1,000 impressions = observed visits ÷ measurable impressions × 1,000.', caveat: 'Visitors exposed to more than one vendor are counted under each.', files: [], go: 'p-s3', links: [] });
      items.push({ id: 'q6', topic: 'Marketing', q: 'Which luxury campaigns and creative performed best?', a: 'Greatest Luxury of All general and online video creative returned about 62 to 64 visits per 1,000 impressions. The Disney Family and Chef versions drew the most visits, about 102,000 each. The largest campaigns by reach were Greatest Luxury of All New Visitors and Past Visitors, at about 15.5 visits per 1,000 impressions.', key: '102,050', key_l: 'most visits from one campaign (Greatest Luxury of All, Disney Family)', geo: ct.rows.slice(0, 10).map(r => [r[0], r[2] + ' visits', r[4] + ' per 1,000 impressions', 'Symphony media attribution']), viz: { kind: 'bars', title: s3.more_charts[0].title, rows: s3.more_charts[0].rows.slice(0, 8) }, how: 'Visits per 1,000 impressions = observed visits ÷ measurable impressions × 1,000.', caveat: 'Visitors exposed to more than one campaign are counted under each.', files: [], go: 'p-s3', links: [] });
      const cs = s3.cards;
      { const A = { q1: 'Luxury and upper upscale hotels (Disneyland submarket, 22 hotels, 10,058 rooms) earned $250.78 in revenue per available room (RevPAR) from Nov 2025 to Oct 2026, up 10.4% from a year earlier. Average nightly rate was $315.07 (up 4.1%) and occupancy 79.6% (up 4.5 points). For comparison, all hotels earned $200.25 in the Disneyland submarket (up 8.4%), $93.41 in the Anaheim submarket (up 5.8%) and $178.49 across both (up 8.4%).',
        q2: '496 luxury and upper upscale rooms are under construction, on top of 10,058 rooms in 22 hotels in the Disneyland submarket today. CoStar estimates the group\'s value at about $386,000 per room.',
        q3: '38.9 million measurable impressions, followed by 583,491 observed visits to Anaheim (15.0 per 1,000 impressions). Adgenuity was the strongest vendor (41.6 to 50.3 visits per 1,000). The Greatest Luxury of All general and online video creative returned about 62 to 64 per 1,000.',
        q4: 'Over the same 22 months as the campaigns (Dec 2024 to Sep 2026), luxury RevPAR was up 5.2% from a year earlier, at $237.56. This shows the two side by side, not cause and effect.' };
      const Q = { q3: 'Which luxury campaigns and vendors drove visits? (Symphony, US, Dec 2024 to Sep 2026)', q4: 'How did marketing line up with hotel results?' };
      items.forEach(it => { if (A[it.id]) it.a = A[it.id]; if (Q[it.id]) it.q = Q[it.id]; }); }
      items.push({ id: 'q7', topic: 'Marketing', q: 'How do visits per 1,000 impressions for luxury campaigns compare with all paid media?', a: 'Luxury campaigns returned 15.0 visits per 1,000 impressions, compared with 9.8 for all paid media: 5.2 more, or about 1.5 times the rate. Visit rate: 1.50% vs. 0.98%.', key: '15.0 vs. 9.8', key_l: 'visits per 1,000 impressions, luxury vs. all paid media', geo: cs.slice(0, 3).map(x => [x[0], x[2], x[3], x[4]]), viz: { kind: 'bars', title: s3.feature[0].title, rows: s3.feature[0].rows }, how: 'Visits per 1,000 impressions = observed visits ÷ measurable impressions × 1,000. Luxury: 583,491 ÷ 38,888,132 × 1,000 = 15.0. All paid media: 1,511,348 ÷ 154,495,236 × 1,000 = 9.8.', caveat: 'All paid media is every campaign in Symphony Media Attribution with the same filters, including the luxury campaigns.', files: [], go: 'p-s3', links: [] });
      items.push({ id: 'q8', topic: 'Marketing', q: 'How do days from exposure to visit for luxury campaigns compare with all paid media?', a: 'About the same: luxury visitors arrived on average 42.7 days after exposure, compared with 42.2 days for all paid media, half a day longer. The timing mix is close too: 30.6% of luxury visits came within 14 days, vs. 31.8% for all paid media.', key: '42.7 vs. 42.2', key_l: 'average days from exposure to visit, luxury vs. all paid media', geo: cs.slice(3, 6).map(x => [x[0], x[2], x[3], x[4]]), viz: null, how: 'Average days from exposure to the first visit after exposure, as reported by Symphony.', caveat: 'Only visits at least 3 days after exposure are counted, in both groups.', files: [], go: 'p-s3', links: [] }); }
    items.push({ id: 'q99', topic: 'About the data', q: 'What periods and filters does this use?', a: 'Hotel figures cover Nov 2025–Oct 2026, each compared with the same months a year earlier, with monthly detail and the year before in the tables. Marketing figures cover Dec 2024–Sep 2026, the window set in Symphony. Submarket switches the hotel benchmark between the Anaheim submarket, the Disneyland submarket and both combined.', key: PL, key_l: 'months now selected', geo: [], viz: null, how: 'Totals add up monthly room revenue, rooms sold and rooms available, then divide.', caveat: 'Luxury performance exists only for the Disneyland submarket.', files: [], go: 'p-s1', links: [] });
    secs.forEach(s => { delete s._g; delete s._auto; });
    return { secs, mains, autoId, ask: { items, order: ['Hotels', 'Marketing', 'About the data'], core: ['q1', 'q2', 'q3', 'q4', 'q9'], compare: null, mix: null }, takeaways: secs.map(s => s.head + '. (Source: ' + (s.id === 'p-s3' ? 'Symphony media attribution, Dec 2024–Sep 2026' : s.id === 'p-s4' ? 'CoStar and Symphony, Dec 2024–Sep 2026' : SRCS) + ')') };
  }

  const V = buildView(mkt), secs = V.secs;
  const want = qp.get('hl') || store.get('hl'), lead = secs.some(s => s.id === want) ? want : V.autoId, LS = secs.find(s => s.id === lead);
  DQ = FIX.common.DQ.concat(['Hotel figures cover ' + PL + ', compared with the same months a year earlier; marketing figures cover Dec 2024–Sep 2026.']);
  RECS_T = [['No recommendations in this edition. This dashboard reports CoStar and Symphony figures only.', 'Visit Anaheim BI', '—', '—', '—']];
  RECS = RECS_T.map(r => r[0]);
  DATA = { title: 'Anaheim Luxury Hotel Performance', asof: 'Data through Oct. 2026 · ' + MKT[mkt], range: PL, rangeS: PL, P, lead, autoId: V.autoId, hlLabel: LS.tab, main: V.mains[lead], sections: secs, template: false, sample: false,
    takeaways: V.takeaways, sources: FIX.common.sources, prepared: 'Nov. 24, 2026', register: FIX.common.register, schedule: FIX.common.schedule,
    ask: V.ask, lib: { files: [], links: [], topics: [], asof: '' }, tags: [], stories: {} };
  SMG = { template: false, sample: false, AVAIL: SEL.length, MON, MONL, APM, autoId: V.autoId, lead, labels: Object.fromEntries(secs.map(s => [s.id, s.tab])),
    store, mkt, MKT, range: rg, months: SEL, ml, add, LAST, PL, P,
    setLead(id) { store.set('hl', id === 'auto' ? null : id); if (id === 'auto') qp.delete('hl'); else qp.set('hl', id); location.search = qp.toString(); },
    setMkt(m) { store.set('mkt', m); qp.set('submarket', m); location.search = qp.toString(); },
    setRange(from, to) { store.set('range', { from, to }); location.reload(); } };
})();
