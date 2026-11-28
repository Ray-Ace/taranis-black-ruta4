"""
generate_evidences.py — Generador de imágenes PNG de evidencia
Challenge ONE G11 — AI for Business | Ruta 4: Finanzas y Operaciones
Autor: Antony Jean Pier Asto Cuya
"""

import json, os, re
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.patheffects as pe
import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
METRICS = os.path.join(BASE, "web", "metrics.json")
OUT_DIR = os.path.join(BASE, "evidencias")
os.makedirs(OUT_DIR, exist_ok=True)

with open(METRICS, encoding="utf-8") as f:
    M = json.load(f)

# ─── BRAND COLORS ──────────────────────────────────────────────────────────
BG       = "#0a0a0f"
BG_CARD  = "#16161f"
BG_ELV   = "#1e1e2a"
ACCENT   = "#c8a84b"
DANGER   = "#e05252"
SUCCESS  = "#4caf80"
INFO     = "#5b8df5"
TEXT_P   = "#f0ede6"
TEXT_S   = "#9a97a0"
BORDER   = "#2a2a3a"

def setup_fig(w=14, h=8, title=None):
    fig, ax = plt.subplots(figsize=(w, h))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG_CARD)
    ax.tick_params(colors=TEXT_S, labelsize=11)
    for spine in ax.spines.values():
        spine.set_edgecolor(BORDER)
    ax.grid(color=BORDER, linewidth=0.7, alpha=0.8)
    if title:
        fig.suptitle(title, color=TEXT_P, fontsize=15, fontweight="bold", y=0.97)
    return fig, ax

def watermark(fig):
    fig.text(0.98, 0.01, "Taranis Black | ONE G11 AI for Business — Ruta 4 | Antony J.P. Asto Cuya",
             ha="right", va="bottom", color=TEXT_S, fontsize=8, alpha=0.7)

def usd_label(v):
    if v >= 1e6: return f"${v/1e6:.2f}M"
    if v >= 1e3: return f"${v/1e3:.0f}K"
    return f"${v:.0f}"

# ═══════════════════════════════════════════════════════════════════════════
# 01 — EBITDA TRIMESTRAL 2026
# ═══════════════════════════════════════════════════════════════════════════
print("Generando 01_ebitda_trimestral_2026.png ...")
t = M["trimestral"]
quarters = t["quarters"]
x = np.arange(len(quarters))
w = 0.35

fig, ax = setup_fig(13, 7, "EBITDA Trimestral 2026 — Presupuestado vs. Real (USD)")

bars_p = ax.bar(x - w/2, t["ebitda_ppto"], w, label="Presupuestado", color=ACCENT, alpha=0.7, linewidth=0)
bars_r = ax.bar(x + w/2, t["ebitda_real"],  w, label="Real",         color=DANGER, alpha=0.85, linewidth=0)

for bar in bars_p:
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 15000,
            usd_label(bar.get_height()), ha='center', va='bottom', color=ACCENT, fontsize=10, fontweight='bold')
for bar in bars_r:
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 15000,
            usd_label(bar.get_height()), ha='center', va='bottom', color=DANGER, fontsize=10, fontweight='bold')

ax.set_xticks(x)
ax.set_xticklabels(quarters, fontsize=13, color=TEXT_P)
ax.set_ylabel("USD", color=TEXT_S, fontsize=12)
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: usd_label(v)))
ax.legend(fontsize=12, facecolor=BG_ELV, edgecolor=BORDER, labelcolor=TEXT_P)

d = M["dre_anual"]
ax.annotate(f"EBITDA Real Total: {usd_label(d['ebitda_real'])}\nVar. vs Ppto: {d['ebitda_var_pct']:.1f}%",
            xy=(2.5, d['ebitda_real'] / 4 * 1.1),
            fontsize=11, color=DANGER, ha='center',
            bbox=dict(boxstyle='round,pad=0.5', facecolor=BG_ELV, edgecolor=DANGER, alpha=0.9))

watermark(fig)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "01_ebitda_trimestral_2026.png"), dpi=180, bbox_inches='tight', facecolor=BG)
plt.close()
print("  ✓ 01_ebitda_trimestral_2026.png")

# ═══════════════════════════════════════════════════════════════════════════
# 02 — TOP 5 ANOMALÍAS DE COSTO
# ═══════════════════════════════════════════════════════════════════════════
print("Generando 02_top5_anomalias_costo.png ...")
a = M["anomalias"]
items = a["items"]
nombres = [i["nombre"] for i in items]
deltas  = [i["delta"] for i in items]

colors_bars = [DANGER, "#ff6b6b", "#ff8787", "#ffa0a0", "#ffb8b8"]

fig, ax = setup_fig(13, 6, f"Top 5 Anomalías Críticas — Sobrecosto vs. Presupuesto 2026 (85.3% de la brecha de EBITDA)")
ax.grid(axis='x', color=BORDER, linewidth=0.7)
ax.grid(axis='y', visible=False)

y_pos = np.arange(len(nombres))
bars = ax.barh(y_pos, deltas, color=colors_bars, linewidth=0, height=0.6)

for i, (bar, delta) in enumerate(zip(bars, deltas)):
    ax.text(delta + 8000, bar.get_y() + bar.get_height()/2,
            f"+{usd_label(delta)}", va='center', color=DANGER, fontsize=12, fontweight='bold')

ax.set_yticks(y_pos)
ax.set_yticklabels(nombres, fontsize=12, color=TEXT_P)
ax.set_xlabel("Sobrecosto vs. Presupuesto (USD)", color=TEXT_S, fontsize=12)
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: usd_label(v)))
ax.invert_yaxis()

total = a["total"]
ax.axvline(total, color=ACCENT, linewidth=1.5, linestyle='--', alpha=0.7)
ax.text(total + 5000, len(nombres)-0.5, f"Total: {usd_label(total)}", color=ACCENT, fontsize=11, fontweight='bold')

# Annotation: brecha explicada
ax.text(0.98, 0.02,
        f"Brecha EBITDA total: {usd_label(a['brecha_ebitda_total'])}\nEstas 5 anomalías explican el {a['pct_brecha_ebitda']}%",
        transform=ax.transAxes, ha='right', va='bottom', fontsize=10, color=TEXT_S,
        bbox=dict(boxstyle='round', facecolor=BG_ELV, edgecolor=BORDER, alpha=0.9))

watermark(fig)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "02_top5_anomalias_costo.png"), dpi=180, bbox_inches='tight', facecolor=BG)
plt.close()
print("  ✓ 02_top5_anomalias_costo.png")

# ═══════════════════════════════════════════════════════════════════════════
# 03 — PROYECCIÓN T1 2027
# ═══════════════════════════════════════════════════════════════════════════
print("Generando 03_proyeccion_t1_2027.png ...")
proj = M["proyeccion_t1_2027"]
in_  = proj["inercial"]
ia_  = proj["ia_fase1"]
delta_ = proj["delta"]

metrics_names = ["Ingresos Brutos", "EBITDA", "Lucro Líquido"]
vals_i  = [in_["ingresos_brutos"], in_["ebitda"], in_["lucro_liquido"]]
vals_ia = [ia_["ingresos_brutos"], ia_["ebitda"], ia_["lucro_liquido"]]

fig, axes = plt.subplots(1, 3, figsize=(16, 7))
fig.patch.set_facecolor(BG)
fig.suptitle("Proyección T1 2027 — Inercial vs. Escenario IA Fase 1 (USD)", color=TEXT_P, fontsize=15, fontweight='bold', y=0.98)

for i, (ax, name, vi, via) in enumerate(zip(axes, metrics_names, vals_i, vals_ia)):
    ax.set_facecolor(BG_CARD)
    for spine in ax.spines.values():
        spine.set_edgecolor(BORDER)
    ax.grid(color=BORDER, linewidth=0.7, alpha=0.7, axis='y')

    bar_colors = [TEXT_S, ACCENT]
    bar_alphas  = [0.7, 0.9]
    bars = []
    for bx, bv, bc, ba in zip(["Inercial\n(Sin IA)", "IA Fase 1"], [vi, via], bar_colors, bar_alphas):
        b = ax.bar(bx, bv, color=bc, alpha=ba, linewidth=0, width=0.5)
        bars.append(b[0])
    for bar, val in zip(bars, [vi, via]):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + vi*0.015,
                usd_label(val), ha='center', va='bottom', color=TEXT_P, fontsize=12, fontweight='bold')

    pct_gain = (via - vi) / vi * 100 if vi > 0 else 0
    ax.set_title(name, color=TEXT_S, fontsize=12, pad=12)
    ax.tick_params(colors=TEXT_S, labelsize=10)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: usd_label(v)))
    ax.set_ylabel("USD", color=TEXT_S, fontsize=10)

    if via > vi:
        ax.annotate(f"+{pct_gain:.1f}%\n(+{usd_label(via-vi)})",
                    xy=(1, via), xytext=(0.6, via * 0.6),
                    fontsize=10, color=SUCCESS, fontweight='bold',
                    arrowprops=dict(arrowstyle='->', color=SUCCESS))

fig.text(0.5, 0.02, f"B2B +7.5% QoQ · D2C +8.0% QoQ · 50% convergencia anomalías · Impuestos 17% s/ brutos · IRPJ/CSLL 34% s/ EBT",
         ha='center', color=TEXT_S, fontsize=10)
watermark(fig)
plt.tight_layout(rect=[0, 0.04, 1, 0.95])
plt.savefig(os.path.join(OUT_DIR, "03_proyeccion_t1_2027.png"), dpi=180, bbox_inches='tight', facecolor=BG)
plt.close()
print("  ✓ 03_proyeccion_t1_2027.png")

# ═══════════════════════════════════════════════════════════════════════════
# 04 — MATRIZ ESFUERZO × IMPACTO
# ═══════════════════════════════════════════════════════════════════════════
print("Generando 04_matriz_esfuerzo_impacto.png ...")
initiatives = M["matriz_esfuerzo_impacto"]

fig, ax = setup_fig(14, 9, "Matriz Esfuerzo × Impacto — Iniciativas de IA | Taranis Black")
ax.set_facecolor(BG_CARD)

# Quadrant backgrounds
ax.fill_between([0, 3], [3, 3], [6, 6], color=SUCCESS, alpha=0.07)    # Quick Win
ax.fill_between([3, 6], [3, 3], [6, 6], color=ACCENT, alpha=0.07)     # Proyectos Clave
ax.fill_between([0, 3], [0, 0], [3, 3], color=INFO, alpha=0.05)       # Fill-in
ax.fill_between([3, 6], [0, 0], [3, 3], color=DANGER, alpha=0.05)     # Largo

# Axes lines
ax.axhline(3, color=BORDER, linewidth=1.5, linestyle='--')
ax.axvline(3, color=BORDER, linewidth=1.5, linestyle='--')

# Quadrant labels
quad_labels = [
    (1.5, 5.4, "🏆 QUICK WINS", SUCCESS),
    (4.5, 5.4, "🎯 PROYECTOS CLAVE", ACCENT),
    (1.5, 1.2, "📌 FILL-INS", INFO),
    (4.5, 1.2, "⏳ PROYECTOS LARGOS", DANGER),
]
for xq, yq, lbl, clr in quad_labels:
    ax.text(xq, yq, lbl, ha='center', va='center', color=clr, fontsize=12, fontweight='bold', alpha=0.6)

colors_i = [SUCCESS, SUCCESS, ACCENT, ACCENT]
for init, clr in zip(initiatives, colors_i):
    es = init["esfuerzo"]
    im = init["impacto"]
    ax.scatter(es, im, s=800, color=clr, zorder=5, edgecolors='white', linewidths=1.5, alpha=0.9)
    ax.text(es, im, f" #{init['id']}", ha='left', va='center', color=TEXT_P, fontsize=11, fontweight='bold', zorder=6)
    ax.annotate(f"#{init['id']} {init['iniciativa']}\n{init['roi_estimado']} · {init['plazo']}",
                xy=(es, im), xytext=(es + 0.15, im - 0.4),
                fontsize=9, color=TEXT_S,
                bbox=dict(boxstyle='round,pad=0.3', facecolor=BG_ELV, edgecolor=clr, alpha=0.9))

ax.set_xlim(0, 6); ax.set_ylim(0, 6)
ax.set_xlabel("← MENOR ESFUERZO ———————————————— MAYOR ESFUERZO →", color=TEXT_S, fontsize=11)
ax.set_ylabel("← MENOR IMPACTO ——————————————————— MAYOR IMPACTO →", color=TEXT_S, fontsize=11)
ax.set_xticks([]); ax.set_yticks([])

watermark(fig)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "04_matriz_esfuerzo_impacto.png"), dpi=180, bbox_inches='tight', facecolor=BG)
plt.close()
print("  ✓ 04_matriz_esfuerzo_impacto.png")

# ═══════════════════════════════════════════════════════════════════════════
# 05 — DIAGRAMA DE ISHIKAWA 6M
# ═══════════════════════════════════════════════════════════════════════════
print("Generando 05_diagrama_ishikawa_6m.png ...")
fig, ax = plt.subplots(figsize=(18, 10))
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
ax.set_xlim(0, 18); ax.set_ylim(0, 10)
ax.axis('off')

def draw_arrow(ax, x1, y1, x2, y2, color, lw=2):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='->', color=color, lw=lw))

def line(ax, x1, y1, x2, y2, color, lw=1.5, ls='-'):
    ax.plot([x1, x2], [y1, y2], color=color, lw=lw, linestyle=ls)

def txt(ax, x, y, s, color=TEXT_P, size=9, ha='left', va='center', bold=False, wrap=28):
    weight = 'bold' if bold else 'normal'
    if len(s) > wrap:
        words = s.split(); lines_ = []; curr = ''
        for w in words:
            if len(curr) + len(w) + 1 <= wrap: curr += (' ' if curr else '') + w
            else: lines_.append(curr); curr = w
        if curr: lines_.append(curr)
        s = '\n'.join(lines_)
    ax.text(x, y, s, color=color, fontsize=size, ha=ha, va=va, fontweight=weight,
            fontfamily='DejaVu Sans')

# BACKBONE
ax.annotate('', xy=(15.5, 5), xytext=(1, 5),
            arrowprops=dict(arrowstyle='->', color=ACCENT, lw=4))

# PROBLEM BOX
prob_box = mpatches.FancyBboxPatch((15.5, 4.1), 2.3, 1.8,
    boxstyle="round,pad=0.1", facecolor='#2a1a00', edgecolor=ACCENT, lw=2)
ax.add_patch(prob_box)
txt(ax, 16.65, 5.5, 'PROBLEMA', color=ACCENT, size=10, ha='center', bold=True)
txt(ax, 16.65, 5.0, 'Ciclo Facturación', color=TEXT_P, size=8.5, ha='center')
txt(ax, 16.65, 4.6, '+5 días hábiles', color=TEXT_P, size=8.5, ha='center')
txt(ax, 16.65, 4.25, '≈ $3.89M/año', color=DANGER, size=8.5, ha='center', bold=True)

# 6M BONES
bones_top = [
    (3.0,  "1. Método",    INFO,   [
        "Sin POP documentados",
        "Flujo por email informal",
        "Sin alzada automática",
    ]),
    (6.5,  "2. Máquina",   SUCCESS, [
        "ERP sin integración API",
        "Sin OCR en PDFs",
        "3 planillas no sincron.",
    ]),
    (10.5, "3. Medición",  "#ffa500", [
        "Sin SLA por etapa",
        "Retrasos visibles al cierre",
    ]),
]
bones_bot = [
    (4.0,  "4. Mano de Obra", DANGER, [
        "Equipo financiero sobrecargado",
        "Burnout en cierres",
        "Liderazgo centraliza aprobación",
    ]),
    (7.5,  "5. Material",    "#c880ff", [
        "Propuestas incompletas",
        "Código producto ≠ ERP",
        "Sin validación previa CNPJ",
    ]),
    (11.5, "6. Medio Ambiente","#ff8c69", [
        "SP (ventas) vs SC (CD)",
        "Cultura 'apaga-incendios'",
    ]),
]

for xb, label, color, causes in bones_top:
    line(ax, xb, 5, xb+1.2, 7.8, color, lw=2)
    txt(ax, xb+1.3, 8.0, label, color=color, size=10, ha='left', bold=True)
    for j, cause in enumerate(causes):
        cx = xb + 0.4 + j*0.1
        cy = 5 + (2.8 / len(causes)) * (j + 0.5)
        line(ax, cx, cy, cx+1.8, cy+0.1, color, lw=1, ls='--')
        txt(ax, cx+1.9, cy+0.1, cause, color=TEXT_S, size=8)

for xb, label, color, causes in bones_bot:
    line(ax, xb, 5, xb+1.2, 2.2, color, lw=2)
    txt(ax, xb+1.3, 2.0, label, color=color, size=10, ha='left', bold=True)
    for j, cause in enumerate(causes):
        cx = xb + 0.4 + j*0.1
        cy = 5 - (2.8 / len(causes)) * (j + 0.5)
        line(ax, cx, cy, cx+1.8, cy-0.1, color, lw=1, ls='--')
        txt(ax, cx+1.9, cy-0.1, cause, color=TEXT_S, size=8)

txt(ax, 9, 9.5, "Diagrama de Ishikawa 6M — Retraso en Ciclo de Aprobación-Facturación-Despacho B2B | Taranis Black 2026",
    color=TEXT_S, size=10, ha='center')
watermark(fig)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "05_diagrama_ishikawa_6m.png"), dpi=180, bbox_inches='tight', facecolor=BG)
plt.close()
print("  ✓ 05_diagrama_ishikawa_6m.png")

print("\n✅ Todas las evidencias PNG generadas en:", OUT_DIR)
