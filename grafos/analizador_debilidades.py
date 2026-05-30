# ══════════════════════════════════════════════════════════════
#  grafos/analizador_debilidades.py
#  Clase AnalizadorDebilidades — analiza el grafo por periodos.
# ══════════════════════════════════════════════════════════════

from constantes import NIVEL_ERROR, COLOR_NODO, PERIODO_ANALISIS


class AnalizadorDebilidades:
    """
    Analiza el grafo de rendimiento del jugador.

    Trabaja con nodos tipo 'periodo' (PER-...) que agrupan
    sesiones por semana o mes segun la configuracion.
    """

    def __init__(self, jugador, G):
        self.jugador = jugador
        self.G       = G

    # ── Debilidades globales ──────────────────────────────────

    def debilidades_globales(self):
        """
        Acumula errores por nombre de golpe en todos los periodos.

        Retorna:
            [(golpe, total, prom_por_dia), ...] desc por total
        """
        acum = {}
        dias = {}
        for nodo, attrs in self.G.nodes(data=True):
            if attrs.get("tipo") == "golpe":
                g = attrs["nombre"]
                acum[g] = acum.get(g, 0) + attrs.get("total", 0)
                dias[g] = dias.get(g, 0) + attrs.get("dias",  0)

        resultado = [
            (g, acum[g], round(acum[g] / (dias[g] or 1), 1))
            for g in acum
        ]
        resultado.sort(key=lambda x: x[1], reverse=True)
        return resultado

    def debilidades_fisicas_globales(self):
        """
        Acumula deficit fisico por aspecto en todos los periodos.

        Retorna:
            [(aspecto, deficit_promedio), ...] desc
        """
        acum  = {}
        count = {}
        for nodo, attrs in self.G.nodes(data=True):
            if attrs.get("tipo") == "fisico":
                a = attrs["nombre"]
                acum[a]  = acum.get(a, 0) + attrs.get("deficit", 0)
                count[a] = count.get(a, 0) + 1

        resultado = [
            (a, round(acum[a] / (count[a] or 1), 1))
            for a in acum
        ]
        resultado.sort(key=lambda x: x[1], reverse=True)
        return resultado

    # ── Analisis por periodo ──────────────────────────────────

    def analisis_periodo(self, periodo):
        """
        Detalla los golpes y fisico de un periodo especifico.

        Retorna dict con:
            golpes  : [(golpe, total, prom, dias), ...] desc
            fisico  : [(aspecto, prom, deficit), ...] desc
            partido : dict del partido del periodo o None
        """
        nid_per = "PER-{}".format(periodo)
        if not self.G.has_node(nid_per):
            return None

        golpes  = []
        fisico  = []

        for vecino in self.G.successors(nid_per):
            attrs = self.G.nodes[vecino]
            t     = attrs.get("tipo", "")
            if t == "golpe":
                golpes.append((
                    attrs["nombre"],
                    attrs.get("total", 0),
                    attrs.get("prom",  0),
                    attrs.get("dias",  0),
                ))
            elif t == "fisico":
                fisico.append((
                    attrs["nombre"],
                    attrs.get("prom",   0),
                    attrs.get("deficit",0),
                ))

        golpes.sort(key=lambda x: x[1], reverse=True)
        fisico.sort(key=lambda x: x[2], reverse=True)

        # Buscar partido del mismo periodo
        partido = None
        for p in self.jugador.partidos:
            if p.get("periodo") == periodo:
                partido = p
                break

        return {
            "periodo": periodo,
            "golpes":  golpes,
            "fisico":  fisico,
            "partido": partido,
        }

    # ── Comparacion pre-partido vs partido ────────────────────

    def comparar_partido(self, partido):
        """
        Compara estadisticas de entrenamiento previo
        contra errores cometidos en el partido.

        Retorna dict con:
            previo          : prom errores por golpe antes del partido
            en_partido      : errores por golpe en el partido
            mejoras         : golpes donde el partido fue mejor
            peores          : golpes donde el partido fue peor
            recomendaciones : lista de strings accionables
        """
        previo      = partido.get("analisis_previo", {})
        prom_previo = previo.get("errores_por_golpe", {})
        en_partido  = partido.get("errores_golpe", {})

        mejoras = []
        peores  = []
        todos   = set(list(prom_previo.keys()) +
                      list(en_partido.keys()))

        for g in todos:
            prom = prom_previo.get(g, None)
            part = en_partido.get(g, 0)
            if prom is None:
                continue
            diff = part - prom
            if diff < -0.5:
                mejoras.append((g, prom, part, round(abs(diff), 1)))
            elif diff > 0.5:
                peores.append((g, prom, part, round(diff, 1)))

        mejoras.sort(key=lambda x: x[3], reverse=True)
        peores.sort(key=lambda x: x[3], reverse=True)

        recomendaciones = []
        for g, prom, part, diff in peores[:3]:
            recomendaciones.append(
                "Reforzar '{}': entreno prom {:.1f} → "
                "partido {:.1f} (+{:.1f} errores).".format(
                    g, prom, part, diff))
        for g, prom, part, diff in mejoras[:2]:
            recomendaciones.append(
                "Buen resultado en '{}': "
                "bajaste de {:.1f} a {:.1f} errores en partido.".format(
                    g, prom, part))

        return {
            "previo":          prom_previo,
            "en_partido":      en_partido,
            "mejoras":         mejoras,
            "peores":          peores,
            "recomendaciones": recomendaciones,
        }

    # ── Tendencia de un golpe ─────────────────────────────────

    def tendencia_golpe(self, nombre_golpe):
        """
        Compara el prom de errores del golpe en los ultimos 2
        periodos vs los anteriores.

        Retorna: 'arriba' | 'abajo' | 'igual' | '->'
        """
        periodos = self.jugador.periodos_disponibles()
        if len(periodos) < 3:
            return "->"

        def prom_en_periodo(per):
            res = self.analisis_periodo(per)
            if not res:
                return None
            for g, total, prom, dias in res["golpes"]:
                if g == nombre_golpe:
                    return prom
            return None

        recientes  = [prom_en_periodo(p) for p in periodos[-2:]]
        anteriores = [prom_en_periodo(p) for p in periodos[:-2]]
        recientes  = [v for v in recientes  if v is not None]
        anteriores = [v for v in anteriores if v is not None]

        if not recientes or not anteriores:
            return "->"

        prom_rec = sum(recientes)  / len(recientes)
        prom_ant = sum(anteriores) / len(anteriores)
        diff     = prom_rec - prom_ant

        if diff > 1:  return "arriba"
        if diff < -1: return "abajo"
        return "igual"

    # ── Helpers estaticos ─────────────────────────────────────

    @staticmethod
    def nivel_error(tasa):
        for (lo, hi), (etq, color) in NIVEL_ERROR.items():
            if lo <= tasa < hi:
                return etq, color
        return "CRITICO", "#B71C1C"

    @staticmethod
    def color_nodo_grafo(G, nodo):
        a = G.nodes[nodo]
        t = a.get("tipo", "")
        if t == "jugador":  return COLOR_NODO["jugador"]
        if t == "periodo":  return "#2E75B6"
        if t == "partido":  return COLOR_NODO["partido"]
        if t == "golpe":
            p = a.get("prom", 0)
            if p >= 10: return COLOR_NODO["golpe_critico"]
            if p >= 6:  return COLOR_NODO["golpe_alto"]
            if p >= 3:  return COLOR_NODO["golpe_medio"]
            return COLOR_NODO["golpe_bajo"]
        if t == "fisico":
            d = a.get("deficit", 0)
            if d >= 40: return COLOR_NODO["fisico_critico"]
            if d >= 20: return COLOR_NODO["fisico_alto"]
            return COLOR_NODO["fisico_bajo"]
        return "#AAAAAA"