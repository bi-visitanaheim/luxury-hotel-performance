/* Edition wiring (Nov. 24, 2026): Submarket picker, labels and the Highlight picker. Runs last. */
(function () {
  if (typeof SMG === 'undefined') return;
  const setText = (sel, t) => document.querySelectorAll(sel).forEach(el => { el.textContent = t; });
  $('periodLine').textContent = 'Monthly update · Data through October 2026 · ' + SMG.MKT[SMG.mkt] + ' · ' + SMG.PL;
  setText('[data-smg="period"]', SMG.P + ' · ' + SMG.MKT[SMG.mkt]);
  setText('[data-smg="upd"]', 'Data through Oct. 2026 · Prepared Nov. 24, 2026');
  setText('[data-smg="foot"]', 'CoStar (STR), Orange County CA market, Anaheim and Disneyland submarkets, data through Oct. 2026; Symphony media attribution, Dec 2024–Sep 2026 · Prepared Nov. 24, 2026');
  setText('[data-smg="meth"]', 'Hotel figures cover ' + SMG.PL + ', each compared with the same months a year earlier. Symphony marketing figures are totals for Dec 14, 2024–Sep 30, 2026.');
  // No date filter: the reporting window is fixed, so the Showing control is removed.
  const mb = $('monthsBtn'); if (mb) mb.style.display = 'none'; const mp = $('monthsPop'); if (mp) mp.hidden = true;
  // Submarket picker
  const wrap = document.createElement('label'); wrap.className = 'ctl period mkt-ctl'; wrap.htmlFor = 'mktSel';
  wrap.innerHTML = '<span class="pl">Submarket</span> <select id="mktSel" aria-label="Submarket">' + Object.entries(SMG.MKT).map(([k, t]) => `<option value="${k}">${esc(t)}</option>`).join('') + '</select>';
  const pbf = document.querySelector('.pb-f'); pbf.insertBefore(wrap, pbf.firstChild); pbf.style.gap = '8px';
  const st0 = document.createElement('style'); st0.textContent = '.mkt-ctl{display:inline-flex;align-items:center;gap:6px;cursor:pointer}.mkt-ctl select{border:0;background:transparent;font:inherit;font-weight:700;color:inherit;cursor:pointer;max-width:240px}.mkt-ctl select:focus-visible{outline:2px solid var(--ESC1);outline-offset:2px}#presetBox .nbtn[aria-pressed="true"]{background:var(--ESC3);color:#fff;border-color:var(--ESC3)}';
  document.head.appendChild(st0);
  $('mktSel').value = SMG.mkt; $('mktSel').onchange = e => SMG.setMkt(e.target.value);
  const sel = $('annLead');
  sel.innerHTML = `<option value="auto">Auto: biggest increase (${esc(SMG.labels[SMG.autoId])})</option>` + Object.entries(SMG.labels).map(([id, t]) => `<option value="${id}">${esc(t)}</option>`).join('');
  const st = SMG.store.get('hl'); sel.value = st && SMG.labels[st] ? st : 'auto';
  sel.onchange = () => SMG.setLead(sel.value);
})();

/* Dec. 14, 2026: Luxury vs. leisure page. One card per group (total, leisure, luxury) with the main metric and its breakouts,
   then visuals that compare every measure. Select a card or bar to highlight that group in every chart. */
(function () {
  const SRC = 'Source: Tourism Economics attribution platform (04 MarCom + BI Update slide), Jan 1–Jul 31, 2026';
  const G = [
    { id: 'all', n: 'Total – all campaigns', s: 'All campaigns', d: 'Jan 1–Jul 31, 2026', imp: 25296754, vis: 348560, rate: 1.38, k: 13.8, days: 41.7, note: '+2.5 visits per 1,000 and +22.1% visit rate vs. last year' },
    { id: 'lei', n: 'Leisure – Here We Go + 100 Days', s: 'Leisure', d: 'Jan 1–Jul 31, 2026', imp: 14965245, vis: 238023, rate: 1.65, k: 16.5, days: 42.8, note: 'Here We Go 18.5 · 100 Days 14.5 (rates and days are simple averages)' },
    { id: 'lux', n: 'Luxury', s: 'Luxury', d: 'Feb 1–Jul 31, 2026', imp: 4433179, vis: 99811, rate: 2.25, k: 22.5, days: 43.9, note: '▲ +6.0 vs. leisure · ▲ +8.7 vs. all campaigns' }
  ];
  const C = [{ id: 'hwg', s: 'Here We Go', imp: 5374427, vis: 99227, rate: 1.85, k: 18.5, days: 42.9 }, { id: 'hd', s: '100 Days', imp: 9590818, vis: 138796, rate: 1.45, k: 14.5, days: 42.7 }];
  const n0 = v => v.toLocaleString('en-US');
  const M = [
    ['k', 'Visits per 1,000 impressions', v => v.toFixed(1), true],
    ['rate', 'Visit rate', v => v.toFixed(2) + '%', true],
    ['days', 'Average days from exposure to visit', v => v.toFixed(1), true],
    ['imp', 'Impressions', n0, false],
    ['vis', 'Observed visits', n0, false]
  ];
  const card = g => `<button type="button" class="lvl-c lvl-${g.id}" data-g="${g.id}" aria-pressed="false">
      <span class="lvl-h"><b>${g.n}</b><span>${g.d}</span></span>
      <span class="lvl-m"><span class="lvl-ml">Visits per 1,000 impressions</span><b class="lvl-mv">${g.k.toFixed(1)}</b>
        <span class="lvl-track"><i style="width:${(g.k / 22.5 * 100).toFixed(1)}%"></i></span></span>
      <span class="lvl-b">
        <span><span>Impressions</span><b>${n0(g.imp)}</b></span>
        <span><span>Observed visits</span><b>${n0(g.vis)}</b></span>
        <span><span>Visit rate</span><b>${g.rate.toFixed(2)}%</b></span>
        <span><span>Avg exposure to visit</span><b>${g.days.toFixed(1)} days</b></span>
      </span>
      <span class="lvl-note">${g.note}</span></button>`;
  const chart = ([key, title, fmt, withC]) => {
    const rows = G.concat(withC ? C : []);
    const mx = Math.max(...rows.map(r => r[key]));
    return `<figure class="lvl-f"><figcaption>${title}</figcaption>${rows.map(r => `<button type="button" class="lvl-r lvl-${r.id}${r.id === 'hwg' || r.id === 'hd' ? ' lvl-sub' : ''}" data-g="${r.id === 'hwg' || r.id === 'hd' ? 'lei' : r.id}">
      <span>${r.s}</span><span class="lvl-track"><i style="width:${(r[key] / mx * 100).toFixed(1)}%"></i></span><b>${fmt(r[key])}</b></button>`).join('')}</figure>`;
  };
  const share = () => {
    const seg = (l, v, cls) => `<i class="lvl-${cls}" style="width:${v}%" title="${l} ${v}%"><span>${v >= 8 ? v.toFixed(1) + '%' : ''}</span></i>`;
    const bar = (t, a, b, c) => `<div class="lvl-sh"><span>${t}</span><span class="lvl-stack">${seg('Leisure', a, 'lei')}${seg('Luxury', b, 'lux')}${seg('Other campaigns', c, 'oth')}</span></div>`;
    return `<figure class="lvl-f lvl-wide"><figcaption>Share of all impressions and observed visits</figcaption>
      ${bar('Impressions', 59.2, 17.5, 23.3)}${bar('Observed visits', 68.3, 28.6, 3.1)}
      <p class="lvl-leg"><span><i class="lvl-lei"></i>Leisure</span><span><i class="lvl-lux"></i>Luxury</span><span><i class="lvl-oth"></i>Other campaigns (total minus the three campaigns)</span></p>
      <p class="lvl-cap">Luxury drew 28.6% of observed visits from 17.5% of impressions.</p></figure>`;
  };
  const OTH = { imp: 25296754 - 14965245 - 4433179, vis: 348560 - 238023 - 99811 };
  const FOOT = { k: 'Luxury vs. leisure ▲ +6.0 (+36.4%) · Here We Go 18.5 · 100 Days 14.5', rate: 'Luxury vs. leisure ▲ +0.60 points (+36.4%) · Here We Go 1.85% · 100 Days 1.45%',
    days: 'Luxury vs. leisure ▲ +1.1 days (+2.6%) · Here We Go 42.9 · 100 Days 42.7', imp: 'Leisure had 3.4 times luxury\'s impressions', vis: 'Luxury\'s share of visits (28.6%) is well above its share of impressions (17.5%)' };
  const mcard = ([key, title, fmt]) => {
    const tot = G[0][key], add = key === 'imp' || key === 'vis';
    const subs = [['lei', 'Leisure', G[1][key]], ['lux', 'Luxury', G[2][key]]].concat(add ? [['oth', 'Other campaigns', OTH[key]]] : []);
    const mx = Math.max(tot, ...subs.map(x => x[2]));
    const note = v => add ? (v / tot * 100).toFixed(1) + '% of total' : ((v / tot - 1) * 100 > 0 ? '▲ +' : '▼ −') + Math.abs((v / tot - 1) * 100).toFixed(1) + '% vs. total';
    return `<div class="lvm"><div class="lvm-h">${title}</div><button type="button" class="lvm-t" data-g="all"><span>Total – all campaigns</span><b>${fmt(tot)}</b><span class="lvl-track"><i style="width:${(tot / mx * 100).toFixed(1)}%"></i></span></button>
      <div class="lvm-s">${subs.map(([k, n, v]) => `<button type="button" class="lvm-r lvl-${k}" data-g="${k === 'oth' ? 'all' : k}"><span>${n}</span><b>${fmt(v)}</b><em>${note(v)}</em><span class="lvl-track"><i style="width:${(v / mx * 100).toFixed(1)}%"></i></span></button>`).join('')}</div>
      <p class="lvm-f">${FOOT[key]}</p></div>`;
  };
  const HTML = `<h3>By the numbers</h3><p class="lvl-intro">Each card shows the total for all campaigns, with leisure (Here We Go + 100 Days) and luxury underneath. For impressions and visits, leisure, luxury and other campaigns add up to the total; rates and days are averages, so they do not add up. Select a row to highlight that group in every chart.</p>
    <div class="lvm-g">${M.map(mcard).join('')}</div>
    <h3 class="lvl-h3" id="p-s5-compare">Compare every measure</h3>
    <p class="lvl-leg"><span><i class="lvl-all"></i>Total – all campaigns</span><span><i class="lvl-lei"></i>Leisure</span><span><i class="lvl-lux"></i>Luxury</span><span><i class="lvl-sub-k"></i>Leisure campaigns on their own</span></p>
    <div class="lvl-grid">${M.map(chart).join('')}${share()}</div><p class="lvl-src">${SRC}. Leisure visit rate, visits per 1,000 and days are simple averages of Here We Go and 100 Days, as on the slide.</p>`;
  const CSS = `#p-s5 .lvl-intro{margin:0 0 12px}
#p-s5 .lvm-g{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}@media (max-width:1000px){#p-s5 .lvm-g{grid-template-columns:repeat(2,minmax(0,1fr))}}@media (max-width:640px){#p-s5 .lvm-g{grid-template-columns:1fr}}
#p-s5 .lvm{background:var(--surface-card);border:2px solid var(--grid);border-radius:12px;overflow:hidden;display:flex;flex-direction:column}
#p-s5 .lvm-h{background:#125C60;color:#fff;font-weight:750;padding:9px 14px}
#p-s5 .lvm-t,#p-s5 .lvm-r{display:grid;grid-template-columns:1fr auto;column-gap:8px;width:100%;text-align:left;background:none;border:0;font:inherit;color:var(--ink);cursor:pointer}
#p-s5 .lvm-t{padding:10px 14px 8px;border-bottom:1px solid var(--grid)}
#p-s5 .lvm-t span:first-child{grid-column:1/-1;font-weight:700;font-size:13px;color:var(--heading)}
#p-s5 .lvm-t b{grid-column:1/-1;font-weight:750;font-size:36px;line-height:1.1;color:var(--heading)}
#p-s5 .lvm-t .lvl-track,#p-s5 .lvm-r .lvl-track{grid-column:1/-1;margin-top:4px}
#p-s5 .lvm-s{padding:2px 14px 0 26px}
#p-s5 .lvm-r{padding:7px 0;border-bottom:1px dotted var(--grid)}
#p-s5 .lvm-r b{font-weight:750;font-size:19px;text-align:right}
#p-s5 .lvm-r em{grid-column:1/-1;font-style:normal;font-weight:700;font-size:12px;color:var(--heading)}
#p-s5 .lvm-r .lvl-track{height:8px}
#p-s5 .lvl-oth .lvl-track i{background:#BDBDB6}
#p-s5 .lvm-f{margin:auto 0 0;padding:8px 14px 12px;font-size:13px;font-weight:700;color:var(--heading)}
#p-s5.lvl-on .lvm-t:not(.on),#p-s5.lvl-on .lvm-r:not(.on){opacity:.45}
#p-s5 .lvl-cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
@media (max-width:900px){#p-s5 .lvl-cards{grid-template-columns:1fr}}
#p-s5 .lvl-c{display:flex;flex-direction:column;text-align:left;font:inherit;color:var(--ink);background:var(--surface-card);border:2px solid var(--grid);border-radius:12px;padding:0;overflow:hidden;cursor:pointer}
#p-s5 .lvl-c[aria-pressed=true]{border-color:#43A3A3;box-shadow:0 0 0 2px #43A3A3}
#p-s5 .lvl-h{display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;padding:10px 14px;color:#fff;background:#43A3A3}
#p-s5 .lvl-lei .lvl-h{background:#125C60}#p-s5 .lvl-lux .lvl-h{background:#231F20}
#p-s5 .lvl-h b{font-weight:750}#p-s5 .lvl-h span{font-size:13px}
#p-s5 .lvl-m{display:block;padding:12px 14px 6px}
#p-s5 .lvl-ml{display:block;font-weight:700;font-size:13px;color:var(--heading)}
#p-s5 .lvl-mv{display:block;font-weight:750;font-size:44px;line-height:1.05;color:var(--heading)}
#p-s5 .lvl-track{display:block;height:12px;border-radius:6px;background:rgba(128,128,120,.16);overflow:hidden}
#p-s5 .lvl-track i{display:block;height:100%;border-radius:6px;background:#43A3A3}
#p-s5 .lvl-lei .lvl-track i{background:#125C60}#p-s5 .lvl-lux .lvl-track i{background:#231F20}
#p-s5 .lvl-sub .lvl-track i{background:#77C7C9}
#p-s5 .lvl-b{display:block;padding:4px 14px}
#p-s5 .lvl-b>span{display:flex;justify-content:space-between;gap:10px;padding:6px 0;border-top:1px solid var(--grid);font-size:15px}
#p-s5 .lvl-b b{font-weight:750}
#p-s5 .lvl-note{display:block;padding:8px 14px 12px;font-size:13px;font-weight:700;color:var(--heading)}
#p-s5 .lvl-h3{margin-top:26px}
#p-s5 .lvl-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(320px,100%),1fr));gap:14px;margin-top:10px}
#p-s5 .lvl-f{margin:0;background:var(--surface-card);border:1px solid var(--grid);border-radius:10px;padding:12px 14px}
#p-s5 .lvl-wide{grid-column:1/-1}
#p-s5 figcaption{font-weight:700;color:var(--heading);margin-bottom:8px}
#p-s5 .lvl-r{display:grid;grid-template-columns:104px minmax(0,1fr) 92px;gap:8px;align-items:center;width:100%;background:none;border:0;padding:4px 2px;font:inherit;color:var(--ink);text-align:left;cursor:pointer;border-radius:6px}
#p-s5 .lvl-r b{text-align:right;font-weight:750}
#p-s5 .lvl-r.lvl-sub{font-size:13px}
#p-s5 .lvl-r .lvl-track{height:16px;border-radius:3px}#p-s5 .lvl-r .lvl-track i{border-radius:3px}
#p-s5.lvl-on .lvl-r:not(.on),#p-s5.lvl-on .lvl-c:not([aria-pressed=true]){opacity:.45}
#p-s5 .lvl-r.on{background:var(--surface-fill)}
#p-s5 .lvl-leg{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:13px;margin:6px 0 0}
#p-s5 .lvl-leg i{display:inline-block;width:14px;height:10px;border-radius:2px;margin-right:6px;vertical-align:middle}
#p-s5 i.lvl-all{background:#43A3A3}#p-s5 i.lvl-lei{background:#125C60}#p-s5 i.lvl-lux{background:#231F20}#p-s5 i.lvl-oth{background:#D9D9D2}#p-s5 i.lvl-sub-k{background:#77C7C9}
#p-s5 .lvl-sh{display:grid;grid-template-columns:120px minmax(0,1fr);gap:8px;align-items:center;margin:6px 0}
#p-s5 .lvl-stack{display:flex;height:26px;border-radius:4px;overflow:hidden}
#p-s5 .lvl-stack i{display:flex;align-items:center;justify-content:center;font-style:normal;font-size:12px;font-weight:700;color:#fff}
#p-s5 .lvl-stack i.lvl-oth{color:#231F20}
#p-s5 .lvl-cap{margin:8px 0 0;font-weight:700;color:var(--heading)}
#p-s5 .lvl-src{font-size:12px;margin-top:8px}
:root[data-theme="dark"] #p-s5 .lvl-lux .lvl-h,:root[data-theme="dark"] #p-s5 i.lvl-lux,:root[data-theme="dark"] #p-s5 .lvl-lux .lvl-track i{background:#F9F9F2;color:#231F20}
:root[data-theme="dark"] #p-s5 .lvl-stack i.lvl-lux span{color:#231F20}`;
  const st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
  const fill = () => {
    const sec = document.getElementById('p-s5'); if (!sec || sec.querySelector('.lvm-g')) return;
    const nums = sec.querySelector('.art-nums'); if (!nums) return;
    nums.innerHTML = HTML;
  };
  document.addEventListener('click', e => {
    const b = e.target.closest('#p-s5 [data-g]'); if (!b) return;
    const sec = document.getElementById('p-s5'), g = b.dataset.g;
    const was = sec.dataset.sel === g;
    sec.dataset.sel = was ? '' : g; sec.classList.toggle('lvl-on', !was);
    sec.querySelectorAll('.lvl-c').forEach(c => c.setAttribute('aria-pressed', String(!was && c.dataset.g === g)));
    sec.querySelectorAll('.lvl-r,.lvm-t,.lvm-r').forEach(r => r.classList.toggle('on', !was && r.dataset.g === g));
    if (b.classList.contains('lvl-c') && !was) { const t = document.getElementById('p-s5-compare'); if (t) t.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
  });
  fill();
  const mo = new MutationObserver(() => fill()); mo.observe(document.body, { childList: true, subtree: true });
})();
