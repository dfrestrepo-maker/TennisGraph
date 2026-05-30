# ══════════════════════════════════════════════════════════════
#  modelos/jugador.py
#  Clase Jugador — modelo de datos con analisis por periodo.
#  El periodo puede ser semanal o mensual segun constantes.py
# ══════════════════════════════════════════════════════════════

from datetime import date
from constantes import PERIODO_ANALISIS


def _calcular_periodo(fecha_str):
    """
    Calcula el identificador de periodo segun la configuracion.
    semanal → '2025-W20'
    mensual → '2025-05'
    """
    d = date.fromisoformat(fecha_str)
    if PERIODO_ANALISIS == "mensual":
        return "{}-{:02d}".format(d.year, d.month)
    else:
        iso = d.isocalendar()
        return "{}-W{:02d}".format(iso[0], iso[1])


class Jugador:
    """
    Modelo de datos de un jugador.

    Cada sesion registra:
        - periodo        : semana o mes segun configuracion
        - golpes_practicados : solo los golpes entrenados ese dia
        - hizo_fisico    : bool
        - fisico         : estado 0-100 por aspecto (si hizo_fisico)
        - nota           : texto libre

    Cada partido registra:
        - periodo        : semana o mes del partido
        - errores_golpe  : errores cometidos en el partido
        - fisico         : estado fisico durante el partido
        - analisis_previo: estadisticas de sesiones anteriores al partido
    """

    def __init__(self, nombre, nivel="Intermedio"):
        self.nombre            = nombre
        self.nivel             = nivel
        self.sesiones          = []
        self.partidos          = []
        self.avances           = []
        self.comentarios_coach = []

    # ── Sesion ────────────────────────────────────────────────

    def agregar_sesion(self, golpes_practicados, hizo_fisico,
                       fisico, nota="", fecha=None):
        """
        Registra una sesion de entrenamiento.

        Parametros:
            golpes_practicados (dict): {golpe: errores}
            hizo_fisico        (bool): True/False
            fisico             (dict): {aspecto: valor 0-100}
            nota               (str) : texto libre opcional
            fecha              (str) : 'YYYY-MM-DD' o None para hoy
        """
        fecha = fecha or str(date.today())
        self.sesiones.append({
            "id":                 len(self.sesiones) + 1,
            "fecha":              fecha,
            "periodo":            _calcular_periodo(fecha),
            "golpes_practicados": golpes_practicados,
            "hizo_fisico":        hizo_fisico,
            "fisico":             fisico if hizo_fisico else {},
            "nota":               nota,
        })

    # ── Partido ───────────────────────────────────────────────

    def agregar_partido(self, oponente, resultado,
                        errores_golpe, fisico, fecha=None):
        """
        Registra un partido e incluye el analisis de sesiones previas.
        """
        fecha = fecha or str(date.today())
        self.partidos.append({
            "id":              len(self.partidos) + 1,
            "fecha":           fecha,
            "periodo":         _calcular_periodo(fecha),
            "oponente":        oponente,
            "resultado":       resultado,
            "errores_golpe":   errores_golpe,
            "fisico":          fisico,
            "analisis_previo": self._calcular_analisis_previo(fecha),
        })

    def _calcular_analisis_previo(self, fecha_partido):
        """
        Estadisticas de todas las sesiones hasta la fecha del partido
        (inclusive). Permite comparar entrenamiento vs partido.
        """
        previas = [s for s in self.sesiones
                   if s["fecha"] <= fecha_partido]

        if not previas:
            return {
                "total_sesiones":     0,
                "errores_por_golpe":  {},
                "fisico_promedio":    {},
                "sesiones_con_fisico": 0,
            }

        acum_g  = {}
        count_g = {}
        for s in previas:
            for g, e in s.get("golpes_practicados", {}).items():
                acum_g[g]  = acum_g.get(g, 0) + e
                count_g[g] = count_g.get(g, 0) + 1

        prom_g = {g: round(acum_g[g] / count_g[g], 1)
                  for g in acum_g}

        ses_fis = [s for s in previas if s.get("hizo_fisico")]
        acum_f  = {}
        count_f = {}
        for s in ses_fis:
            for a, v in s.get("fisico", {}).items():
                acum_f[a]  = acum_f.get(a, 0) + v
                count_f[a] = count_f.get(a, 0) + 1

        prom_f = {a: round(acum_f[a] / count_f[a], 1)
                  for a in acum_f}

        return {
            "total_sesiones":     len(previas),
            "errores_por_golpe":  prom_g,
            "fisico_promedio":    prom_f,
            "sesiones_con_fisico": len(ses_fis),
        }

    # ── Periodos ──────────────────────────────────────────────

    def periodos_disponibles(self):
        """Lista de periodos con al menos una sesion, ordenados."""
        vistos = []
        for s in self.sesiones:
            p = s.get("periodo", "?")
            if p not in vistos:
                vistos.append(p)
        return sorted(vistos)

    def sesiones_de_periodo(self, periodo):
        """Sesiones de un periodo especifico."""
        return [s for s in self.sesiones
                if s.get("periodo") == periodo]

    def resumen_periodo(self, periodo):
        """
        Calcula el resumen de un periodo:
        errores por golpe, dias con fisico, promedio fisico.
        """
        sesiones = self.sesiones_de_periodo(periodo)
        if not sesiones:
            return None

        golpes_err  = {}
        golpes_dias = {}
        fis_vals    = {}
        fis_count   = {}

        for s in sesiones:
            for g, e in s.get("golpes_practicados", {}).items():
                golpes_err[g]  = golpes_err.get(g, 0) + e
                golpes_dias[g] = golpes_dias.get(g, 0) + 1
            if s.get("hizo_fisico"):
                for a, v in s.get("fisico", {}).items():
                    fis_vals[a]  = fis_vals.get(a, 0) + v
                    fis_count[a] = fis_count.get(a, 0) + 1

        prom_fis = {a: round(fis_vals[a] / fis_count[a], 1)
                    for a in fis_vals}
        dias_fis = sum(1 for s in sesiones if s.get("hizo_fisico"))

        return {
            "periodo":         periodo,
            "total_sesiones":  len(sesiones),
            "dias_fisico":     dias_fis,
            "golpes_err":      golpes_err,
            "golpes_dias":     golpes_dias,
            "fisico_prom":     prom_fis,
        }

    # ── Avances y comentarios ─────────────────────────────────

    def agregar_avance(self, contenido, tipo="manual"):
        self.avances.append({
            "fecha":     str(date.today()),
            "tipo":      tipo,
            "contenido": contenido,
        })

    def agregar_comentario_coach(self, coach, texto):
        self.comentarios_coach.append({
            "fecha": str(date.today()),
            "coach": coach,
            "texto": texto,
        })

    # ── Serializar ────────────────────────────────────────────

    def a_dict(self):
        return {
            "nombre":            self.nombre,
            "nivel":             self.nivel,
            "sesiones":          self.sesiones,
            "partidos":          self.partidos,
            "avances":           self.avances,
            "comentarios_coach": self.comentarios_coach,
        }

    @classmethod
    def desde_dict(cls, datos):
        j = cls(datos["nombre"], datos.get("nivel", "Intermedio"))
        j.sesiones          = datos.get("sesiones", [])
        j.partidos          = datos.get("partidos", [])
        j.avances           = datos.get("avances", [])
        j.comentarios_coach = datos.get("comentarios_coach", [])
        return j

    def __str__(self):
        return ("Jugador: {}  |  Nivel: {}  |  "
                "Sesiones: {}  |  Partidos: {}").format(
            self.nombre, self.nivel,
            len(self.sesiones), len(self.partidos))