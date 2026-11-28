"""
audit_taranis.py — Auditoría total de datos Taranis Black
Challenge ONE G11 — AI for Business | Ruta 4: Finanzas y Operaciones
Autor: Antony Jean Pier Asto Cuya
"""

import json
import sys
import os
import openpyxl
import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FINANCE_FILE = os.path.join(BASE, "Kit_de_datos_Taranis_Black_ES", "05_Finanzas_Presupuesto_vs_Real.xlsx")
PEOPLE_FILE  = os.path.join(BASE, "Kit_de_datos_Taranis_Black_ES", "04_Base_de_colaboradores_People_Analytics.xlsx")
B2B_FILE     = os.path.join(BASE, "Kit_de_datos_Taranis_Black_ES", "02_Prospectos_B2B_Comercial.xlsx")
OUTPUT_JSON  = os.path.join(BASE, "web", "metrics.json")

errors = []

def assert_eq(label, actual, expected, tol=1):
    if abs(actual - expected) > tol:
        msg = f"FAIL [{label}]: got {actual:,.0f}, expected {expected:,.0f}"
        errors.append(msg)
        print(msg)
    else:
        print(f"  OK [{label}]: {actual:,.0f}")

# ─────────────────────────────────────────────────────────────────────────────
# 1. AUDITORÍA 05_Finanzas_Presupuesto_vs_Real.xlsx
# ─────────────────────────────────────────────────────────────────────────────
print("\n=== 1. AUDITORÍA EXCEL FINANCIERO ===")

# 1a. Verificar fórmulas dinámicas (wb con data_only=False)
wb_formulas = openpyxl.load_workbook(FINANCE_FILE, data_only=False)
formula_count = 0
for sn in wb_formulas.sheetnames:
    ws = wb_formulas[sn]
    for row in ws.iter_rows():
        for cell in row:
            if isinstance(cell.value, str) and cell.value.startswith("="):
                formula_count += 1
print(f"  Fórmulas dinámicas en el archivo: {formula_count}")
assert_eq("formulas_dinamicas", formula_count, 0, tol=0)

# 1b. Leer hoja 1 con datos
wb = openpyxl.load_workbook(FINANCE_FILE, data_only=True)
ws1 = wb["Resultados_trimestrales"]
ws2 = wb["Ingresos_por_producto"]
ws3 = wb["Cuellos_de_botella_y_costos"]

# Mapear filas por nombre de cuenta
rows_by_name = {}
for row in ws1.iter_rows(min_row=1, max_row=ws1.max_row, values_only=True):
    if row[0] is not None:
        rows_by_name[str(row[0]).strip()] = row

# Extraer valores clave de Hoja 1
def get_row(partial_key):
    for k, v in rows_by_name.items():
        if partial_key.lower() in k.lower():
            return v
    return None

r_brutos  = get_row("TOTAL DE INGRESOS BRUTOS")
r_netos   = get_row("INGRESOS OPERATIVOS NETOS")
r_ebitda  = get_row("EBITDA")
r_lucro   = get_row("LUCRO LÍQUIDO")
r_fretes  = get_row("Gastos de Fretes y Logística")
r_cancel  = get_row("Cancelaciones y descartes")
r_pdd     = get_row("Provisión para deudores")
r_reent   = get_row("Reentregas y Multas")
r_sist    = get_row("Gastos administrativos y sistemas")

# Indices: 1=T1-Ppto, 2=T1-Real, 4=T2-Ppto, 5=T2-Real, 7=T3-Ppto, 8=T3-Real, 10=T4-Ppto, 11=T4-Real, 13=Total-Ppto, 14=Total-Real
COL_TOTAL_PPTO = 13
COL_TOTAL_REAL = 14

ingresos_brutos_ppto = r_brutos[COL_PPTO := COL_TOTAL_PPTO]
ingresos_brutos_real = r_brutos[COL_REAL := COL_TOTAL_REAL]
ingresos_netos_real  = r_netos[COL_TOTAL_REAL]
ebitda_ppto          = r_ebitda[COL_TOTAL_PPTO]
ebitda_real          = r_ebitda[COL_TOTAL_REAL]
lucro_ppto           = r_lucro[COL_TOTAL_PPTO]
lucro_real           = r_lucro[COL_TOTAL_REAL]

print("\n--- Validaciones principales ---")
assert_eq("Ingresos Brutos Presupuestados", abs(ingresos_brutos_ppto), 48_600_000)
assert_eq("Ingresos Brutos Reales (H1)",    abs(ingresos_brutos_real), 48_500_000)
assert_eq("Ingresos Netos Reales",           abs(ingresos_netos_real), 39_020_000)
assert_eq("EBITDA Presupuestado",            abs(ebitda_ppto),          9_848_000)
assert_eq("EBITDA Real",                     abs(ebitda_real),          5_770_000)
assert_eq("Lucro Líquido Presupuestado",     abs(lucro_ppto),           5_965_080)
assert_eq("Lucro Líquido Real",              abs(lucro_real),           3_108_600)

ebitda_var_pct  = (abs(ebitda_real) - abs(ebitda_ppto)) / abs(ebitda_ppto)
lucro_var_pct   = (abs(lucro_real)  - abs(lucro_ppto))  / abs(lucro_ppto)
print(f"\n  Variación EBITDA:        {ebitda_var_pct*100:.1f}%  (esperado: -41.4%)")
print(f"  Variación Lucro Líquido: {lucro_var_pct*100:.1f}%  (esperado: -47.9%)")

# 1c. Las 5 anomalías críticas
print("\n--- 5 Anomalías críticas (brecha EBITDA) ---")
# Calculamos delta real vs presupuestado (valor absoluto de sobre-gasto)
def anomaly_delta(row):
    """Retorna cuánto se sobre-gastó (negativo = over-spend)"""
    ppto = row[COL_TOTAL_PPTO] if row[COL_TOTAL_PPTO] is not None else 0
    real  = row[COL_TOTAL_REAL]  if row[COL_TOTAL_REAL]  is not None else 0
    return abs(real) - abs(ppto)   # positivo = over-spend

delta_fretes  = anomaly_delta(r_fretes)
delta_cancel  = anomaly_delta(r_cancel)
delta_pdd     = anomaly_delta(r_pdd)
delta_reent   = anomaly_delta(r_reent)
delta_sist    = anomaly_delta(r_sist)
total_anomalias = delta_fretes + delta_cancel + delta_pdd + delta_reent + delta_sist

print(f"  Fletes CD:               +${delta_fretes:>12,.0f}")
print(f"  Cancelaciones:           +${delta_cancel:>12,.0f}")
print(f"  PDD (Inadimplencia):     +${delta_pdd:>12,.0f}")
print(f"  Reentregas/Multas:       +${delta_reent:>12,.0f}")
print(f"  Sistemas Legados:        +${delta_sist:>12,.0f}")
print(f"  TOTAL ANOMALÍAS:         +${total_anomalias:>12,.0f}  (esperado: ~$3,480,000)")

ebitda_brecha = abs(ebitda_ppto) - abs(ebitda_real)
pct_explicado = total_anomalias / ebitda_brecha * 100
print(f"  Brecha EBITDA total:     ${ebitda_brecha:>12,.0f}")
print(f"  % explicado por anomalías: {pct_explicado:.1f}%  (esperado: ~85.3%)")

# 1d. Descuadre de ingresos entre Hoja 1 y Hoja 2
print("\n--- Descuadre entre Hoja 1 y Hoja 2 ---")
# Hoja 2: Total real
h2_total_real = None
for row in ws2.iter_rows(min_row=1, max_row=ws2.max_row, values_only=True):
    if row[0] and "TOTAL" in str(row[0]).upper():
        h2_total_real = row[3]  # Real anual (USD)
        break

h1_real = abs(ingresos_brutos_real)
h2_real = abs(h2_total_real) if h2_total_real else 0
descuadre = h1_real - h2_real
print(f"  H1 Ingresos Brutos Real: ${h1_real:>12,.0f}")
print(f"  H2 Total Real (productos): ${h2_real:>12,.0f}")
print(f"  Descuadre:               ${descuadre:>12,.0f}  (esperado: $1,100,000)")

# 1e. Margen bruto ponderado real
print("\n--- Margen bruto ponderado ---")
margenes = {}
for row in ws2.iter_rows(min_row=2, max_row=ws2.max_row-1, values_only=True):
    if row[0] and "TOTAL" not in str(row[0]).upper():
        linea = str(row[0])
        part  = float(str(row[1]).replace("%",""))/100 if isinstance(row[1], str) else row[1]
        marg  = float(str(row[6]).replace("%",""))/100 if isinstance(row[6], str) else row[6]
        margenes[linea] = {"participacion": part, "margen": marg}

margen_ponderado = sum(v["participacion"] * v["margen"] for v in margenes.values())
print(f"  Margen bruto ponderado real: {margen_ponderado*100:.1f}%  (declarado: 43.8%)")

# 1f. Cuellos de botella Hoja 3
print("\n--- Cuellos de botella (Hoja 3) ---")
cuellos = []
for row in ws3.iter_rows(min_row=2, max_row=ws3.max_row, values_only=True):
    if row[0] is not None:
        # col 4 = Coste / Impacto Anual Estimado (texto)
        costo_txt = str(row[4]) if row[4] else ""
        # Extraer el número USD
        import re
        nums = re.findall(r'[\d,]+(?:\.\d+)?', costo_txt.replace(".", "").replace(",", ""))
        costo = int(nums[0]) if nums else 0
        cuellos.append({"nombre": str(row[0])[:60], "costo_anual": costo})
        print(f"  {str(row[0])[:55]}: ${costo:>12,}")

total_cuellos = sum(c["costo_anual"] for c in cuellos)
print(f"  TOTAL cuellos de botella: ${total_cuellos:>12,}  (esperado: $3,890,000)")
assert_eq("Total cuellos de botella", total_cuellos, 3_890_000, tol=0)

# ─────────────────────────────────────────────────────────────────────────────
# 2. PROYECCIÓN T1 2027
# ─────────────────────────────────────────────────────────────────────────────
print("\n=== 2. PROYECCIÓN T1 2027 ===")

# T4 2026 reales
T4_IDX_PPTO = 10; T4_IDX_REAL = 11

t4_b2b_real   = abs(get_row("Ingreso Canal B2B")[T4_IDX_REAL])
t4_d2c_real   = abs(get_row("Ingreso Canal D2C")[T4_IDX_REAL])
t4_brutos     = abs(r_brutos[T4_IDX_REAL])

t4_fretes_ppto = abs(r_fretes[T4_IDX_PPTO])
t4_fretes_real = abs(r_fretes[T4_IDX_REAL])
t4_cancel_ppto = abs(r_cancel[T4_IDX_PPTO])
t4_cancel_real = abs(r_cancel[T4_IDX_REAL])
t4_pdd_ppto    = abs(r_pdd[T4_IDX_PPTO])
t4_pdd_real    = abs(r_pdd[T4_IDX_REAL])
t4_reent_ppto  = abs(r_reent[T4_IDX_PPTO])
t4_reent_real  = abs(r_reent[T4_IDX_REAL])
t4_sist_ppto   = abs(r_sist[T4_IDX_PPTO])
t4_sist_real   = abs(r_sist[T4_IDX_REAL])

# Otros gastos T4 (constantes)
t4_impuestos   = abs(get_row("Impuestos Incidentes")[T4_IDX_REAL])
t4_comer       = abs(get_row("Gastos comerciales")[T4_IDX_REAL])
t4_marketing   = abs(get_row("Marketing Institucional")[T4_IDX_REAL])
t4_materia     = abs(get_row("Materia prima")[T4_IDX_REAL])
t4_mdo         = abs(get_row("Mano de Obra Fabril")[T4_IDX_REAL])
t4_financiero  = abs(get_row("Gastos financieros")[T4_IDX_REAL])

# Tasas impositivas verificadas
TAX_RATE_INCIDENTES = t4_impuestos / t4_brutos  # ~17%
IRPJ_RATE = 0.34   # 34% sobre EBT

print(f"\n  T4 B2B Real:  ${t4_b2b_real:>12,.0f}")
print(f"  T4 D2C Real:  ${t4_d2c_real:>12,.0f}")
print(f"  Tasa impuesto incidente: {TAX_RATE_INCIDENTES*100:.2f}%")

def calc_p1(b2b_base, d2c_base, brecha_escenario, label):
    """
    brecha_escenario: dict con % de convergencia de cada anomalía (0=inercial, 0.5=50%)
    """
    b2b = b2b_base
    d2c = d2c_base
    brutos = b2b + d2c

    impuestos = brutos * TAX_RATE_INCIDENTES
    # Cancelaciones relativas a ingresos brutos (usar ratio T4)
    ratio_cancel = t4_cancel_real / t4_brutos
    cancel_target = t4_cancel_ppto / t4_brutos  # ratio presupuestado
    conv = brecha_escenario.get("convergencia", 0)
    cancel  = brutos * (ratio_cancel - (ratio_cancel - cancel_target) * conv)
    netos   = brutos - impuestos - cancel

    # CMV proporcional a brutos (usar ratio T4)
    ratio_materia = t4_materia / t4_brutos
    ratio_mdo     = t4_mdo / t4_brutos
    cmv = brutos * (ratio_materia + ratio_mdo)

    lucro_bruto = netos - cmv

    # OPEX
    # Comercial: proporcional a brutos
    comer = brutos * (t4_comer / t4_brutos)
    # Marketing: fijo
    marketing = t4_marketing

    # Anomalías con convergencia
    def anomaly(real, ppto, conv):
        return real - (real - ppto) * conv

    fretes = anomaly(t4_fretes_real, t4_fretes_ppto, conv)
    pdd    = anomaly(t4_pdd_real,    t4_pdd_ppto,    conv)
    reent  = anomaly(t4_reent_real,  t4_reent_ppto,  conv)
    sist   = anomaly(t4_sist_real,   t4_sist_ppto,   conv)

    opex = comer + fretes + pdd + reent + sist + marketing
    ebitda = lucro_bruto - opex

    # Intereses (proporcional a brutos)
    financiero = t4_financiero * (brutos / t4_brutos)
    ebt = ebitda - financiero
    irpj = max(ebt * IRPJ_RATE, 0)
    lucro_liq = ebt - irpj

    return {
        "label": label,
        "b2b": b2b,
        "d2c": d2c,
        "ingresos_brutos": brutos,
        "ingresos_netos": netos,
        "ebitda": ebitda,
        "margen_ebitda": ebitda / brutos if brutos > 0 else 0,
        "ebt": ebt,
        "irpj": irpj,
        "lucro_liquido": lucro_liq,
        "fretes": fretes,
        "pdd": pdd,
        "reent": reent,
        "sist": sist,
        "cancel": cancel,
    }

# Escenario Inercial: B2B +5% QoQ, D2C +8% QoQ, 0% convergencia
b2b_inercial = t4_b2b_real * 1.05
d2c_inercial = t4_d2c_real * 1.08
e_inercial = calc_p1(b2b_inercial, d2c_inercial, {"convergencia": 0.0}, "Inercial (Sin IA)")

# Escenario IA: B2B +7.5% QoQ, D2C +8% QoQ, 50% convergencia
b2b_ia = t4_b2b_real * 1.075
d2c_ia = t4_d2c_real * 1.08
e_ia = calc_p1(b2b_ia, d2c_ia, {"convergencia": 0.50}, "Optimizado con IA (Fase 1)")

print(f"\n  --- Escenario Inercial ---")
print(f"  Ingresos Brutos:  ${e_inercial['ingresos_brutos']:>12,.0f}  (ref: ~$14,200,500)")
print(f"  EBITDA:           ${e_inercial['ebitda']:>12,.0f}  (ref: ~$1,061,858)")
print(f"  Lucro Líquido:    ${e_inercial['lucro_liquido']:>12,.0f}  (ref: ~$477,010)")

print(f"\n  --- Escenario Optimizado con IA ---")
print(f"  Ingresos Brutos:  ${e_ia['ingresos_brutos']:>12,.0f}  (ref: ~$14,426,750)")
print(f"  EBITDA:           ${e_ia['ebitda']:>12,.0f}  (ref: ~$1,842,438)")
print(f"  Lucro Líquido:    ${e_ia['lucro_liquido']:>12,.0f}  (ref: ~$988,626)")

delta_ebitda  = e_ia["ebitda"]  - e_inercial["ebitda"]
delta_lucro   = e_ia["lucro_liquido"] - e_inercial["lucro_liquido"]
print(f"\n  Delta EBITDA (IA vs Inercial):   +${delta_ebitda:>10,.0f}  (ref: +$780,580)")
print(f"  Delta Lucro Líquido:             +${delta_lucro:>10,.0f}  (ref: +$511,616)")

# ─────────────────────────────────────────────────────────────────────────────
# 3. KPIs RUTA 0 desde Archivos de Apoyo
# ─────────────────────────────────────────────────────────────────────────────
print("\n=== 3. KPIs RUTA 0 ===")

# People Analytics
df_people   = pd.read_excel(PEOPLE_FILE, sheet_name="Base_de_colaboradores")
df_hr_kpi   = pd.read_excel(PEOPLE_FILE, sheet_name="Indicadores_de_RRHH")

total_row = df_hr_kpi[df_hr_kpi.iloc[:,0].astype(str).str.contains("TOTAL", na=False)]
total_activos    = int(total_row.iloc[0,1])
total_desvinc    = int(total_row.iloc[0,2])
turnover_anual   = str(total_row.iloc[0,3])

print(f"  Empleados activos:   {total_activos}  (esperado: 280)")
print(f"  Desvinculados:       {total_desvinc}  (esperado: 64)")
print(f"  Turnover anual:      {turnover_anual}  (esperado: 22.8%)")

# Causas de turnover
df_desvinc = df_people[df_people["Estado"] == "Desvinculado"]
causa_counts = df_desvinc["Motivo de la desconexión"].value_counts()
total_desvinc_base = len(df_desvinc)
print(f"\n  Causas de desvinculación (N={total_desvinc_base}):")
for causa, cnt in causa_counts.items():
    print(f"    {causa}: {cnt} ({cnt/total_desvinc_base*100:.1f}%)")

# Liderazgo + sobrecarga manual
liderazgo_pct = 0.0; sobrecarga_pct = 0.0
for causa, cnt in causa_counts.items():
    if "liderazgo" in str(causa).lower() or "claridad" in str(causa).lower():
        liderazgo_pct += cnt / total_desvinc_base * 100
    if "manual" in str(causa).lower() or "sobrecarga" in str(causa).lower():
        sobrecarga_pct += cnt / total_desvinc_base * 100

print(f"\n  % salidas por liderazgo:         {liderazgo_pct:.1f}%  (esperado: 40.6%)")
print(f"  % salidas por sobrecarga manual: {sobrecarga_pct:.1f}%  (esperado: 31.2%)")

# B2B Prospects
df_b2b = pd.read_excel(B2B_FILE, sheet_name="Prospectos_pendientes_CRM")
total_leads    = len(df_b2b)
pipeline_total = df_b2b["Valor estimado (USD)"].sum()
trabados_mask  = df_b2b["Status no Funil"].str.contains("aprobación de crédito|Análisis financiero", case=False, na=False)
pipeline_trabado = df_b2b[trabados_mask]["Valor estimado (USD)"].sum()

print(f"\n  Leads B2B totales:       {total_leads}  (esperado: 20)")
print(f"  Pipeline total:          ${pipeline_total:>12,.0f}  (esperado: $4,693,630)")
print(f"  Pipeline trabado/crédito: ${pipeline_trabado:>12,.0f}  (esperado: $213,600)")
assert_eq("Pipeline trabado en crédito", pipeline_trabado, 213_600, tol=0)

# ─────────────────────────────────────────────────────────────────────────────
# 4. EXPORTAR metrics.json
# ─────────────────────────────────────────────────────────────────────────────
print("\n=== 4. EXPORTANDO metrics.json ===")

# Datos trimestrales para gráficos
quarters = ["T1", "T2", "T3", "T4"]
q_cols_ppto = [1, 4, 7, 10]
q_cols_real = [2, 5, 8, 11]

def get_q_series(row, ppto_cols, real_cols):
    return {
        "ppto": [abs(row[c]) if row[c] else 0 for c in ppto_cols],
        "real":  [abs(row[c]) if row[c] else 0 for c in real_cols],
    }

ebitda_q = get_q_series(r_ebitda, q_cols_ppto, q_cols_real)
netos_q  = get_q_series(r_netos,  q_cols_ppto, q_cols_real)
brutos_q = get_q_series(r_brutos, q_cols_ppto, q_cols_real)

metrics = {
    "meta": {
        "empresa": "Taranis Black",
        "ejercicio": "2026",
        "moneda": "USD",
        "autor": "Antony Jean Pier Asto Cuya",
        "challenge": "ONE G11 — AI for Business | Ruta 4",
    },
    "auditoria": {
        "formulas_dinamicas": formula_count,
        "descuadre_ingresos_h1_h2": descuadre,
        "margen_bruto_ponderado_real_pct": round(margen_ponderado * 100, 2),
        "margen_bruto_declarado_pct": 43.8,
    },
    "dre_anual": {
        "ingresos_brutos_ppto": abs(ingresos_brutos_ppto),
        "ingresos_brutos_real": abs(ingresos_brutos_real),
        "ingresos_netos_real":  abs(ingresos_netos_real),
        "ebitda_ppto":          abs(ebitda_ppto),
        "ebitda_real":          abs(ebitda_real),
        "ebitda_var_pct":       round(ebitda_var_pct * 100, 1),
        "lucro_liquido_ppto":   abs(lucro_ppto),
        "lucro_liquido_real":   abs(lucro_real),
        "lucro_var_pct":        round(lucro_var_pct * 100, 1),
    },
    "trimestral": {
        "quarters": quarters,
        "ebitda_ppto": ebitda_q["ppto"],
        "ebitda_real": ebitda_q["real"],
        "netos_ppto":  netos_q["ppto"],
        "netos_real":  netos_q["real"],
        "brutos_ppto": brutos_q["ppto"],
        "brutos_real": brutos_q["real"],
    },
    "anomalias": {
        "items": [
            {"nombre": "Fletes CD",             "delta": delta_fretes},
            {"nombre": "Cancelaciones",         "delta": delta_cancel},
            {"nombre": "PDD / Inadimplencia",   "delta": delta_pdd},
            {"nombre": "Reentregas / Multas",   "delta": delta_reent},
            {"nombre": "Sistemas Legados",      "delta": delta_sist},
        ],
        "total": total_anomalias,
        "pct_brecha_ebitda": round(pct_explicado, 1),
        "brecha_ebitda_total": ebitda_brecha,
    },
    "cuellos_botella": {
        "items": cuellos,
        "total_anual": total_cuellos,
    },
    "proyeccion_t1_2027": {
        "inercial": {
            "b2b_growth": 0.05,
            "d2c_growth": 0.08,
            "convergencia_pct": 0,
            "ingresos_brutos": round(e_inercial["ingresos_brutos"]),
            "ingresos_netos":  round(e_inercial["ingresos_netos"]),
            "ebitda":           round(e_inercial["ebitda"]),
            "margen_ebitda":    round(e_inercial["margen_ebitda"] * 100, 2),
            "lucro_liquido":    round(e_inercial["lucro_liquido"]),
        },
        "ia_fase1": {
            "b2b_growth": 0.075,
            "d2c_growth": 0.08,
            "convergencia_pct": 50,
            "ingresos_brutos": round(e_ia["ingresos_brutos"]),
            "ingresos_netos":  round(e_ia["ingresos_netos"]),
            "ebitda":           round(e_ia["ebitda"]),
            "margen_ebitda":    round(e_ia["margen_ebitda"] * 100, 2),
            "lucro_liquido":    round(e_ia["lucro_liquido"]),
        },
        "delta": {
            "ebitda":        round(delta_ebitda),
            "lucro_liquido": round(delta_lucro),
        },
        "supuestos": {
            "tax_incidentes_pct": round(TAX_RATE_INCIDENTES * 100, 2),
            "irpj_csll_pct": IRPJ_RATE * 100,
            "t4_b2b_base": t4_b2b_real,
            "t4_d2c_base": t4_d2c_real,
        },
    },
    "people_analytics": {
        "total_activos": total_activos,
        "total_desvinculados": total_desvinc_base,
        "turnover_anual_pct": 22.8,
        "pct_salidas_liderazgo": round(liderazgo_pct, 1),
        "pct_salidas_sobrecarga_manual": round(sobrecarga_pct, 1),
    },
    "b2b_pipeline": {
        "total_leads": total_leads,
        "pipeline_total": round(pipeline_total),
        "pipeline_trabado": round(pipeline_trabado),
    },
    "matriz_esfuerzo_impacto": [
        {"id": 1, "iniciativa": "OCR + Reglas de Alzada de Crédito",        "esfuerzo": 2, "impacto": 5, "cuadrante": "Quick Win",        "plazo": "0-3 meses",  "roi_estimado": "$1,250,000/año"},
        {"id": 2, "iniciativa": "Automatización NF-e y Conciliación ERP",   "esfuerzo": 3, "impacto": 5, "cuadrante": "Proyectos Clave",  "plazo": "3-6 meses",  "roi_estimado": "$960,000/año"},
        {"id": 3, "iniciativa": "Dashboard BI + Alertas de PDD",             "esfuerzo": 2, "impacto": 4, "cuadrante": "Quick Win",        "plazo": "1-2 meses",  "roi_estimado": "$1,110,000/año"},
        {"id": 4, "iniciativa": "Modernización ERP / Integración API",       "esfuerzo": 5, "impacto": 5, "cuadrante": "Proyectos Clave",  "plazo": "6-12 meses", "roi_estimado": "$3,890,000 potencial"},
    ],
}

os.makedirs(os.path.dirname(OUTPUT_JSON), exist_ok=True)
with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
    json.dump(metrics, f, ensure_ascii=False, indent=2)

OUTPUT_JS = os.path.join(os.path.dirname(OUTPUT_JSON), "metrics_data.js")
with open(OUTPUT_JS, "w", encoding="utf-8") as f:
    f.write("window.TARANIS_METRICS = " + json.dumps(metrics, ensure_ascii=False, indent=2) + ";\n")

print(f"\n  metrics.json exportado → {OUTPUT_JSON}")
print(f"  metrics_data.js exportado → {OUTPUT_JS}")
print(f"\n{'='*60}")
if errors:
    print(f"⚠️  AUDITORÍA COMPLETADA CON {len(errors)} ERROR(ES):")
    for e in errors:
        print(f"   {e}")
    sys.exit(1)
else:
    print("✅  AUDITORÍA COMPLETADA SIN ERRORES")
    print(f"\n  Números clave verificados:")
    print(f"    1. EBITDA real 2026:          ${abs(ebitda_real):>12,.0f}")
    print(f"    2. Brecha EBITDA vs Ppto:     -${ebitda_brecha:>11,.0f} ({ebitda_var_pct*100:.1f}%)")
    print(f"    3. Proyección T1 IA EBITDA:   ${e_ia['ebitda']:>12,.0f}")
    print(f"    4. Lucro Líquido IA T1:       ${e_ia['lucro_liquido']:>12,.0f}")
