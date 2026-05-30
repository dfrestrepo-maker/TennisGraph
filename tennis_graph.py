# ══════════════════════════════════════════════════════════════
#  tennis_graph.py  ← PUNTO DE ENTRADA
#
#  Ejecutar con:
#      python tennis_graph.py
#
#  Instalar dependencias:
#      pip install networkx matplotlib ollama
#
#  Este archivo solo importa InterfazGrafica y lanza la app.
#  Toda la logica esta distribuida en los modulos del proyecto.
# ══════════════════════════════════════════════════════════════

import tkinter as tk
from interfaz.interfaz_grafica import InterfazGrafica


def main():
    root = tk.Tk()
    InterfazGrafica(root)
    root.mainloop()


if __name__ == "__main__":
    main()
