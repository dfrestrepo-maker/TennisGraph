# ══════════════════════════════════════════════════════════════
#  grafos/grafo_rendimiento.py
#  Clase GrafoRendimiento — DiGraph con nodos de semana.
#
#  Estructura del grafo:
#
#  [JUGADOR]
#      └──► [SEMANA]           peso = errores totales de la semana
#               └──► [GOLPE]   peso = errores del golpe esa semana
#               └──► [PARTIDO] peso = errores totales en el partido
# ══════════════════════════════════════════════════════════════

import networkx as nx
from constantes import GOLPES, FISICO, PERIODO_ANALISIS


class GrafoRendimiento:
    """
    Construye el DiGraph del jugador con estructura semanal.

    Nodos:
        tipo='jugador'  nodo raiz
        tipo='semana'   nodo por semana ISO (ej. '2025-W18')
        tipo='golpe'    nodo de golpe dentro de una semana
        tipo='fisico'   nodo de aspecto fisico dentro de una semana
        tipo='partido'  nodo hoja de partido

    Aristas:
        jugador -> semana   weight = total errores de la semana
        semana  -> golpe    weight = errores del golpe esa semana
        semana  -> fisico   weight = deficit fisico esa semana
        semana  -> partido  weight = errores totales del partido
    """

    def __init__(self, jugador):
        self.jugador = jugador
        self.G       = nx.DiGraph()

    def construir(self):
        nombre = self.jugador.nombre
        self.G.add_node(nombre, tipo="jugador", nivel=self.jugador.nivel)

        # Agrupar sesiones por periodo (semana o mes segun configuracion)
        periodos = {}
        for s in self.jugador.sesiones:
            per = s.get("periodo", s.get("semana", "sin-periodo"))
            if per not in periodos:
                periodos[per] = []
            periodos[per].append(s)

        for per, sesiones in sorted(periodos.items()):
            self._agregar_periodo(nombre, per, sesiones)

        # Agregar partidos conectados a su periodo
        for p in self.jugador.partidos:
            per = p.get("periodo", p.get("semana", "sin-periodo"))
            nid_partido = "P-{}-{}".format(p["fecha"], p.get("id", 0))
            errs_partido = sum(p.get("errores_golpe", {}).values())

            self.G.add_node(nid_partido, tipo="partido",
                            fecha=p["fecha"],
                            oponente=p.get("oponente", "?"),
                            resultado=p.get("resultado", "?"),
                            errores=errs_partido)

            nid_per = "PER-{}".format(per)
            if self.G.has_node(nid_per):
                self.G.add_edge(nid_per, nid_partido, weight=errs_partido)
            else:
                self.G.add_edge(nombre, nid_partido, weight=errs_partido)

        return self.G

    def _agregar_periodo(self, nombre, per, sesiones):
        """Crea el nodo periodo y sus nodos de golpe y fisico."""
        nid_per = "PER-{}".format(per)

        golpe_err  = {}
        golpe_dias = {}
        fis_vals   = {}
        fis_count  = {}

        for s in sesiones:
            for g, e in s.get("golpes_practicados", {}).items():
                golpe_err[g]  = golpe_err.get(g, 0) + e
                golpe_dias[g] = golpe_dias.get(g, 0) + 1
            if s.get("hizo_fisico"):
                for asp, val in s.get("fisico", {}).items():
                    fis_vals[asp]  = fis_vals.get(asp, 0) + val
                    fis_count[asp] = fis_count.get(asp, 0) + 1

        total_err = sum(golpe_err.values())
        etiqueta  = "Semana" if PERIODO_ANALISIS == "semanal" else "Mes"

        self.G.add_node(nid_per, tipo="periodo",
                        periodo=per, etiqueta=etiqueta,
                        total_sesiones=len(sesiones),
                        total_errores=total_err,
                        golpe_err=golpe_err,
                        golpe_dias=golpe_dias)

        self.G.add_edge(nombre, nid_per, weight=max(total_err, 1))

        for g, e in golpe_err.items():
            nid_g = "{}-{}".format(per, g)
            prom  = round(e / (golpe_dias[g] or 1), 1)
            self.G.add_node(nid_g, tipo="golpe",
                            nombre=g, periodo=per,
                            total=e, dias=golpe_dias[g], prom=prom)
            self.G.add_edge(nid_per, nid_g, weight=e)

        for asp, total_val in fis_vals.items():
            prom_val = round(total_val / (fis_count[asp] or 1), 1)
            deficit  = round(max(0, 100 - prom_val), 1)
            if deficit > 0:
                nid_f = "{}-FIS-{}".format(per, asp)
                self.G.add_node(nid_f, tipo="fisico",
                                nombre=asp, periodo=per,
                                prom=prom_val, deficit=deficit)
                self.G.add_edge(nid_per, nid_f, weight=deficit)