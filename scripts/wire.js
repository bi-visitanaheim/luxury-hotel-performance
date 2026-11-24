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
