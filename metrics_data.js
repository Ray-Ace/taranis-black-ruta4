window.TARANIS_METRICS = {
  "meta": {
    "empresa": "Taranis Black",
    "ejercicio": "2026",
    "moneda": "USD",
    "autor": "Antony Jean Pier Asto Cuya",
    "challenge": "ONE G11 — AI for Business | Ruta 4"
  },
  "auditoria": {
    "formulas_dinamicas": 0,
    "descuadre_ingresos_h1_h2": 1100000,
    "margen_bruto_ponderado_real_pct": 45.04,
    "margen_bruto_declarado_pct": 43.8
  },
  "dre_anual": {
    "ingresos_brutos_ppto": 48600000,
    "ingresos_brutos_real": 48500000,
    "ingresos_netos_real": 39020000,
    "ebitda_ppto": 9848000,
    "ebitda_real": 5770000,
    "ebitda_var_pct": -41.4,
    "lucro_liquido_ppto": 5965080,
    "lucro_liquido_real": 3108600,
    "lucro_var_pct": -47.9
  },
  "trimestral": {
    "quarters": [
      "T1",
      "T2",
      "T3",
      "T4"
    ],
    "ebitda_ppto": [
      2111000,
      2247000,
      2601000,
      2889000
    ],
    "ebitda_real": [
      1780500,
      1832500,
      1155000,
      1002000
    ],
    "netos_ppto": [
      8761000,
      9332000,
      10391000,
      11294000
    ],
    "netos_real": [
      8810500,
      9512500,
      9995000,
      10702000
    ],
    "brutos_ppto": [
      10700000,
      11400000,
      12700000,
      13800000
    ],
    "brutos_real": [
      10850000,
      11750000,
      12500000,
      13400000
    ]
  },
  "anomalias": {
    "items": [
      {
        "nombre": "Fletes CD",
        "delta": 1360000
      },
      {
        "nombre": "Cancelaciones",
        "delta": 675000
      },
      {
        "nombre": "PDD / Inadimplencia",
        "delta": 670000
      },
      {
        "nombre": "Reentregas / Multas",
        "delta": 515000
      },
      {
        "nombre": "Sistemas Legados",
        "delta": 260000
      }
    ],
    "total": 3480000,
    "pct_brecha_ebitda": 85.3,
    "brecha_ebitda_total": 4078000
  },
  "cuellos_botella": {
    "items": [
      {
        "nombre": "Tiempo medio de cierre contábil Mensal",
        "costo_anual": 180000
      },
      {
        "nombre": "Tiempo de Homologación de Crédito de Solicitud B2B",
        "costo_anual": 1250000
      },
      {
        "nombre": "Reentregas y Fretes Expressos de Emergencia",
        "costo_anual": 960000
      },
      {
        "nombre": "Divergencia en Boletos Faturados Emitidos",
        "costo_anual": 390000
      },
      {
        "nombre": "Inadimplencia B2B sobre 90 días",
        "costo_anual": 1110000
      }
    ],
    "total_anual": 3890000
  },
  "proyeccion_t1_2027": {
    "inercial": {
      "b2b_growth": 0.05,
      "d2c_growth": 0.08,
      "convergencia_pct": 0,
      "ingresos_brutos": 14200500,
      "ingresos_netos": 11341325,
      "ebitda": 1242269,
      "margen_ebitda": 8.75,
      "lucro_liquido": 596081
    },
    "ia_fase1": {
      "b2b_growth": 0.075,
      "d2c_growth": 0.08,
      "convergencia_pct": 50,
      "ingresos_brutos": 14426750,
      "ingresos_netos": 11661982,
      "ebitda": 2007639,
      "margen_ebitda": 13.92,
      "lucro_liquido": 1097659
    },
    "delta": {
      "ebitda": 765370,
      "lucro_liquido": 501578
    },
    "supuestos": {
      "tax_incidentes_pct": 17.0,
      "irpj_csll_pct": 34.0,
      "t4_b2b_base": 9050000,
      "t4_d2c_base": 4350000
    }
  },
  "people_analytics": {
    "total_activos": 280,
    "total_desvinculados": 64,
    "turnover_anual_pct": 22.8,
    "pct_salidas_liderazgo": 40.6,
    "pct_salidas_sobrecarga_manual": 31.2
  },
  "b2b_pipeline": {
    "total_leads": 20,
    "pipeline_total": 4693630,
    "pipeline_trabado": 213600
  },
  "matriz_esfuerzo_impacto": [
    {
      "id": 1,
      "iniciativa": "OCR + Reglas de Alzada de Crédito",
      "esfuerzo": 2,
      "impacto": 5,
      "cuadrante": "Quick Win",
      "plazo": "0-3 meses",
      "roi_estimado": "$1,250,000/año"
    },
    {
      "id": 2,
      "iniciativa": "Automatización NF-e y Conciliación ERP",
      "esfuerzo": 3,
      "impacto": 5,
      "cuadrante": "Proyectos Clave",
      "plazo": "3-6 meses",
      "roi_estimado": "$960,000/año"
    },
    {
      "id": 3,
      "iniciativa": "Dashboard BI + Alertas de PDD",
      "esfuerzo": 2,
      "impacto": 4,
      "cuadrante": "Quick Win",
      "plazo": "1-2 meses",
      "roi_estimado": "$1,110,000/año"
    },
    {
      "id": 4,
      "iniciativa": "Modernización ERP / Integración API",
      "esfuerzo": 5,
      "impacto": 5,
      "cuadrante": "Proyectos Clave",
      "plazo": "6-12 meses",
      "roi_estimado": "$3,890,000 potencial"
    }
  ]
};
