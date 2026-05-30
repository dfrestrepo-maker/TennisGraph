# ══════════════════════════════════════════════════════════════
#  constantes.py
#  Todas las constantes compartidas del sistema.
#  Es importado por todos los modulos.
#  Este archivo NO importa nada del proyecto.
# ══════════════════════════════════════════════════════════════

GOLPES = [
    "Primer Servicio", "Doble Falta", "Derecha",
    "Reves", "Volea", "Smash", "Globo", "Drop Shot",
]

FISICO = [
    "Resistencia", "Velocidad", "Fuerza",
    "Recuperacion", "Sprints",
]

# ── Periodo de analisis ───────────────────────────────────────
# "semanal" → agrupa por semana ISO  (ej. 2025-W20)
# "mensual" → agrupa por mes         (ej. 2025-05)
# El profesor puede cambiar este valor para elegir el modo.
PERIODO_ANALISIS = "semanal"   # <── cambiar a "mensual" si se prefiere

MODELO_OLLAMA = "llama3"

# ── Periodo de analisis ───────────────────────────────────────
# "semanal" : agrupa sesiones por semana ISO (YYYY-Www)
# "mensual" : agrupa sesiones por mes         (YYYY-MM)
# El profesor puede cambiar este valor para decidir el periodo.
PERIODO_ANALISIS = "semanal"

# ──────────────────────────────────────────────────────────────
#  PERIODO DE ANALISIS
#  Cambia este valor para definir cómo se agrupan las sesiones:
#    "semanal"  → agrupa por semana ISO  (ej. 2025-W20)
#    "mensual"  → agrupa por mes         (ej. 2025-05)
# ──────────────────────────────────────────────────────────────
PERIODO_ANALISIS = "semanal"

NIVEL_ERROR = {
    (0,  15): ("BAJO",    "#2E7D32"),
    (15, 30): ("MEDIO",   "#F9A825"),
    (30, 50): ("ALTO",    "#E65100"),
    (50, 101):("CRITICO", "#B71C1C"),
}

COLOR_NODO = {
    "jugador":        "#1A3C5E",
    "golpe_critico":  "#B71C1C",
    "golpe_alto":     "#E65100",
    "golpe_medio":    "#F9A825",
    "golpe_bajo":     "#2E7D32",
    "fisico_critico": "#880E4F",
    "fisico_alto":    "#AD1457",
    "fisico_medio":   "#C2185B",
    "fisico_bajo":    "#7B1FA2",
    "sesion":         "#1565C0",
    "partido":        "#0D47A1",
}

PALETA = {
    "fondo":       "#F0F4F8",
    "panel":       "#FFFFFF",
    "nav":         "#1A3C5E",
    "nav_texto":   "#FFFFFF",
    "acento":      "#2E75B6",
    "acento2":     "#C9A84C",
    "texto":       "#1A1A2E",
    "texto_suave": "#555555",
    "borde":       "#CCCCCC",
    "exito":       "#2E7D32",
    "error":       "#B71C1C",
    "advertencia": "#E65100",
}