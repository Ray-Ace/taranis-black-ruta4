"""
generate_report.py — Generador de Informe Ejecutivo en Word
Challenge ONE G11 — AI for Business | Ruta 4: Finanzas y Operaciones
Autor: Antony Jean Pier Asto Cuya
"""

import json
import os
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(BASE, "Plantilla_Ruta_4_finanzas_ES(1).docx")
OUT_DIR = os.path.join(BASE, "entregable")
METRICS = os.path.join(BASE, "web", "metrics.json")
EVID_DIR = os.path.join(BASE, "evidencias")

IMG_EBITDA = os.path.join(EVID_DIR, "01_ebitda_trimestral_2026.png")
IMG_ANOMALIAS = os.path.join(EVID_DIR, "02_top5_anomalias_costo.png")
IMG_PROYECCION = os.path.join(EVID_DIR, "03_proyeccion_t1_2027.png")
IMG_MATRIZ = os.path.join(EVID_DIR, "04_matriz_esfuerzo_impacto.png")
IMG_ISHIKAWA = os.path.join(EVID_DIR, "05_diagrama_ishikawa_6m.png")

OUT_FILE = os.path.join(
    OUT_DIR,
    "[Reto Taranis Black] - Ruta 4 (Finanzas y Operaciones) - Antony Jean Pier Asto Cuya.docx",
)

os.makedirs(OUT_DIR, exist_ok=True)

with open(METRICS, encoding="utf-8") as f:
    M = json.load(f)

d = M["dre_anual"]
au = M["auditoria"]
a = M["anomalias"]
p = M["people_analytics"]
b = M["b2b_pipeline"]
proj = M["proyeccion_t1_2027"]

TEXT_DARK = (0x1A, 0x1A, 0x1A)
TEXT_ACCENT = (0x1F, 0x4E, 0x79)


def usd(v):
    if v is None:
        return "—"
    return f"${abs(v):,.0f}"


def pct(v, decimals=1):
    s = f"{v:.{decimals}f}%"
    return ("+" + s) if v > 0 else s


def clear_cell(cell):
    """Deja exactamente un párrafo vacío limpio en la celda."""
    while len(cell.paragraphs) > 1:
        p_el = cell.paragraphs[-1]._element
        p_el.getparent().remove(p_el)
    p0 = cell.paragraphs[0]
    p0.text = ""
    return p0


def write_cell_blocks(cell, blocks, size=9.5, space_after=4):
    """
    Escribe una lista de tuplas (texto, bold, color) o strings en la celda.
    Si una entrada es ('__IMG__', path, width_in), inserta la imagen.
    """
    p0 = clear_cell(cell)
    first = True
    for item in blocks:
        if isinstance(item, tuple) and len(item) >= 2 and item[0] == "__IMG__":
            img_path = item[1]
            width_in = item[2] if len(item) > 2 else 4.8
            if os.path.exists(img_path):
                para = p0 if first else cell.add_paragraph()
                first = False
                para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                para.paragraph_format.space_before = Pt(4)
                para.paragraph_format.space_after = Pt(4)
                para.add_run().add_picture(img_path, width=Inches(width_in))
            continue

        if isinstance(item, tuple):
            txt, is_bold, color = item[0], item[1], item[2] if len(item) > 2 else TEXT_DARK
        else:
            txt, is_bold, color = str(item), False, TEXT_DARK

        para = p0 if first else cell.add_paragraph()
        first = False
        para.paragraph_format.space_before = Pt(0)
        para.paragraph_format.space_after = Pt(space_after)
        run = para.add_run(txt)
        run.bold = is_bold
        run.font.size = Pt(size)
        run.font.color.rgb = RGBColor(*color)


def find_row_by_label(table, label_prefix):
    """Retorna la celda de respuesta (columna 1) de la fila cuyo encabezado (columna 0) coincide."""
    target = label_prefix.lower().strip()
    for row in table.rows:
        if len(row.cells) >= 2:
            col0 = row.cells[0].text.strip().lower()
            if col0.startswith(target) or target in col0:
                return row.cells[1]
    raise KeyError(f"No se encontró fila con etiqueta '{label_prefix}'")


# ─── Cargar plantilla ─────────────────────────────────────────────────────────
doc = Document(TEMPLATE)

# ─── 1. IDENTIFICACIÓN (Tabla 2) ──────────────────────────────────────────────
print("Llenando: Identificación (Tabla 2)...")
t_id = doc.tables[2]
write_cell_blocks(find_row_by_label(t_id, "Nombre completo"), [("Antony Jean Pier Asto Cuya", True, TEXT_DARK)], size=10.5, space_after=0)
write_cell_blocks(find_row_by_label(t_id, "Correo electrónico"), [("antonycuyaasto@gmail.com", False, TEXT_DARK)], size=10.5, space_after=0)
write_cell_blocks(find_row_by_label(t_id, "Grupo / Cohorte"), [("ONE G11 — AI for Business", False, TEXT_DARK)], size=10.5, space_after=0)

# ─── 2. SELECCIÓN DE RUTA (Tabla 3) ───────────────────────────────────────────
print("Llenando: Selección de Ruta (Tabla 3)...")
t_ruta = doc.tables[3]
for para in t_ruta.rows[0].cells[0].paragraphs:
    for run in para.runs:
        if "Ruta 4" in run.text:
            run.text = run.text.replace("[ ]  Ruta 4", "[X]  Ruta 4")

# ─── 3. RESUMEN EJECUTIVO (Tabla 7 — 14 filas) ────────────────────────────────
print("Llenando: Resumen ejecutivo (Tabla 7)...")
var_brutos_pct = (d["ingresos_brutos_real"] - d["ingresos_brutos_ppto"]) / d["ingresos_brutos_ppto"] * 100.0  # -0.21%

resumen_lines = [
    ("Para: Estimada Directora Ejecutiva — Taranis Black", True),
    ("De: Antony Jean Pier Asto Cuya, Consultor IA — Ruta 4 | Asunto: Diagnóstico 2026 y plan de IA", True),
    ("Estimada Directora Ejecutiva:", False),
    (
        f"En 2026 los ingresos brutos reales alcanzaron {usd(d['ingresos_brutos_real'])} ({pct(var_brutos_pct, 2)} vs. presupuesto de {usd(d['ingresos_brutos_ppto'])}),",
        False,
    ),
    (
        f"pero el EBITDA real cayó a {usd(d['ebitda_real'])} ({pct(d['ebitda_var_pct'])} vs. {usd(d['ebitda_ppto'])}) y el lucro líquido retrocedió {pct(d['lucro_var_pct'])} hasta {usd(d['lucro_liquido_real'])}.",
        False,
    ),
    (
        f"La auditoría confirma que 5 anomalías explican el {a['pct_brecha_ebitda']}% de la brecha de EBITDA ({usd(a['total'])} de sobrecosto):",
        False,
    ),
    (
        f"fletes del CD (+{usd(a['items'][0]['delta'])}), cancelaciones (+{usd(a['items'][1]['delta'])}), provisión de incobrables PDD (+{usd(a['items'][2]['delta'])}),",
        False,
    ),
    (
        f"reentregas/multas (+{usd(a['items'][3]['delta'])}) y sistemas legados (+{usd(a['items'][4]['delta'])}). Todo converge en el ciclo B2B de 5 días hábiles (meta: 24 h).",
        False,
    ),
    (
        f"Esto también agrava la rotación de personal (22.8% anual; 64 bajas de 280 empleados, 31.2% por sobrecarga manual) y retiene {usd(213600)} en crédito.",
        False,
    ),
    (
        "Propongo 3 iniciativas en Fase 1: (1) OCR + motor automático de autorización de crédito, (2) alertas predictivas de cobranza PDD,",
        False,
    ),
    (
        "y (3) validación automatizada de facturación NF-e y fletes hacia el ERP legado y el Centro de Distribución.",
        False,
    ),
    (
        f"Para T1 2027, la Fase 1 proyecta EBITDA de {usd(proj['ia_fase1']['ebitda'])} (+{usd(proj['delta']['ebitda'])} vs. inercial) y lucro de {usd(proj['ia_fase1']['lucro_liquido'])} (+{usd(proj['delta']['lucro_liquido'])}).",
        False,
    ),
    (
        "Con una inversión estimada de ~$180,000, el retorno se recupera en menos de un trimestre. Solicito su autorización para iniciar el piloto.",
        False,
    ),
    ("Atentamente, Antony Jean Pier Asto Cuya — Consultor Senior de IA (ONE G11)", True),
]

t_resumen = doc.tables[7]
for idx, row in enumerate(t_resumen.rows):
    if idx < len(resumen_lines):
        txt, is_bold = resumen_lines[idx]
        write_cell_blocks(row.cells[0], [(txt, is_bold, TEXT_DARK)], size=9.5, space_after=1)
    else:
        clear_cell(row.cells[0])

# ─── 4. RUTA 0 — ETAPA 1 (Tabla 10) ───────────────────────────────────────────
print("Llenando: Ruta 0 — Etapa 1 (Tabla 10)...")
t_r0_e1 = doc.tables[10]

# Fila 1: Casos de uso (mín. 3) + AI Canvas de 8 bloques
casos_y_canvas = [
    ("3 CASOS DE USO CORPORATIVOS IDENTIFICADOS", True, TEXT_ACCENT),
    (
        "1. Automatización de Homologación de Crédito B2B (IA Generativa + Tradicional): Hoy el asistente tarda 40 min/pedido consultando manualmente el buró Serasa y esperando 24–48 h la respuesta por correo de la gerencia, lo que genera $1,250,000/año en pedidos cancelados por lentitud y mantiene $213,600 de pipeline B2B trabado en aprobación de crédito/análisis financiero. Solución: extracción OCR de la propuesta PDF + motor de reglas conectado vía API al buró de crédito.",
        False,
        TEXT_DARK,
    ),
    (
        "2. Scoring Predictivo de Morosidad y Alertas de Cobranza PDD (IA Predictiva): La cobranza manual por correo elevó la morosidad B2B mayor a 90 días al 3.4% de los ingresos (meta: 1.2%), provocando $1,110,000/año en provisión de deudores dudosos (PDD). Solución: modelo predictivo de riesgo de impago y envío automatizado de recordatorios escalonados a 30/60/90 días.",
        False,
        TEXT_DARK,
    ),
    (
        "3. Extracción y Validación Automatizada de Propuestas hacia ERP y CD (IA Generativa): La transcripción manual de propuestas PDF entre 3 hojas de cálculo y el ERP legado provoca 6.8% de facturas NF-e con error (meta <0.5%) y 2.8% de reentregas/fletes exprés ($960,000/año), además de explicar el 31.2% de las 64 bajas de personal (sobrecarga manual sobre 280 empleados). Solución: OCR con validación cruzada de SKU, registro fiscal (CNPJ) y condición CIF/FOB antes de emitir la orden al CD.",
        False,
        TEXT_DARK,
    ),
    ("AI CANVAS — 8 BLOQUES (TARANIS BLACK)", True, TEXT_ACCENT),
    (
        "• Bloque 1 — Problema de Negocio: El ciclo B2B de aprobación, facturación y despacho demora 5 días hábiles (meta: 24 h), originando $3,890,000/año en cuellos de botella, 22.8% de rotación anual de personal (64 bajas sobre 280 empleados) y $213,600 de pipeline B2B trabado en aprobación de crédito/análisis financiero (sobre $4,693,630 de pipeline total en 20 prospectos).",
        False,
        TEXT_DARK,
    ),
    (
        "• Bloque 2 — Usuarios y Actores Clave: Asistentes financieros, Gerente Financiero (aprobador), Consultores B2B, equipo de expedición del Centro de Distribución (Joinville/SC) y la Directora Ejecutiva (CEO) como patrocinadora.",
        False,
        TEXT_DARK,
    ),
    (
        "• Bloque 3 — Solución de IA Propuesta: Flujo híbrido con OCR + LLM para lectura de propuestas PDF, motor determinístico de reglas de autorización de crédito y modelo predictivo de morosidad B2B.",
        False,
        TEXT_DARK,
    ),
    (
        "• Bloque 4 — Datos Disponibles: Estado de resultados 2026 auditado (05_Finanzas), base comercial B2B (20 prospectos por $4,693,630), People Analytics (280 empleados), historial ERP, puntajes del buró Serasa y tarifas homologadas de flete.",
        False,
        TEXT_DARK,
    ),
    (
        "• Bloque 5 — Métricas de Éxito (KPIs): Reducir aprobación de crédito de 48 h a <4 h; bajar reentregas de 2.8% a <0.8%; reducir morosidad >90 días de 3.4% a <1.5%; ahorrar 1,400 horas/año y capturar +$765,370 de EBITDA adicional en T1 2027.",
        False,
        TEXT_DARK,
    ),
    (
        "• Bloque 6 — Riesgos y Limitaciones: Sesgo histórico contra clientes B2B nuevos, falta de API nativa en el ERP legado, errores de lectura OCR en PDFs escaneados de baja calidad y cumplimiento de protección de datos.",
        False,
        TEXT_DARK,
    ),
    (
        "• Bloque 7 — Supervisión Humana (HITL): Aprobación automática acotada a pedidos <$50,000 con puntaje >700; validación humana obligatoria en pedidos >$200,000, puntajes <600 o excepciones de OCR.",
        False,
        TEXT_DARK,
    ),
    (
        "• Bloque 8 — ROI Estimado: Inversión inicial de ~$180,000 en Fase 1 frente a un potencial de ahorro operativo de $3,320,000/año en las 3 fugas principales ($1.25M crédito + $960K reentregas + $1.11M PDD), con recuperación de inversión menor a 1 trimestre.",
        False,
        TEXT_DARK,
    ),
]
write_cell_blocks(find_row_by_label(t_r0_e1, "Casos de uso"), casos_y_canvas, size=9)

# Fila 2: Clasificación por tipo de IA
clasificacion_ia = [
    ("JUSTIFICACIÓN POR TIPO DE INTELIGENCIA ARTIFICIAL", True, TEXT_ACCENT),
    (
        "• IA Generativa (OCR + LLM de extracción estructurada): Se justifica porque las propuestas comerciales B2B llegan como archivos PDF no estructurados con formatos variables, anexos y condiciones comerciales en texto libre. Un modelo multimodal/LLM con esquema JSON estricto extrae razón social, registro fiscal, códigos de producto, precios y condiciones CIF/FOB con validación automática, eliminando los 40 minutos por pedido de digitación manual.",
        False,
        TEXT_DARK,
    ),
    (
        "• IA Tradicional (Motor de reglas determinísticas de autorización de crédito): Se justifica porque las políticas financieras y de riesgo corporativo exigen reglas auditables, trazables y 100% predecibles. El motor evalúa umbrales fijos (monto del pedido, antigüedad del cliente, puntaje de buró y deuda vencida) sin alucinaciones ni variabilidad probabilística.",
        False,
        TEXT_DARK,
    ),
    (
        "• IA Predictiva (Aprendizaje automático supervisado para morosidad PDD): Se justifica porque anticipar qué cuentas B2B caerán en mora >90 días requiere detectar patrones no lineales entre historial de pagos, estacionalidad sectorial, plazo 30/60/90 y monto de factura. Un modelo de clasificación (Gradient Boosting / XGBoost) permite priorizar la cobranza preventiva antes del vencimiento.",
        False,
        TEXT_DARK,
    ),
]
write_cell_blocks(find_row_by_label(t_r0_e1, "Clasificación por tipo"), clasificacion_ia, size=9)

# Fila 3: Supervisión humana (HITL)
supervision_hitl = [
    ("REGLAS DE SUPERVISIÓN HUMANA (HUMAN-IN-THE-LOOP)", True, TEXT_ACCENT),
    (
        "1. Homologación de Crédito B2B (Supervisión escalonada por riesgo): La IA puede pre-aprobar automáticamente solo pedidos ≤$50,000 de clientes recurrentes con puntaje >700 y cero facturas vencidas. Todo pedido entre $50,001 y $200,000 o con puntaje 600–699 exige confirmación en <2 horas del analista/controller; pedidos >$200,000, clientes nuevos o con puntaje <600 requieren aprobación obligatoria del Gerente Financiero.",
        False,
        TEXT_DARK,
    ),
    (
        "2. Extracción OCR de Propuestas y Facturación NF-e (Validación de excepciones): Cuando el nivel de confianza del OCR sea <95% o exista discrepancia entre la propuesta y el catálogo/tarifario de fletes, el sistema detiene la emisión automática y presenta la vista lado a lado al asistente financiero para corrección humana antes de grabar en el ERP.",
        False,
        TEXT_DARK,
    ),
    (
        "3. Scoring Predictivo de Morosidad (Control de decisiones adversas): El modelo nunca bloquea unilateralmente a un cliente ni inicia acciones legales; genera alertas tempranas para que el equipo financiero decida renegociaciones, límites o cobranza personalizada, evitando falsos positivos que dañen la relación con cuentas clave (pipeline de $4.69M).",
        False,
        TEXT_DARK,
    ),
]
write_cell_blocks(find_row_by_label(t_r0_e1, "Supervisión humana"), supervision_hitl, size=9)

# ─── 5. RUTA 0 — ETAPA 2 (Tabla 11) ───────────────────────────────────────────
print("Llenando: Ruta 0 — Etapa 2 (Tabla 11)...")
t_r0_e2 = doc.tables[11]

# Fila 1: Matriz Esfuerzo × Impacto
matriz_blocks = [
    ("ORDEN DE IMPLEMENTACIÓN — MATRIZ ESFUERZO × IMPACTO", True, TEXT_ACCENT),
    (
        "1. [Quick Win | Mes 0–3] OCR de Propuestas + Reglas de Autorización de Crédito (Esfuerzo: Bajo 2/5 | Impacto: Muy Alto 5/5): Ataca directamente la retención de 48 horas y los 40 min/pedido de consulta manual al buró. Desbloquea $1,250,000/año en pedidos cancelados por lentitud y los $213,600 trabados en análisis financiero.",
        False,
        TEXT_DARK,
    ),
    (
        "2. [Quick Win | Mes 1–2] Tablero BI de Seguimiento + Alertas Predictivas de Morosidad PDD (Esfuerzo: Bajo 2/5 | Impacto: Alto 4/5): Visibiliza SLA por etapa en tiempo real y automatiza recordatorios de pago a 30/60/90 días, atacando $1,110,000/año de provisión PDD.",
        False,
        TEXT_DARK,
    ),
    (
        "3. [Proyecto Clave | Mes 3–6] Automatización de Facturación NF-e y Conciliación hacia el ERP/CD (Esfuerzo: Medio 3/5 | Impacto: Muy Alto 5/5): Elimina la copia manual entre 3 hojas de cálculo, reduciendo errores de NF-e (6.8% → <0.5%) y reentregas/fletes exprés ($960,000/año + $390,000/año en divergencias).",
        False,
        TEXT_DARK,
    ),
    (
        "4. [Proyecto Clave | Mes 6–12] Modernización del ERP e Integración API Nativa (Esfuerzo: Muy Alto 5/5 | Impacto: Muy Alto 5/5): Consolida la arquitectura transaccional completa una vez estabilizados los procesos en las fases 1–3, habilitando el potencial íntegro de $3,890,000/año en cuellos de botella.",
        False,
        TEXT_DARK,
    ),
]
write_cell_blocks(find_row_by_label(t_r0_e2, "Matriz Esfuerzo"), matriz_blocks, size=9)

# Fila 2: Métricas de éxito
metricas_exito = [
    ("MÉTRICAS DE ÉXITO Y RETORNO DE INVERSIÓN (KPIs)", True, TEXT_ACCENT),
    (
        "• Horas ahorradas: 1,400 horas/año liberadas en el área financiera al automatizar la lectura de propuestas PDF, la consulta al buró Serasa y la conciliación manual entre 3 hojas de cálculo (de 40 min/pedido a <8 min/pedido en 180–220 pedidos mensuales).",
        False,
        TEXT_DARK,
    ),
    (
        "• Impacto financiero y ROI: Potencial total de $3,890,000/año al resolver los 5 cuellos de botella operativos de la Hoja 3 ($1.25M crédito + $1.11M PDD + $960K fletes duplicados + $390K divergencias NF-e + $180K cierre contable). Solo en T1 2027, la Fase 1 proyecta +$765,370 en EBITDA y +$501,578 en lucro líquido frente al escenario inercial, con recuperación menor a 1 trimestre sobre ~$180,000 de inversión.",
        False,
        TEXT_DARK,
    ),
    (
        "• Metas de adopción y talento: 80% de uso efectivo del flujo OCR + reglas de crédito por el equipo financiero a los 90 días; 90% de cobertura en automatización NF-e al mes 6; reducción de rotación anual de personal de 22.8% a <15% en 18 meses al eliminar la sobrecarga manual (hoy causante del 31.2% de las bajas).",
        False,
        TEXT_DARK,
    ),
]
write_cell_blocks(find_row_by_label(t_r0_e2, "Métricas de éxito"), metricas_exito, size=9)

# Fila 3: Plan de gestión del cambio
gestion_cambio = [
    ("PLAN DE GESTIÓN DEL CAMBIO (ADOPCIÓN SIN FRICCIÓN)", True, TEXT_ACCENT),
    (
        "1. Co-diseño temprano y mensaje claro de propósito (Semanas 1–2): Talleres con asistentes financieros, vendedores B2B y personal del CD Joinville dejando explícito que la IA elimina el trabajo mecánico de copiar y pegar entre 3 hojas Excel (no busca recortar personal, sino frenar el agotamiento y las horas extras de cierre).",
        False,
        TEXT_DARK,
    ),
    (
        "2. Red de embajadores y piloto controlado en paralelo (Mes 1): Seleccionar 2 analistas financieros y 2 consultores B2B como campeones internos para validar en modo sombra 20 pedidos reales, ajustando el motor antes del despliegue general.",
        False,
        TEXT_DARK,
    ),
    (
        "3. Capacitación práctica basada en roles y guías operativas (Mes 2): Micro-sesiones de 45 minutos con manuales paso a paso (POP) para manejar excepciones del OCR, aprobar alertas de crédito en <2 h y leer el tablero de SLA.",
        False,
        TEXT_DARK,
    ),
    (
        "4. Alineación de incentivos y seguimiento semanal (Meses 3–6): Incorporar el cumplimiento del SLA (<4 h en crédito, <24 h hasta despacho) en los tableros de gestión semanal, reconociendo a los equipos que reduzcan errores de factura NF-e y cierren el mes en 2 días hábiles.",
        False,
        TEXT_DARK,
    ),
]
write_cell_blocks(find_row_by_label(t_r0_e2, "Plan de gestión del cambio"), gestion_cambio, size=9)

# ─── 6. RUTA 0 — ETAPA 3 (Tabla 12) ───────────────────────────────────────────
print("Llenando: Ruta 0 — Etapa 3 (Tabla 12)...")
t_r0_e3 = doc.tables[12]

# Fila 1: Política de IA responsable
politica_ia = [
    ("POLÍTICA DE IA RESPONSABLE — TARANIS BLACK", True, TEXT_ACCENT),
    ("SE PERMITE:", True, TEXT_DARK),
    (
        "• Extracción automatizada mediante OCR/LLM de propuestas comerciales en PDF enviadas por canales corporativos oficiales para su validación previa al ERP.",
        False,
        TEXT_DARK,
    ),
    (
        "• Pre-aprobación automática de crédito únicamente bajo reglas determinísticas transparentes en pedidos ≤$50,000 con puntaje de buró >700 y sin morosidad activa.",
        False,
        TEXT_DARK,
    ),
    (
        "• Uso de modelos predictivos explicables (XAI) para alertas tempranas de cobranza PDD y seguimiento de indicadores operativos en tableros internos.",
        False,
        TEXT_DARK,
    ),
    ("SE PROHÍBE:", True, TEXT_DARK),
    (
        "• Rechazos o aprobaciones 100% autónomas sin revisión humana en operaciones >$200,000 o frente a clientes nuevos sin historial.",
        False,
        TEXT_DARK,
    ),
    (
        "• Ingresar datos personales de colaboradores (People Analytics), información confidencial financiera o registros fiscales de clientes en herramientas públicas de IA generativa sin contrato empresarial y cláusula de no entrenamiento.",
        False,
        TEXT_DARK,
    ),
    (
        "• Emplear variables protegidas o sensibles (género, origen geográfico, afiliación) en modelos de riesgo crediticio, así como desplegar modelos opacos sin explicabilidad.",
        False,
        TEXT_DARK,
    ),
]
write_cell_blocks(find_row_by_label(t_r0_e3, "Política de IA responsable"), politica_ia, size=9)

# Fila 2: Riesgos y protección de datos (Perú + LGPD)
riesgos_datos = [
    ("RIESGOS DE SESGO Y CUMPLIMIENTO NORMATIVO (PERÚ + BRASIL)", True, TEXT_ACCENT),
    (
        "• Riesgos de sesgo algorítmico y mitigación: (1) Sesgo histórico contra empresas medianas o nuevas que aún no acumulan historial en el ERP → mitigado mediante revisión humana obligatoria para cuentas nuevas y recalibración con variables operativas actuales; (2) Sesgo geográfico en tiempos/riesgo de crédito → mitigado con pruebas mensuales de disparidad por región y explicabilidad SHAP/árboles de decisión.",
        False,
        TEXT_DARK,
    ),
    (
        "• Ley N.º 29733 (Ley de Protección de Datos Personales del Perú) y su Reglamento D.S. N.º 016-2024-JUS: Exige base legal y consentimiento informado para el tratamiento de datos vinculados a representantes legales y evaluaciones crediticias, designación de un Oficial de Datos Personales (ODP) cuando aplique tratamiento a gran escala o datos sensibles, registro de bancos de datos y notificación obligatoria de brechas de seguridad en un plazo máximo de 48 horas ante la Autoridad Nacional.",
        False,
        TEXT_DARK,
    ),
    (
        "• Ley N.º 31814 (Promoción del uso de IA en Perú) y Reglamento D.S. N.º 115-2025-PCM: Clasifica los sistemas de evaluación crediticia y decisiones con impacto económico relevante como de alto riesgo, exigiendo transparencia hacia el titular, supervisión humana efectiva, gestión de riesgos, trazabilidad de registros (logs) y evaluación de impacto algorítmico.",
        False,
        TEXT_DARK,
    ),
    (
        "• Armonización con LGPD de Brasil (Ley N.º 13.709/2018): Dado que los clientes B2B y colaboradores operan en Brasil (São Paulo y Joinville/SC), se garantiza el derecho de revisión humana de decisiones automatizadas (Art. 20 LGPD), minimización de datos, cifrado en tránsito/reposo y cláusulas de transferencia internacional entre Perú y Brasil bajo responsabilidad de un Encargado/DPO designado.",
        False,
        TEXT_DARK,
    ),
]
write_cell_blocks(find_row_by_label(t_r0_e3, "Riesgos y protección"), riesgos_datos, size=9)

# Fila 3: Comité y auditoría
comite_auditoria = [
    ("COMITÉ DE GOBERNANZA DE IA Y PLAN DE AUDITORÍAS", True, TEXT_ACCENT),
    (
        "• Integrantes del Comité de IA: (1) Controller Financiero (presidente operativo y dueño del proceso), (2) Responsable Legal / ODP y DPO (cumplimiento Ley N.º 29733, Ley N.º 31814 y LGPD), (3) Líder de Tecnología / Arquitectura de Datos (seguridad, APIs y logs), y (4) Gerente de Personas y Cultura (gestión del cambio e impacto laboral).",
        False,
        TEXT_DARK,
    ),
    (
        "• Auditoría Mensual (Operativa y de Sesgos): Revisión de precisión del OCR (>95%), tasa de excepciones resueltas en <2 h, falsos positivos en scoring de morosidad y registro de incidentes de datos.",
        False,
        TEXT_DARK,
    ),
    (
        "• Auditoría Trimestral (Desempeño del Modelo y Seguridad): Recalibración del modelo predictivo de PDD contra la morosidad real a 90 días, pruebas de deriva de datos (data drift) y revisión de permisos de acceso al ERP.",
        False,
        TEXT_DARK,
    ),
    (
        "• Auditoría Anual (Cumplimiento Legal e Impacto Algorítmico): Evaluación integral de impacto algorítmico conforme al D.S. N.º 115-2025-PCM, simulación de respuesta a brechas (<48 h según D.S. N.º 016-2024-JUS) y validación externa independiente.",
        False,
        TEXT_DARK,
    ),
]
write_cell_blocks(find_row_by_label(t_r0_e3, "Comité y auditoría"), comite_auditoria, size=9)

# ─── 7. RUTA 4 — ETAPA 1 (Tabla 14) ───────────────────────────────────────────
print("Llenando: Ruta 4 — Etapa 1 (Tabla 14)...")
t_r4_e1 = doc.tables[14]

# Fila 1: Matriz SIPOC (SOLO SIPOC)
sipoc_blocks = [
    ("MATRIZ SIPOC — PROCESO: APROBACIÓN DE PEDIDOS, FACTURACIÓN Y DESPACHO B2B", True, TEXT_ACCENT),
    (
        "• S (Proveedores / Suppliers): Consultores de Ventas B2B y SDRs; Clientes Corporativos B2B; Buró de crédito (Serasa Experian); Gerente Financiero (aprobador); Centro de Distribución (Joinville/SC) y Transportadoras homologadas.",
        False,
        TEXT_DARK,
    ),
    (
        "• I (Entradas / Inputs): Propuesta comercial firmada en PDF; datos fiscales de registro (CNPJ, Inscripción Estatal, dirección de entrega); puntaje crediticio, protestos y deudas activas; autorización formal de límite por correo; tarifas homologadas de flete (CIF/FOB) y rutas.",
        False,
        TEXT_DARK,
    ),
    (
        "• P (Proceso / Process — 5 macroetapas): (1) Recepción y clasificación manual de propuestas por correo electrónico; (2) Consulta al buró de crédito y revisión histórica en ERP y hoja de cálculo local (40 min/pedido); (3) Solicitud y espera de aprobación de crédito por correo al gerente (24–48 h); (4) Emisión manual de factura fiscal NF-e y documentos de cobro 30/60/90 días; (5) Transmisión manual de orden de expedición y flete al CD Joinville/SC.",
        False,
        TEXT_DARK,
    ),
    (
        "• O (Salidas / Outputs): Orden de venta registrada en el ERP; expediente y dictamen crediticio del cliente; autorización formal de facturación a plazo; documento auxiliar DANFE, archivo XML de NF-e y recibos bancarios de cobro; lista de empaque (Picking List) y guía de embarque.",
        False,
        TEXT_DARK,
    ),
    (
        "• C (Clientes / Customers): Asistentes financieros (análisis de crédito); Gerente Financiero (autorización); Contabilidad y Facturación; Cliente comprador B2B (recepción de factura/mercancía); Equipo de despacho del CD Joinville y Transportadora.",
        False,
        TEXT_DARK,
    ),
]
write_cell_blocks(find_row_by_label(t_r4_e1, "Matriz SIPOC"), sipoc_blocks, size=9)

# Fila 2: Diagrama de Ishikawa (SOLO 6M + imagen 05_diagrama_ishikawa_6m.png)
ishikawa_blocks = [
    ("DIAGRAMA DE ISHIKAWA (6M) — RETRASO DE 5 DÍAS EN CIERRE CONTABLE Y CICLO B2B", True, TEXT_ACCENT),
    (
        "• 1. Método (Procesos): Ausencia de procedimientos operativos estándar (POP) documentados; flujo dependiente de correos informales; inexistencia de matriz automática de autorización de crédito; condiciones de flete CIF/FOB no validadas antes del cierre.",
        False,
        TEXT_DARK,
    ),
    (
        "• 2. Máquina (Sistemas y Tecnología): ERP legado sin integración API; ausencia de OCR/IA para lectura automática de propuestas PDF; dependencia de 3 hojas de cálculo locales desconectadas (control de límites, lista de precios y verificación de fletes); 40 min/pedido consultando manualmente el buró.",
        False,
        TEXT_DARK,
    ),
    (
        "• 3. Mano de Obra (Personas): Equipo financiero saturado con digitación repetitiva (31.2% de las bajas de personal se deben a sobrecarga manual y sistemas lentos); agotamiento en cierres mensuales; liderazgo que centraliza aprobaciones y frena el flujo (40.6% de rotación vinculada a liderazgo).",
        False,
        TEXT_DARK,
    ),
    (
        "• 4. Material (Insumos y Documentos): Propuestas comerciales con campos incompletos enviadas por vendedores; divergencia frecuente entre los códigos de producto/precios de la propuesta y el catálogo del ERP (6.8% de NF-e emitidas con error); falta de comprobante de domicilio y datos fiscales validados al momento de la venta.",
        False,
        TEXT_DARK,
    ),
    (
        "• 5. Medición (Indicadores): Inexistencia de indicadores de SLA (tiempo de respuesta por etapa) monitoreados en tiempo real; la dirección descubre los desvíos recién al cierre mensual; falta de visibilidad del volumen de pedidos represados por área.",
        False,
        TEXT_DARK,
    ),
    (
        "• 6. Medio Ambiente (Cultura y Comunicación): Distancia operativa y fricción diaria entre Comercial (São Paulo) y el CD (Joinville/SC); cultura reactiva de 'apagar incendios' en lugar de corregir causas raíz.",
        False,
        TEXT_DARK,
    ),
    ("__IMG__", IMG_ISHIKAWA, 5.2),
]
write_cell_blocks(find_row_by_label(t_r4_e1, "Diagrama de Ishikawa"), ishikawa_blocks, size=9)

# Fila 3: Las 3 causas principales (SOLO 3 causas cuantificadas)
tres_causas = [
    ("LAS 3 CAUSAS PRINCIPALES QUE GENERAN RETRASOS Y RETRABAJO", True, TEXT_ACCENT),
    (
        "1. Homologación manual de crédito y cuello de botella gerencial ($1,250,000/año): Cada pedido requiere 40 minutos de digitación manual entre el ERP, el portal de Serasa y una hoja de cálculo local, más 24 a 48 horas de espera en la bandeja del Gerente Financiero (incluso para montos menores). Excede la meta máxima de 4 horas en +44 horas y provoca cancelaciones directas de pedidos urgentes (además de $213,600 trabados en el pipeline B2B).",
        False,
        TEXT_DARK,
    ),
    (
        "2. Transcripción manual de propuestas PDF hacia el ERP y divergencias de lista de precios ($1,350,000/año combinados: $960,000 en fletes duplicados/reentregas + $390,000 en cancelaciones/intereses por NF-e erróneas): Copiar a mano códigos de producto, datos fiscales y fletes CIF/FOB dispara los errores en facturas emitidas al 6.8% (meta <0.5%) y eleva reentregas/fletes exprés al 2.8% de la facturación (meta 0.8%).",
        False,
        TEXT_DARK,
    ),
    (
        "3. Cobranza no automatizada sin alertas ni control de SLA en tiempo real ($1,110,000/año en PDD + $180,000/año en horas extras de cierre): La gestión manual de recordatorios por correo elevó la morosidad B2B >90 días al 3.4% de los ingresos (meta 1.2%), mientras la conciliación manual entre 3 hojas de Excel retrasa el cierre contable mensual de 2 a 7 días hábiles (+5 días).",
        False,
        TEXT_DARK,
    ),
]
write_cell_blocks(find_row_by_label(t_r4_e1, "Las 3 causas principales"), tres_causas, size=9)

# Fila 4: Intervención prioritaria recomendada
intervencion_blocks = [
    ("INTERVENCIÓN PRIORITARIA RECOMENDADA: HOMOLOGACIÓN DE CRÉDITO + OCR", True, TEXT_ACCENT),
    (
        "• Cuello de botella a resolver primero: El flujo de recepción de propuestas PDF y homologación de crédito B2B (Pasos 1 al 4 del mapeo AS-IS).",
        False,
        TEXT_DARK,
    ),
    (
        "• Por qué atacarlo primero (justificación financiera y operativa): Es el punto de mayor impacto económico individual ($1,250,000/año en pedidos cancelados, equivalente al 32.1% de los $3,890,000 de pérdidas por cuellos de botella) y actúa como detonante de los demás retrasos: al automatizar la lectura de la propuesta PDF con OCR desde el origen, se eliminan en un mismo paso los errores de transcripción que causan NF-e erróneas ($390K) y reentregas en el CD ($960K), liberando 1,400 horas/año del equipo financiero.",
        False,
        TEXT_DARK,
    ),
    (
        "• Plan táctico en 3 pasos: (Etapa 1 — Meses 1–2) Implementar OCR + validación automática de registro fiscal, SKU y tarifa de flete sobre el PDF; (Etapa 2 — Meses 2–3) Conectar API del buró de crédito con reglas de autorización automática (<4 h para pedidos ≤$50K y puntaje >700); (Etapa 3 — Meses 3–5) Activar alertas predictivas de cobranza PDD y tablero de SLA en tiempo real.",
        False,
        TEXT_DARK,
    ),
]
write_cell_blocks(find_row_by_label(t_r4_e1, "Intervención prioritaria"), intervencion_blocks, size=9)

# ─── 8. RUTA 4 — ETAPA 2 OPCIONAL (Tabla 15) ──────────────────────────────────
print("Llenando: Ruta 4 — Etapa 2 Opcional (Tabla 15)...")
t_r4_e2 = doc.tables[15]

# Fila 1: Prompts para procesar la hoja de cálculo financiera (SOLO 3 prompts)
prompts_blocks = [
    ("3 PROMPTS ESTRUCTURADOS UTILIZADOS EN CLAUDE (ETAPA 2)", True, TEXT_ACCENT),
    (
        "Prompt 1 — Auditoría Financiera Completa del Excel: «Actúa como Controller Financiero Senior. Audita '05_Finanzas_Presupuesto_vs_Real.xlsx' (3 hojas): (1) confirma si existen fórmulas dinámicas o solo valores estáticos; (2) valida sumas horizontales T1–T4 y verticales de Ingresos Brutos ($48.5M vs $48.6M), Netos ($39.02M), EBITDA ($5.77M vs $9.848M) y Lucro Líquido ($3.1086M vs $5.96508M); (3) cuantifica las 5 partidas de mayor sobrecosto y qué porcentaje de la brecha de EBITDA explican; (4) detecta discrepancias de ingresos entre Hoja 1 y Hoja 2 y calcula el margen bruto ponderado real; (5) suma el impacto anual de los 5 cuellos de botella de la Hoja 3.»",
        False,
        TEXT_DARK,
    ),
    (
        "Prompt 2 — Generación del Panel Ejecutivo Interactivo (Artifact): «Actúa como Arquitecto de Software. Diseña un dashboard ejecutivo en HTML, CSS y JavaScript puro con Chart.js vía CDN bajo estética oscura minimalista (#0a0a0f, acento dorado #c8a84b) alimentado desde 'metrics.json'. Incluye 5 pestañas: (1) DRE 2026 con KPIs y gráficos T1–T4; (2) Anomalías y hallazgos de auditoría; (3) Simulador What-If T1 2027 con deslizadores en tiempo real; (4) Diagnóstico Lean (SIPOC + Ishikawa 6M en SVG); y (5) Ruta 0 (AI Canvas, Matriz Esfuerzo×Impacto y cumplimiento legal de Perú).»",
        False,
        TEXT_DARK,
    ),
    (
        "Prompt 3 — Modelado Predictivo T1 2027 (Inercial vs. IA): «Actúa como Analista Financiero Senior. Tomando como base real el T4 2026 (B2B $9,050,000 y D2C $4,350,000) y las tasas impositivas verificadas (17.0% sobre ingresos brutos y 34.0% IRPJ/CSLL sobre utilidad antes de impuestos), proyecta el T1 2027 en USD comparando: Escenario A Inercial (B2B +5.0% QoQ, D2C +8.0% QoQ, 0% convergencia) vs. Escenario B Optimizado con IA Fase 1 (B2B +7.5% QoQ, D2C +8.0% QoQ, 50% de convergencia hacia ratios presupuestados en las 5 partidas críticas). Detalla supuestos y deltas de EBITDA y Lucro Líquido.»",
        False,
        TEXT_DARK,
    ),
]
write_cell_blocks(find_row_by_label(t_r4_e2, "Prompts para procesar"), prompts_blocks, size=9)

# Fila 2: Panel o informe generado (Descripción 5 pestañas + 2 PNGs)
panel_blocks = [
    ("PANEL EJECUTIVO INTERACTIVO GENERADO (web/index.html — 5 PESTAÑAS)", True, TEXT_ACCENT),
    (
        "Se construyó un prototipo web autónomo (HTML/CSS/JS puro + Chart.js CDN) en estética corporativa oscura de Taranis Black, conectado a 'web/metrics.json' generado y validado por 'scripts/audit_taranis.py': (1) Resumen & DRE 2026 (4 tarjetas KPI, gráficos trimestrales Presupuestado vs. Real y tabla de resultados); (2) Anomalías & Auditoría (ranking de las 5 fugas por -$3.48M y 3 hallazgos de integridad del Excel); (3) Simulador What-If T1 2027 (deslizadores de convergencia 0–100%, crecimiento B2B 2–12% y D2C 2–15%); (4) Diagnóstico Lean (matriz SIPOC + diagrama Ishikawa 6M en SVG + causas raíz); y (5) Ruta 0 (AI Canvas de 8 bloques, Matriz Esfuerzo×Impacto, métricas de People Analytics y marco legal de Perú/LGPD).",
        False,
        TEXT_DARK,
    ),
    ("__IMG__", IMG_EBITDA, 4.9),
    ("__IMG__", IMG_ANOMALIAS, 4.9),
]
write_cell_blocks(find_row_by_label(t_r4_e2, "Panel o informe generado"), panel_blocks, size=9)

# Fila 3: Anomalías identificadas (SOLO 5 anomalías -$3.48M + 3 hallazgos Excel)
anomalias_blocks = [
    ("5 ANOMALÍAS CRÍTICAS (-$3,480,000 = 85.3% DE LA BRECHA DE EBITDA)", True, TEXT_ACCENT),
    (
        "• Fletes y Logística de Entrega CD: +$1,360,000 de sobrecosto ($3,740,000 real vs. $2,380,000 presupuestado; +57.1%).",
        False,
        TEXT_DARK,
    ),
    (
        "• Cancelaciones y Descartes por Retraso Logístico: +$675,000 ($1,235,000 real vs. $560,000 presupuestado; +120.5%).",
        False,
        TEXT_DARK,
    ),
    (
        "• Provisión para Deudores Dudosos (PDD / Morosidad B2B): +$670,000 ($1,110,000 real vs. $440,000 presupuestado; +152.3%).",
        False,
        TEXT_DARK,
    ),
    (
        "• Reentregas y Multas por Divergencia de Pedido: +$515,000 ($725,000 real vs. $210,000 presupuestado; +245.2%).",
        False,
        TEXT_DARK,
    ),
    (
        "• Gastos Administrativos y Sistemas Legados: +$260,000 ($2,020,000 real vs. $1,760,000 presupuestado; +14.8%).",
        False,
        TEXT_DARK,
    ),
    (
        "• Suma de las 5 anomalías: $3,480,000, que explican el 85.3% de la caída total del EBITDA (-$4,078,000: $5,770,000 real vs. $9,848,000 presupuestado).",
        True,
        TEXT_DARK,
    ),
    ("3 HALLAZGOS DE AUDITORÍA DEL ARCHIVO EXCEL", True, TEXT_ACCENT),
    (
        "1. Cero (0) fórmulas dinámicas: Todas las celdas de las 3 hojas contienen valores estáticos digitados manualmente, exponiendo los cierres a errores humanos de consolidación.",
        False,
        TEXT_DARK,
    ),
    (
        "2. Descuadre de $1,100,000 entre hojas: La Hoja 1 ('Resultados_trimestrales') reporta $48,500,000 en ingresos brutos reales, mientras la Hoja 2 ('Ingresos_por_producto') totaliza $47,400,000 (y $48.6M vs. $48.0M en presupuesto).",
        False,
        TEXT_DARK,
    ),
    (
        "3. Subestimación del margen bruto consolidado: El margen bruto ponderado calculado sobre la participación y margen de las 4 líneas de productos de la Hoja 2 es 45.04% (45.0%), superior al 43.8% declarado en la fila de total.",
        False,
        TEXT_DARK,
    ),
]
write_cell_blocks(find_row_by_label(t_r4_e2, "Anomalías identificadas"), anomalias_blocks, size=9)

# Fila 4: Proyección para el próximo trimestre (SOLO T1 2027 en USD + supuestos + 03_proyeccion_t1_2027.png)
proyeccion_blocks = [
    ("PROYECCIÓN FINANCIERA T1 2027 (EXPRESADA EN USD)", True, TEXT_ACCENT),
    (
        f"• Escenario Inercial (Sin IA): Ingresos Brutos {usd(proj['inercial']['ingresos_brutos'])} | Ingresos Netos {usd(proj['inercial']['ingresos_netos'])} | EBITDA {usd(proj['inercial']['ebitda'])} ({proj['inercial']['margen_ebitda']:.2f}% s/ brutos) | Lucro Líquido {usd(proj['inercial']['lucro_liquido'])}.",
        False,
        TEXT_DARK,
    ),
    (
        f"• Escenario Optimizado con IA (Fase 1): Ingresos Brutos {usd(proj['ia_fase1']['ingresos_brutos'])} | Ingresos Netos {usd(proj['ia_fase1']['ingresos_netos'])} | EBITDA {usd(proj['ia_fase1']['ebitda'])} ({proj['ia_fase1']['margen_ebitda']:.2f}% s/ brutos) | Lucro Líquido {usd(proj['ia_fase1']['lucro_liquido'])}.",
        False,
        TEXT_DARK,
    ),
    (
        f"• Impacto Incremental (IA vs. Inercial en T1 2027): +$226,250 en Ingresos Brutos | +{usd(proj['delta']['ebitda'])} en EBITDA (+61.6%) | +{usd(proj['delta']['lucro_liquido'])} en Lucro Líquido (+84.1%).",
        True,
        TEXT_DARK,
    ),
    ("SUPUESTOS EXPLÍCITOS DEL MODELO (audit_taranis.py)", True, TEXT_ACCENT),
    (
        "• Base de partida T4 2026 real: Canal B2B $9,050,000 y Canal D2C $4,350,000 (Total T4: $13,400,000).",
        False,
        TEXT_DARK,
    ),
    (
        "• Crecimiento QoQ: Inercial (+5.0% B2B, +8.0% D2C); Optimizado con IA (+7.5% B2B por liberación de crédito en <4 h y desbloqueo de $213,600 en pipeline, +8.0% D2C).",
        False,
        TEXT_DARK,
    ),
    (
        "• Convergencia operativa: En el escenario IA se aplica 50% de cierre de brecha entre el gasto real T4 y el presupuestado T4 en las 5 partidas críticas (cancelaciones sobre ingresos, fletes CD, PDD, reentregas y sistemas legados).",
        False,
        TEXT_DARK,
    ),
    (
        "• Cargas fiscales y costos proporcionales: Impuestos sobre ventas fijos en 17.0% sobre Ingresos Brutos (ICMS/PIS/COFINS); IRPJ/CSLL de 34.0% sobre utilidad antes de impuestos (EBT); CMV, gastos comerciales y financieros proporcionales al ratio real del T4 2026; marketing institucional fijo en nivel T4 ($560,000).",
        False,
        TEXT_DARK,
    ),
    ("__IMG__", IMG_PROYECCION, 5.0),
]
write_cell_blocks(find_row_by_label(t_r4_e2, "Proyección para el próximo"), proyeccion_blocks, size=9)

# ─── 9. ANEXO DE EVIDENCIAS (Tabla 18) ────────────────────────────────────────
print("Llenando: Anexo de Evidencias (Tabla 18)...")
evidencias_data = [
    [
        "scripts/audit_taranis.py",
        "Script Python de auditoría integral del Excel financiero, People Analytics y B2B; valida 7 KPIs, 5 anomalías, descuadre de $1.1M y genera proyección T1 2027.",
        "[PEGAR_ENLACE_PUBLICO]",
        "N/A (código fuente)",
        "Ejecutar para regenerar web/metrics.json con aserciones automáticas.",
    ],
    [
        "web/metrics.json",
        "Archivo JSON auditado con todos los KPIs, series trimestrales, anomalías, cuellos de botella y proyecciones usadas por el tablero.",
        "[PEGAR_ENLACE_PUBLICO]",
        "N/A (datos JSON)",
        "Fuente única de datos para web/app.js y scripts.",
    ],
    [
        "web/index.html (Panel Web)",
        "Dashboard ejecutivo interactivo en HTML/CSS/JS puro + Chart.js con 5 pestañas, simulador What-If T1 2027, SIPOC + Ishikawa SVG y Ruta 0.",
        "[PEGAR_ENLACE_PUBLICO]",
        "Capturas verificadas en navegador",
        "Abrir vía servidor local o GitHub Pages.",
    ],
    [
        "evidencias/01_ebitda_trimestral_2026.png",
        "Gráfico comparativo de EBITDA trimestral 2026 (Presupuestado vs. Real) en fondo oscuro corporativo (180 dpi).",
        "[PEGAR_ENLACE_PUBLICO]",
        "Insertada en Ruta 4 Etapa 2",
        "Evidencia visual del deterioro T3–T4.",
    ],
    [
        "evidencias/02_top5_anomalias_costo.png",
        "Gráfico horizontal de las 5 anomalías operativas que suman $3,480,000 (85.3% de la brecha de EBITDA).",
        "[PEGAR_ENLACE_PUBLICO]",
        "Insertada en Ruta 4 Etapa 2",
        "Respalda priorización de fugas operativas.",
    ],
    [
        "evidencias/03_proyeccion_t1_2027.png",
        "Comparativa visual T1 2027 (Escenario Inercial vs. IA Fase 1) en Ingresos Brutos, EBITDA y Lucro Líquido.",
        "[PEGAR_ENLACE_PUBLICO]",
        "Insertada en Ruta 4 Etapa 2",
        "Evidencia cuantitativa del caso de negocio.",
    ],
    [
        "evidencias/04_matriz_esfuerzo_impacto.png",
        "Matriz visual Esfuerzo × Impacto con las 4 iniciativas de IA ubicadas en cuadrantes y ROI anual.",
        "[PEGAR_ENLACE_PUBLICO]",
        "Ver archivo PNG en evidencias/",
        "Respalda Ruta 0 Etapa 2.",
    ],
    [
        "evidencias/05_diagrama_ishikawa_6m.png",
        "Diagrama de Ishikawa (6M) en alta resolución con las 6 espinas de causa raíz del retraso de 5 días.",
        "[PEGAR_ENLACE_PUBLICO]",
        "Insertada en Ruta 4 Etapa 1",
        "Respalda diagnóstico Lean obligatorio.",
    ],
    [
        "evidencias/prompts_claude_etapa2.md",
        "Documentación completa de los 3 prompts estructurados usados para auditoría, dashboard y proyección T1 2027.",
        "[PEGAR_ENLACE_PUBLICO]",
        "N/A (documento Markdown)",
        "Reproducible en Claude o LLM equivalente.",
    ],
    [
        "entregable/[Reto Taranis Black] - Ruta 4 (Finanzas y Operaciones) - Antony Jean Pier Asto Cuya.docx",
        "Informe ejecutivo oficial completo basado en la plantilla Ruta 4 con Ruta 0, Etapa 1, Etapa 2 y Anexo.",
        "[PEGAR_ENLACE_PUBLICO]",
        "Documento principal",
        "Subir a Google Docs con permiso de lectura.",
    ],
]

t_anexo = doc.tables[18]
while len(t_anexo.rows) > 1:
    t_anexo._tbl.remove(t_anexo.rows[-1]._tr)

for ev in evidencias_data:
    row = t_anexo.add_row()
    for j, val in enumerate(ev):
        if j < len(row.cells):
            write_cell_blocks(row.cells[j], [(val, j == 0, TEXT_DARK)], size=8.5, space_after=1)

# ─── 10. VIDEO DE DEMOSTRACIÓN (Tabla 21) ─────────────────────────────────────
t_video = doc.tables[21]
write_cell_blocks(
    find_row_by_label(t_video, "Enlace del video"),
    [("[OPCIONAL: PEGAR_ENLACE_VIDEO_DEMOSTRACION]", False, TEXT_DARK)],
    size=9.5,
    space_after=0,
)

# ─── GUARDAR ──────────────────────────────────────────────────────────────────
print("Guardando documento...")
doc.save(OUT_FILE)
print(f"Documento guardado correctamente en: {OUT_FILE}")
