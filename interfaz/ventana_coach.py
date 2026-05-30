# ══════════════════════════════════════════════════════════════
#  interfaz/ventana_coach.py
#  Clase VentanaCoach — formulario para el comentario del entrenador.
#
#  Importa de:
#    constantes.py → PALETA
# ══════════════════════════════════════════════════════════════

import tkinter as tk
from tkinter import messagebox, scrolledtext
from constantes import PALETA


class VentanaCoach(tk.Toplevel):
    """
    Ventana emergente para que el entrenador registre
    un comentario u observacion sobre el jugador.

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

        self.title("Comentario del Entrenador")
        self.configure(bg=PALETA["fondo"])
        self.resizable(False, False)
        self.grab_set()
        self._construir()
        self._centrar()

    def _construir(self):
        P = PALETA

        tk.Label(
            self, text="Entrenador — " + self.jugador.nombre,
            font=("Segoe UI", 12, "bold"),
            bg=P["nav"], fg=P["nav_texto"],
            padx=16, pady=8
        ).pack(fill="x")

        f = tk.Frame(self, bg=P["fondo"], padx=20, pady=16)
        f.pack(fill="both", expand=True)

        # Nombre del entrenador
        row = tk.Frame(f, bg=P["fondo"])
        row.pack(fill="x", pady=(0, 10))
        tk.Label(
            row, text="Nombre del entrenador:",
            font=("Segoe UI", 10),
            bg=P["fondo"], fg=P["texto"],
            width=22, anchor="w"
        ).pack(side="left")
        self._var_coach = tk.StringVar()
        tk.Entry(
            row, textvariable=self._var_coach,
            font=("Segoe UI", 10), width=26
        ).pack(side="left")

        # Texto del comentario
        tk.Label(
            f, text="Comentario / observacion:",
            font=("Segoe UI", 10),
            bg=P["fondo"], fg=P["texto"]
        ).pack(anchor="w")
        self._txt = scrolledtext.ScrolledText(
            f, font=("Segoe UI", 10),
            height=5, width=50, wrap="word"
        )
        self._txt.pack(fill="both", expand=True, pady=6)

        btns = tk.Frame(f, bg=P["fondo"])
        btns.pack(fill="x", pady=(8, 0))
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
        coach = self._var_coach.get().strip() or "Entrenador"
        texto = self._txt.get("1.0", "end").strip()
        if not texto:
            messagebox.showwarning("Aviso", "Escribe un comentario.",
                                   parent=self)
            return
        self.jugador.agregar_comentario_coach(coach, texto)
        self.repo.guardar(self.jugador)
        messagebox.showinfo("Guardado", "Comentario registrado.", parent=self)
        self.destroy()
        self.callback()

    def _centrar(self):
        self.update_idletasks()
        x = (self.winfo_screenwidth()  - self.winfo_width())  // 2
        y = (self.winfo_screenheight() - self.winfo_height()) // 2
        self.geometry("+{}+{}".format(x, y))
