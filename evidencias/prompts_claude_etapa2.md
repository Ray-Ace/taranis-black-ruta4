# Prompts Claude — Ruta 4 Etapa 2 (Dashboard y Proyección)
> Challenge ONE G11 — AI for Business | Taranis Black | Autor: Antony Jean Pier Asto Cuya

---

## Prompt 1 — Auditoría Financiera del Excel

```text
Actúa como Controller Financiero Senior con experiencia en auditoría de ERPs latinoamericanos.
Tengo el archivo `05_Finanzas_Presupuesto_vs_Real.xlsx` de Taranis Black con 3 hojas:
- Hoja 1 (Resultados_trimestrales): DRE anual 2026 con columnas T1-T4 presupuestado/real y totales.
- Hoja 2 (Ingresos_por_producto): desglose por línea de producto con margen bruto por línea.
- Hoja 3 (Cuellos_de_botella_y_costos): 5 métricas operativas con impacto económico anual.

Realiza las siguientes tareas con precisión contable:
1. Confirma que el archivo tiene 0 fórmulas dinámicas (solo valores estáticos).
2. Valida que los totales anuales presupuestados sean: Ingresos Brutos $48,600,000 | EBITDA $9,848,000 | Lucro Líquido $5,965,080.
3. Valida que los totales anuales reales sean: Ingresos Brutos $48,500,000 | Ingresos Netos $39,020,000 | EBITDA $5,770,000 | Lucro Líquido $3,108,600.
4. Calcula el delta absoluto de las 5 partidas con mayor sobrecosto: Fletes CD, Cancelaciones, PDD, Reentregas/Multas y Sistemas Legados. Suma total y porcentaje que explican de la brecha de EBITDA.
5. Detecta y cuantifica el descuadre entre el total de Ingresos Brutos en la Hoja 1 vs. la suma de la Hoja 2 por productos.
6. Calcula el margen bruto ponderado real usando la participación (%) de cada línea de producto.
7. Suma el impacto anual de los 5 cuellos de botella de la Hoja 3.

Presenta los resultados en formato de tabla Markdown con columnas: Cuenta | Presupuestado | Real | Variación USD | Variación %.
Al final, agrega un párrafo de hallazgos de auditoría con recomendación de acción inmediata.
```

---

## Prompt 2 — Dashboard Ejecutivo Interactivo

```text
Actúa como Arquitecto de Software Full-Stack especializado en dashboards de business intelligence.
Necesito un panel ejecutivo HTML/CSS/JavaScript puro (sin Node.js ni React) para Taranis Black
que cargue datos desde un archivo `metrics.json` y renderice Chart.js (CDN).

Requisitos de diseño:
- Estética corporativa oscura: fondo #0a0a0f, tarjetas #16161f, acento dorado #c8a84b, peligro #e05252.
- Tipografía: Inter (Google Fonts) + JetBrains Mono para números.
- Completamente responsive; funciona localmente sin servidor.

Estructura de 5 pestañas:
1. DRE 2026: 4 KPI cards + gráfico de barras EBITDA e Ingresos Netos (T1-T4 Ppto vs Real) + tabla resumen.
2. Anomalías: 3 hallazgos de auditoría + gráfico horizontal top 5 anomalías + tabla detalle.
3. Simulador T1 2027: 3 sliders (convergencia 0-100%, B2B crecimiento 2-12%, D2C crecimiento 2-15%) que recalculan en tiempo real EBITDA y Lucro Líquido comparando Inercial vs IA usando la fórmula:
   - Brutos = t4_b2b*(1+b2b_g) + t4_d2c*(1+d2c_g)
   - EBITDA = interpola ratio margin entre inercial y ia_fase1 según convergencia
   - EBT = EBITDA - 1.5% brutos (financiero)
   - Lucro = max(EBT,0) * (1 - 0.34) [IRPJ/CSLL]
4. SIPOC + Ishikawa 6M: tabla SIPOC del flujo B2B + SVG nativo del diagrama de Ishikawa con 6 espinas + tarjetas de 3 causas raíz + tabla de intervención prioritaria 3 etapas.
5. Ruta 0: AI Canvas 8 bloques en grid + Matriz Esfuerzo×Impacto visual en 4 cuadrantes + 4 KPI cards de People Analytics + marco legal Perú en 4 cards.

Genera los 3 archivos: index.html, styles.css y app.js.
El app.js debe leer metrics.json via fetch(), ser modular (una función por tab) y mantener un chart.js instance para evitar memory leaks al cambiar sliders.
```

---

## Prompt 3 — Proyección Financiera T1 2027 con What-If

```text
Actúa como Analista Financiero Senior especializado en modelado predictivo para empresas B2B/D2C latinoamericanas.
Tengo la DRE anual 2026 auditada de Taranis Black. Necesito proyectar el T1 2027 bajo dos escenarios.

Datos de base T4 2026 (real):
- Ingreso B2B: $9,050,000 | Ingreso D2C: $4,350,000
- Impuesto incidentes (ICMS/PIS/COFINS): 17.0% sobre Ingresos Brutos (verificado del DRE)
- IRPJ + CSLL: 34.0% sobre EBT positivo
- Cancelaciones ratio T4: $420,000 / $13,400,000 = 3.13% s/ brutos
- Cancelaciones ppto T4: $160,000 / $13,800,000 = 1.16% s/ brutos
- Fretes real T4: $1,220,000 | Fretes ppto T4: $680,000
- PDD real T4: $390,000 | PDD ppto T4: $125,000
- Reentregas real T4: $260,000 | Reentregas ppto T4: $60,000
- Sistemas real T4: $590,000 | Sistemas ppto T4: $480,000

Escenario A — Inercial (Sin IA):
- B2B crece +5.0% QoQ, D2C +8.0% QoQ
- Todos los ratios de gasto se mantienen iguales a T4 2026 real (0% convergencia)
- Calcula: Ingresos Brutos, Ingresos Netos, CMV, Lucro Bruto, OPEX desglosado, EBITDA, EBT, IRPJ, Lucro Líquido

Escenario B — IA Fase 1 (50% convergencia en 5 anomalías críticas):
- B2B crece +7.5% QoQ, D2C +8.0% QoQ
- Aplica 50% de convergencia hacia el ratio presupuestado en: Cancelaciones, Fretes, PDD, Reentregas, Sistemas
  Formula convergencia: gasto_ajustado = gasto_real - (gasto_real - gasto_ppto) * 0.50
- Mantén todos los demás ratios iguales al Escenario A

Para cada escenario presenta:
1. Tabla DRE completa T1 2027 (mismo formato que el Excel original)
2. Margen EBITDA %
3. Delta Escenario B vs A: ΔEBITDA y ΔLucro Líquido en USD y %
4. ROI implícito de la inversión en IA Fase 1 (~$180K) calculado sobre el delta anualizado

Supuesto explícito: CMV = (materia_prima + mano_de_obra) manteniendo ratio T4 sobre Ingresos Brutos.
Presenta en tabla Markdown con subtotales y una sección de supuestos al final.
```

---

## Notas de Uso

| Prompt | Herramienta usada | Propósito |
|--------|-------------------|-----------|
| Prompt 1 | Claude Sonnet (modo análisis) + Python pandas | Auditoría completa del Excel financiero, confirmación de 7 KPIs numéricos y cuantificación de 5 anomalías |
| Prompt 2 | Claude Sonnet (Artifacts) | Generación del panel ejecutivo interactivo completo en 3 archivos HTML/CSS/JS |
| Prompt 3 | Claude Sonnet (modo razonamiento) | Modelado financiero de proyección T1 2027 bajo 2 escenarios con formulación explícita |

> **Resultado verificado:** Los 3 prompts, aplicados en secuencia, producen outputs auditables cuya consistencia se verifica mediante `scripts/audit_taranis.py` que valida todos los números clave contra los datos fuente del Excel.
