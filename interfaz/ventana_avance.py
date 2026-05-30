# ══════════════════════════════════════════════════════════════
#  interfaz/ventana_avance.py
#  Clase VentanaAvance — formulario para registrar un avance manual.
#
#  Importa de:
#    constantes.py → PALETA
# ══════════════════════════════════════════════════════════════

import tkinter as tk
from tkinter import messagebox, scrolledtext
from constantes import PALETA


class VentanaAvance(tk.Toplevel):
    """
    Ventana emergente para que el jugador registre
    un avance manual despues de una sesion o partido.

    Parametros:
        parent   : ventana padre
        jugador  : instancia de Jugador
        repo     : instancia de Repositorio
        callback : funcion a llamar al guardar
    """

    def __init__(self, parent, jugador, repo, callback):
        super().__init__(parent)
        self.jugador  = jugador
        self.repo     = repo
        self.callback = callback

        self.title("Registrar Avance")
        self.configure(bg=PALETA["fondo"])
        self.resizable(False, False)
        self.grab_set()
        self._construir()
        self._centrar()

    def _construir(self):
        P = PALETA

        tk.Label(
            self, text="Avance — " + self.jugador.nombre,
            font=("Segoe UI", 12, "bold"),
            bg=P["nav"], fg=P["nav_texto"],
            padx=16, pady=8
        ).pack(fill="x")

        f = tk.Frame(self, bg=P["fondo"], padx=20, pady=16)
        f.pack(fill="both", expand=True)

        tk.Label(
            f, text="Describe el avance logrado en esta sesion o partido:",
            font=("Segoe UI", 10),
            bg=P["fondo"], fg=P["texto"]
        ).pack(anchor="w")
        tk.Label(
            f, text="Ej: 'Reduje doble faltas de 8 a 3'  |  "
                    "'Complete 8 series de sprints'",
            font=("Segoe UI", 9, "italic"),
            bg=P["fondo"], fg=P["texto_suave"]
        ).pack(anchor="w", pady=(0, 8))

        self._txt = scrolledtext.ScrolledText(
            f, font=("Segoe UI", 10),
            height=5, width=50, wrap="word"
        )
        self._txt.pack(fill="both", expand=True)

        btns = tk.Frame(f, bg=P["fondo"])
        btns.pack(fill="x", pady=(12, 0))
        tk.Button(
            btns, text="  Guardar  ",
            font=("Segoe UI", 10, "bold"),
            bg=P["exito"], fg="white", relief="flat",
            cursor="hand2", command=self._guardar
        ).pack(side="right", padx=4)
        tk.Button(
            btns, text="  Cancelar  ",
            font=("Segoe UI", 10),
            bg=P["borde"], fg=P["texto"], relief="flat",
            cursor="hand2", command=self.destroy
        ).pack(side="right")

    def _guardar(self):
        texto = self._txt.get("1.0", "end").strip()
        if not texto:
            messagebox.showwarning("Aviso", "Escribe algo antes de guardar.",
                                   parent=self)
            return
        self.jugador.agregar_avance(texto, tipo="manual")
        self.repo.guardar(self.jugador)
        messagebox.showinfo("Guardado", "Avance registrado.", parent=self)
        self.destroy()
        self.callback()

    def _centrar(self):
        self.update_idletasks()
        x = (self.winfo_screenwidth()  - self.winfo_width())  // 2
        y = (self.winfo_screenheight() - self.winfo_height()) // 2
        self.geometry("+{}+{}".format(x, y))
