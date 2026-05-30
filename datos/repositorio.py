# ══════════════════════════════════════════════════════════════
#  datos/repositorio.py
#  Clase Repositorio — persistencia en JSON.
#
#  Importa de:
#    modelos/jugador.py → Jugador
#
#  Es importado por:
#    interfaz/interfaz_grafica.py
#    interfaz/ventana_registro.py
#    interfaz/ventana_avance.py
#    interfaz/ventana_coach.py
# ══════════════════════════════════════════════════════════════

import json
import os
from modelos.jugador import Jugador


class Repositorio:
    """
    Gestiona la lectura y escritura de datos en tennis_datos.json.
    El jugador nunca toca este archivo directamente.

    Uso:
        repo    = Repositorio()
        jugador = repo.obtener("Carlos")
        repo.guardar(jugador)
    """

    ARCHIVO = "tennis_datos.json"

    def __init__(self):
        self._datos = self._cargar()

    # ── Lectura / escritura ───────────────────────────────────

    def _cargar(self):
        """Lee el JSON. Si no existe retorna estructura vacia."""
        if os.path.exists(self.ARCHIVO):
            with open(self.ARCHIVO, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"jugadores": {}}

    def _guardar(self):
        """Escribe los datos en el JSON."""
        with open(self.ARCHIVO, "w", encoding="utf-8") as f:
            json.dump(self._datos, f, indent=2, ensure_ascii=False)

    def recargar(self):
        """Recarga desde disco (util tras cambios externos)."""
        self._datos = self._cargar()

    # ── API publica ───────────────────────────────────────────

    def nombres(self):
        """Retorna la lista de nombres de jugadores registrados."""
        return list(self._datos["jugadores"].keys())

    def existe(self, nombre):
        """Verifica si un jugador esta registrado."""
        return nombre in self._datos["jugadores"]

    def obtener(self, nombre):
        """
        Carga un jugador desde el JSON.

        Retorna:
            Jugador | None
        """
        if not self.existe(nombre):
            return None
        return Jugador.desde_dict(self._datos["jugadores"][nombre])

    def guardar(self, jugador):
        """
        Guarda o actualiza los datos de un Jugador.

        Parametros:
            jugador (Jugador): instancia a guardar
        """
        self._datos["jugadores"][jugador.nombre] = jugador.a_dict()
        self._guardar()
