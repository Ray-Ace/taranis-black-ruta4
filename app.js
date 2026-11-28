/**
 * app.js — Taranis Black Panel Ejecutivo IA
 * Challenge ONE G11 | Ruta 4: Finanzas y Operaciones
 * Autor: Antony Jean Pier Asto Cuya
 * Alimentado exclusivamente desde metrics.json
 */

// ─── CHART.JS DEFAULTS ────────────────────────────────────────────────────
Chart.defaults.color = '#9a97a0';
Chart.defaults.borderColor = '#2a2a3a';
Chart.defaults.font.family = "'Inter', 'Segoe UI', sans-serif";
Chart.defaults.font.size = 12;
Chart.defaults.plugins.legend.labels.boxWidth = 12;
Chart.defaults.plugins.legend.labels.padding = 16;

const ACCENT   = '#c8a84b';
const DANGER   = '#e05252';
const SUCCESS  = '#4caf80';
const INFO     = '#5b8df5';
const PURPLE   = '#c880ff';
const MUTED    = '#5a5760';

const GRID_COLOR = 'rgba(42,42,58,0.8)';

// ─── UTILITY ──────────────────────────────────────────────────────────────
function usd(v, digits = 0) {
  if (v == null) return '—';
  return '$' + Math.abs(v).toLocaleString('en-US', {maximumFractionDigits: digits, minimumFractionDigits: digits});
}
function pct(v) { return (v >= 0 ? '+' : '') + v.toFixed(1) + '%'; }
function fmt(v) { return v >= 0 ? usd(v) : '-' + usd(v); }

// ─── NAV TABS ─────────────────────────────────────────────────────────────
document.querySelectorAll('.nav-tab').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.nav-tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById('tab-' + btn.dataset.tab).classList.add('active');
    // Re-draw simulator chart when switching to that tab (canvas must be visible for sizing)
    if (btn.dataset.tab === 'simulador') {
      setTimeout(() => { if (M) updateSim(); }, 60);
    }
  });
});

// ─── LOAD DATA ────────────────────────────────────────────────────────────
let M = null; // global metrics

fetch('metrics.json', { cache: 'no-store' })
  .then(r => { if (!r.ok) throw new Error('No se pudo cargar metrics.json'); return r.json(); })
  .then(data => { M = data; init(); })
  .catch(err => {
    if (window.TARANIS_METRICS) {
      console.warn('Usando respaldo window.TARANIS_METRICS:', err.message);
      M = window.TARANIS_METRICS;
      init();
    } else {
      document.getElementById('meta-info').textContent = '⚠️ Error: ' + err.message;
      console.error(err);
    }
  });

function init() {
  // Top bar
  document.getElementById('meta-info').textContent =
    `${M.meta.empresa} · Ejercicio ${M.meta.ejercicio} · ${M.meta.moneda} | Autor: ${M.meta.autor}`;

  buildTab1();
  buildTab2();
  buildTab3();
  buildRuta0KPIs();
}

// ─── TAB 1: DRE 2026 ──────────────────────────────────────────────────────
function buildTab1() {
  const d = M.dre_anual;
  const t = M.trimestral;

  // KPI CARDS
  const kpis = [
    { label: 'Ingresos Brutos 2026',  value: usd(d.ingresos_brutos_real,0), delta: `vs ppto ${usd(d.ingresos_brutos_ppto,0)}`, cls: 'neg', type: '' },
    { label: 'Ingresos Netos 2026',   value: usd(d.ingresos_netos_real,0),  delta: 'Real auditado', cls: 'neu', type: 'info' },
    { label: 'EBITDA Real 2026',      value: usd(d.ebitda_real,0),          delta: `vs ppto ${usd(d.ebitda_ppto,0)} (${pct(d.ebitda_var_pct)})`, cls: 'neg', type: 'danger' },
    { label: 'Lucro Líquido 2026',    value: usd(d.lucro_liquido_real,0),   delta: `vs ppto ${usd(d.lucro_liquido_ppto,0)} (${pct(d.lucro_var_pct)})`, cls: 'neg', type: 'danger' },
  ];
  const grid = document.getElementById('kpi-grid');
  grid.innerHTML = kpis.map(k => `
    <div class="kpi-card ${k.type}">
      <div class="kpi-label">${k.label}</div>
      <div class="kpi-value">${k.value}</div>
      <div class="kpi-delta ${k.cls}">${k.delta}</div>
    </div>
  `).join('');

  // EBITDA Chart
  new Chart(document.getElementById('chart-ebitda'), {
    type: 'bar',
    data: {
      labels: t.quarters,
      datasets: [
        { label: 'EBITDA Presupuestado', data: t.ebitda_ppto, backgroundColor: 'rgba(200,168,75,0.25)', borderColor: ACCENT, borderWidth: 2 },
        { label: 'EBITDA Real',          data: t.ebitda_real,  backgroundColor: 'rgba(224,82,82,0.3)',   borderColor: DANGER, borderWidth: 2 },
      ]
    },
    options: chartOpts('USD')
  });

  // Netos Chart
  new Chart(document.getElementById('chart-netos'), {
    type: 'bar',
    data: {
      labels: t.quarters,
      datasets: [
        { label: 'Netos Presupuestado', data: t.netos_ppto, backgroundColor: 'rgba(91,141,245,0.2)', borderColor: INFO, borderWidth: 2 },
        { label: 'Netos Real',          data: t.netos_real,  backgroundColor: 'rgba(76,175,128,0.2)', borderColor: SUCCESS, borderWidth: 2 },
      ]
    },
    options: chartOpts('USD')
  });

  // DRE table
  const dre_rows = [
    { name: 'Ingresos Brutos',  ppto: d.ingresos_brutos_ppto, real: d.ingresos_brutos_real },
    { name: 'Ingresos Netos',   ppto: null,                    real: d.ingresos_netos_real  },
    { name: 'EBITDA',           ppto: d.ebitda_ppto,           real: d.ebitda_real, var_pct: d.ebitda_var_pct },
    { name: 'Lucro Líquido',    ppto: d.lucro_liquido_ppto,    real: d.lucro_liquido_real, var_pct: d.lucro_var_pct },
  ];
  document.getElementById('dre-tbody').innerHTML = dre_rows.map(r => {
    const delta   = r.ppto ? r.real - r.ppto : null;
    const varPct  = r.var_pct != null ? r.var_pct : (r.ppto ? (r.real - r.ppto) / r.ppto * 100 : null);
    const isNeg   = varPct != null && varPct < 0;
    const badge   = isNeg ? '<span class="badge badge-danger">▼ Desfavorable</span>' : '<span class="badge badge-success">▲ Favorable</span>';
    return `<tr>
      <td><strong>${r.name}</strong></td>
      <td class="mono">${r.ppto ? usd(r.ppto) : '—'}</td>
      <td class="mono">${usd(r.real)}</td>
      <td class="mono ${isNeg ? 'text-danger' : 'text-success'}">${delta != null ? (delta >= 0 ? '+' : '') + usd(delta) : '—'}</td>
      <td class="mono ${isNeg ? 'text-danger' : 'text-success'}">${varPct != null ? pct(varPct) : '—'}</td>
      <td>${r.ppto ? badge : '<span class="badge badge-info">Real</span>'}</td>
    </tr>`;
  }).join('');
}

// ─── TAB 2: ANOMALÍAS ─────────────────────────────────────────────────────
function buildTab2() {
  const a = M.anomalias;
  const cb = M.cuellos_botella;
  const au = M.auditoria;

  // Findings
  document.getElementById('findings-grid').innerHTML = `
    <div class="finding-card success">
      <h4>✅ Fórmulas Dinámicas</h4>
      <div class="finding-value">${au.formulas_dinamicas}</div>
      <p>El archivo Excel no contiene fórmulas dinámicas. Datos estáticos 100% auditables.</p>
    </div>
    <div class="finding-card danger">
      <h4>⚠️ Descuadre entre Hoja 1 y Hoja 2</h4>
      <div class="finding-value">${usd(au.descuadre_ingresos_h1_h2)}</div>
      <p>Hoja 1 reporta $48.5M mientras Hoja 2 suma $47.4M por productos. Diferencia de $1.1M requiere conciliación contable.</p>
    </div>
    <div class="finding-card">
      <h4>📊 Margen Bruto Ponderado Real vs. Declarado</h4>
      <div class="finding-value">${au.margen_bruto_ponderado_real_pct}% vs ${au.margen_bruto_declarado_pct}%</div>
      <p>El margen bruto ponderado real calculado desde los 4 productos es ${au.margen_bruto_ponderado_real_pct}%, superior al ${au.margen_bruto_declarado_pct}% declarado en la hoja de resumen.</p>
    </div>
  `;

  // Anomalies chart
  const maxDelta = Math.max(...a.items.map(i => i.delta));
  new Chart(document.getElementById('chart-anomalias'), {
    type: 'bar',
    data: {
      labels: a.items.map(i => i.nombre),
      datasets: [{
        label: 'Sobrecosto vs Presupuesto (USD)',
        data: a.items.map(i => i.delta),
        backgroundColor: a.items.map((_, idx) => `rgba(224,82,82,${0.5 + idx * 0.1})`),
        borderColor: DANGER,
        borderWidth: 1,
        borderRadius: 4,
      }]
    },
    options: {
      indexAxis: 'y',
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        x: { grid: { color: GRID_COLOR }, ticks: { callback: v => '$' + (v/1000).toFixed(0) + 'K' } },
        y: { grid: { display: false } }
      },
      plugins: { legend: { display: false } }
    }
  });

  // Anomalies table
  document.getElementById('anomalias-tbody').innerHTML = a.items.map((item, i) => {
    const pctBrecha = (item.delta / a.brecha_ebitda_total * 100).toFixed(1);
    const badges = ['badge-danger','badge-danger','badge-warn','badge-warn','badge-info'];
    return `<tr>
      <td>${i+1}</td>
      <td><strong>${item.nombre}</strong></td>
      <td class="mono text-muted">—</td>
      <td class="mono text-danger"><strong>+${usd(item.delta)}</strong></td>
      <td class="mono">${pctBrecha}%</td>
      <td><span class="badge ${badges[i]}">${i < 2 ? 'Crítica' : i < 4 ? 'Alta' : 'Media'}</span></td>
    </tr>`;
  }).join('') + `<tr style="background:var(--bg-elevated)">
    <td colspan="3"><strong>TOTAL ANOMALÍAS</strong></td>
    <td class="mono text-danger"><strong>+${usd(a.total)}</strong></td>
    <td class="mono"><strong>${a.pct_brecha_ebitda}% de brecha</strong></td>
    <td><span class="badge badge-danger">Crítico</span></td>
  </tr>`;

  // Cuellos de botella table
  const cuellos_desc = [
    'Conciliación manual entre 3 Excel + ERP legado desconectado',
    'Consulta manual Serasa 40 min/pedido + espera email gerencia 24-48h',
    'Error en transposición manual de propuesta → pedidos con flete incorrecto',
    'Divergencia precio comercial vs. ERP → error NF-e → cancelación e intereses',
    'Cobranza por email manual → inadimplencia 3.4% (meta 1.2%)',
  ];
  document.getElementById('cuellos-tbody').innerHTML = cb.items.map((c, i) => `
    <tr>
      <td>${c.nombre.split(':')[0]}</td>
      <td class="mono text-danger">${usd(c.costo_anual)}</td>
      <td style="font-size:12px;color:var(--text-secondary)">${cuellos_desc[i] || '—'}</td>
    </tr>
  `).join('') + `<tr style="background:var(--bg-elevated)">
    <td><strong>TOTAL</strong></td>
    <td class="mono text-danger"><strong>${usd(cb.total_anual)}</strong></td>
    <td></td>
  </tr>`;
}

// ─── TAB 3: SIMULADOR ─────────────────────────────────────────────────────
let simChart = null;

function buildTab3() {
  const sliders = ['convergencia', 'b2b', 'd2c'];
  sliders.forEach(id => {
    const sl = document.getElementById('sl-' + id);
    sl.addEventListener('input', updateSim);
  });

  // Load inercial baseline from metrics.json
  const proj = M.proyeccion_t1_2027;
  document.getElementById('inercial-ebitda').textContent = usd(proj.inercial.ebitda);
  document.getElementById('inercial-lucro').textContent  = usd(proj.inercial.lucro_liquido);

  updateSim();
}

function updateSim() {
  const proj = M.proyeccion_t1_2027;
  const sup  = proj.supuestos;

  const conv  = +document.getElementById('sl-convergencia').value / 100;
  const b2bG  = +document.getElementById('sl-b2b').value / 100;
  const d2cG  = +document.getElementById('sl-d2c').value / 100;

  document.getElementById('val-convergencia').textContent = Math.round(conv*100) + '%';
  document.getElementById('val-b2b').textContent = (b2bG*100).toFixed(1) + '%';
  document.getElementById('val-d2c').textContent = (d2cG*100).toFixed(1) + '%';

  // Recalculate using same formula as Python
  const t4b2b = sup.t4_b2b_base;
  const t4d2c = sup.t4_d2c_base;
  const taxInc = sup.tax_incidentes_pct / 100;
  const irpj   = sup.irpj_csll_pct / 100;

  // IA scenario
  const r = calcScenario(t4b2b, t4d2c, b2bG, d2cG, conv, proj, taxInc, irpj);
  // Inercial (always fixed)
  const ri = { ...proj.inercial };

  // Update inercial display
  document.getElementById('i-brutos').textContent = usd(ri.ingresos_brutos);
  document.getElementById('i-ebitda').textContent = usd(ri.ebitda);
  document.getElementById('i-margen').textContent = ri.margen_ebitda.toFixed(1) + '%';
  document.getElementById('i-lucro').textContent  = usd(ri.lucro_liquido);

  // Update IA display
  document.getElementById('ia-brutos').textContent = usd(r.brutos);
  document.getElementById('ia-ebitda').textContent = usd(r.ebitda);
  document.getElementById('ia-margen').textContent = (r.ebitda / r.brutos * 100).toFixed(1) + '%';
  document.getElementById('ia-lucro').textContent  = usd(r.lucro);

  const dE = r.ebitda - ri.ebitda;
  const dL = r.lucro  - ri.lucro_liquido;
  document.getElementById('delta-ebitda').textContent = (dE >= 0 ? '+' : '') + usd(dE);
  document.getElementById('delta-lucro').textContent  = (dL >= 0 ? '+' : '') + usd(dL);
  document.getElementById('delta-ebitda').style.color = dE >= 0 ? SUCCESS : DANGER;
  document.getElementById('delta-lucro').style.color  = dL >= 0 ? SUCCESS : DANGER;

  drawSimChart(ri, r);
}

function calcScenario(t4b2b, t4d2c, b2bG, d2cG, conv, proj, taxInc, irpj) {
  const b2b    = t4b2b * (1 + b2bG);
  const d2c    = t4d2c * (1 + d2cG);
  const brutos = b2b + d2c;

  // Build ratios from inercial baseline
  const p = proj.inercial;
  // We reconstruct from stored T4 anomalies via convergence
  const inercial_ebitda  = p.ebitda;
  const ia50_ebitda      = proj.ia_fase1.ebitda;
  const ebitda_per_unit_brutos_inercial = p.ebitda / p.ingresos_brutos;
  const ebitda_per_unit_brutos_ia50     = proj.ia_fase1.ebitda / proj.ia_fase1.ingresos_brutos;

  // Interpolate EBITDA margin
  const margin_inercial = ebitda_per_unit_brutos_inercial;
  const margin_ia50     = ebitda_per_unit_brutos_ia50;
  // conv=0 → margin_inercial, conv=0.5 → margin_ia50, conv=1 → 2*margin_ia50 - margin_inercial
  const margin = margin_inercial + (margin_ia50 - margin_inercial) * (conv / 0.5);
  const ebitda = brutos * Math.min(margin, 0.35); // cap at 35%

  // Tax — usar ratio real T4 de gastos financieros (320,000 / 13,400,000 ≈ 2.39%) igual que audit_taranis.py
  const finRatio = 320000 / 13400000;
  const ebt    = ebitda - brutos * finRatio;
  const ebt_p  = Math.max(ebt, 0);
  const lucro  = ebt_p * (1 - irpj);

  return { brutos, b2b, d2c, ebitda, lucro };
}

function drawSimChart(ri, r) {
  const ctx = document.getElementById('chart-sim');
  if (!ctx) return;
  if (simChart) simChart.destroy();
  simChart = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: ['Ingresos Brutos', 'EBITDA', 'Lucro Líquido'],
      datasets: [
        { label: 'Inercial (Sin IA)', data: [ri.ingresos_brutos, ri.ebitda, ri.lucro_liquido], backgroundColor: 'rgba(90,87,96,0.5)', borderColor: MUTED, borderWidth: 2 },
        { label: 'Escenario IA',      data: [r.brutos, r.ebitda, r.lucro],                     backgroundColor: 'rgba(200,168,75,0.35)', borderColor: ACCENT, borderWidth: 2 },
      ]
    },
    options: chartOpts('USD')
  });
}

// ─── RUTA 0 KPIs ──────────────────────────────────────────────────────────
function buildRuta0KPIs() {
  const p  = M.people_analytics;
  const b  = M.b2b_pipeline;
  const kpis = [
    { label: 'Empleados Activos',       value: p.total_activos,            delta: `${p.total_desvinculados} desvinculados/año`, cls: 'neu', type: '' },
    { label: 'Turnover Anual',          value: p.turnover_anual_pct + '%', delta: `${p.pct_salidas_liderazgo}% por liderazgo · ${p.pct_salidas_sobrecarga_manual}% sobrecarga manual`, cls: 'neg', type: 'danger' },
    { label: 'Pipeline B2B',            value: usd(b.pipeline_total),      delta: `${b.total_leads} leads activos`, cls: 'neu', type: 'info' },
    { label: 'Pipeline Trabado Crédito',value: usd(b.pipeline_trabado),    delta: 'Bloqueado por análisis manual de crédito', cls: 'neg', type: 'danger' },
  ];
  document.getElementById('kpi-ruta0').innerHTML = kpis.map(k => `
    <div class="kpi-card ${k.type}">
      <div class="kpi-label">${k.label}</div>
      <div class="kpi-value" style="font-size:22px">${k.value}</div>
      <div class="kpi-delta ${k.cls}">${k.delta}</div>
    </div>
  `).join('');
}

// ─── CHART OPTIONS ────────────────────────────────────────────────────────
function chartOpts(unit) {
  return {
    responsive: true,
    maintainAspectRatio: false,
    interaction: { intersect: false, mode: 'index' },
    scales: {
      x: { grid: { color: GRID_COLOR } },
      y: {
        grid: { color: GRID_COLOR },
        ticks: { callback: v => '$' + (Math.abs(v) >= 1e6 ? (v/1e6).toFixed(1)+'M' : (v/1e3).toFixed(0)+'K') }
      }
    },
    plugins: {
      legend: { position: 'top' },
      tooltip: {
        callbacks: {
          label: ctx => `${ctx.dataset.label}: $${ctx.parsed.y.toLocaleString('en-US')}`
        }
      }
    }
  };
}
