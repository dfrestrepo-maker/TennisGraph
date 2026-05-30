# ══════════════════════════════════════════════════════════════
#  interfaz/ventana_registro.py
#  Clase VentanaRegistro — formulario emergente para registrar
#  una sesion de entrenamiento o un partido.
#
#  Cambios:
#    - Selector de fecha (campo editable YYYY-MM-DD)
#    - Partido: requiere que exista al menos una sesion
#      registrada en la misma semana ISO
#    - Partido: checkbox "hizo fisico" igual que en sesion
#    - Sesion: checkbox "hizo fisico" (ya corregido antes)
# ══════════════════════════════════════════════════════════════

import tkinter as tk
from tkinter import messagebox
from datetime import date, datetime
from constantes import GOLPES, FISICO, PALETA, PERIODO_ANALISIS


def _periodo_de_fecha(fecha_str):
    """Devuelve el identificador de periodo para una fecha dada."""
    try:
        d = datetime.strptime(fecha_str, "%Y-%m-%d").date()
    except ValueError:
        return None
    if PERIODO_ANALISIS == "mensual":
        return "{}-{:02d}".format(d.year, d.month)
    iso = d.isocalendar()
    return "{}-W{:02d}".format(iso[0], iso[1])


class VentanaRegistro(tk.Toplevel):
    """
    Ventana emergente con formulario para registrar
    una sesion de entrenamiento o un partido.

    Parametros:
        parent   : ventana padre (root de tkinter)
        tipo     : 'sesion' o 'partido'
        jugador  : instancia de Jugador
        repo     : instancia de Repositorio
        callback : funcion a llamar al guardar (refresca la UI)
    """

    def __init__(self, parent, tipo, jugador, repo, callback):
        super().__init__(parent)
        self.tipo     = tipo
        self.jugador  = jugador
        self.repo     = repo
        self.callback = callback

        self.title("Registrar {}".format(
            "Sesion de Entrenamiento" if tipo == "sesion" else "Partido"
        ))
        self.configure(bg=PALETA["fondo"])
        self.resizable(False, False)
        self.grab_set()

        self._vars_golpe = {}
        self._vars_fis   = {}
        self._construir()
        self._centrar()

    # ── Construccion de la ventana ───────────────────────────

    def _construir(self):
        P = PALETA

        # Encabezado
        tk.Label(
            self, text=self.jugador.nombre,
            font=("Segoe UI", 13, "bold"),
            bg=P["nav"], fg=P["nav_texto"],
            padx=16, pady=8
        ).pack(fill="x")

        cont = tk.Frame(self, bg=P["fondo"], padx=20, pady=10)
        cont.pack(fill="both", expand=True)

        # ── Fecha ─────────────────────────────────────────────
        row_fecha = tk.Frame(cont, bg=P["fondo"])
        row_fecha.pack(fill="x", pady=(0, 6))
        tk.Label(row_fecha, text="Fecha (YYYY-MM-DD):",
                 font=("Segoe UI", 10), bg=P["fondo"],
                 width=22, anchor="w").pack(side="left")
        self._var_fecha = tk.StringVar(value=str(date.today()))
        entry_fecha = tk.Entry(row_fecha, textvariable=self._var_fecha,
                               font=("Segoe UI", 10), width=14)
        entry_fecha.pack(side="left")
        self._lbl_semana = tk.Label(
            row_fecha, text="", font=("Segoe UI", 9, "italic"),
            bg=P["fondo"], fg=P["texto_suave"])
        self._lbl_semana.pack(side="left", padx=(10, 0))
        self._var_fecha.trace_add("write", self._on_fecha_change)
        self._on_fecha_change()  # inicializar etiqueta semana

        # ── Aviso de semana (solo para partido) ───────────────
        if self.tipo == "partido":
            self._lbl_aviso_semana = tk.Label(
                cont, text="",
                font=("Segoe UI", 9, "bold"),
                bg=P["fondo"], fg=P["error"],
                anchor="w", wraplength=460, justify="left")
            self._lbl_aviso_semana.pack(fill="x", pady=(0, 4))
            self._var_fecha.trace_add("write",
                                      lambda *_: self._verificar_semana())
            self._verificar_semana()

        # ── Campos extra para partido ─────────────────────────
        if self.tipo == "partido":
            self._var_oponente  = tk.StringVar()
            self._var_resultado = tk.StringVar()
            for etiq, var in [("Oponente:",  self._var_oponente),
                               ("Resultado:", self._var_resultado)]:
                row = tk.Frame(cont, bg=P["fondo"])
                row.pack(fill="x", pady=3)
                tk.Label(row, text=etiq, font=("Segoe UI", 10),
                         bg=P["fondo"], width=22,
                         anchor="w").pack(side="left")
                tk.Entry(row, textvariable=var,
                         font=("Segoe UI", 10),
                         width=22).pack(side="left")

        # ── Checkbox fisico ───────────────────────────────────
        lbl_fis = ("¿Realizó entrenamiento físico esta sesión?"
                   if self.tipo == "sesion"
                   else "¿Registrar estado físico del partido?")
        self._var_hizo_fisico = tk.BooleanVar(value=False)
        row_fis = tk.Frame(cont, bg=P["fondo"])
        row_fis.pack(fill="x", pady=(6, 0))
        tk.Checkbutton(
            row_fis, text=lbl_fis,
            variable=self._var_hizo_fisico,
            font=("Segoe UI", 10),
            bg=P["fondo"], fg=P["texto"],
            activebackground=P["fondo"],
            command=self._toggle_fisico
        ).pack(anchor="w")

        # ── Dos columnas: golpes | fisico ─────────────────────
        cols = tk.Frame(cont, bg=P["fondo"])
        cols.pack(fill="both", expand=True, pady=8)
        self._col_golpes(cols, P)
        self._frame_fisico_col = self._col_fisico(cols, P)
        self._toggle_fisico()   # estado inicial deshabilitado

        # ── Nota ──────────────────────────────────────────────
        row_nota = tk.Frame(cont, bg=P["fondo"])
        row_nota.pack(fill="x", pady=4)
        tk.Label(row_nota, text="Nota (opcional):",
                 font=("Segoe UI", 10),
                 bg=P["fondo"]).pack(anchor="w")
        self._txt_nota = tk.Entry(row_nota,
                                  font=("Segoe UI", 10), width=55)
        self._txt_nota.pack(fill="x", pady=2)

        # ── Botones ───────────────────────────────────────────
        btns = tk.Frame(cont, bg=P["fondo"])
        btns.pack(fill="x", pady=10)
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

    # ── Callbacks fecha / semana ──────────────────────────────

    def _on_fecha_change(self, *_):
        """Actualiza la etiqueta que muestra la semana ISO."""
        per = _periodo_de_fecha(self._var_fecha.get().strip())
        if per:
            lbl = "Semana" if PERIODO_ANALISIS == "semanal" else "Mes"
            self._lbl_semana.config(text="→ {} {}".format(lbl, per))
        else:
            self._lbl_semana.config(text="→ fecha inválida")

    def _verificar_semana(self):
        """
        Solo para partido: comprueba que haya al menos una sesion
        en la misma semana que la fecha elegida.
        """
        fecha_str = self._var_fecha.get().strip()
        per = _periodo_de_fecha(fecha_str)
        if per is None:
            self._lbl_aviso_semana.config(
                text="⚠ Fecha inválida. Usa el formato YYYY-MM-DD.")
            return
        sesiones_en_semana = [
            s for s in self.jugador.sesiones
            if s.get("periodo") == per
        ]
        if sesiones_en_semana:
            self._lbl_aviso_semana.config(
                text="✔ {} sesion(es) registradas en {} — listo para guardar.".format(
                    len(sesiones_en_semana), per),
                fg=PALETA.get("exito", "#2E7D32"))
        else:
            self._lbl_aviso_semana.config(
                text="⚠ No hay sesiones en {}. Registra al menos una sesión de entrenamiento antes de guardar este partido.".format(per),
                fg=PALETA.get("error", "#B71C1C"))

    # ── Columnas golpes / fisico ──────────────────────────────

    def _col_golpes(self, parent, P):
        """Columna izquierda: spinboxes para errores por golpe."""
        col = tk.LabelFrame(
            parent, text=" Errores por Golpe ",
            font=("Segoe UI", 10, "bold"),
            bg=P["fondo"], fg=P["acento"], padx=10, pady=6
        )
        col.pack(side="left", padx=(0, 10), fill="y")
        for g in GOLPES:
            row = tk.Frame(col, bg=P["fondo"])
            row.pack(fill="x", pady=2)
            tk.Label(row, text=g, font=("Segoe UI", 9),
                     bg=P["fondo"], width=16,
                     anchor="w").pack(side="left")
            var = tk.IntVar(value=0)
            self._vars_golpe[g] = var
            tk.Spinbox(row, from_=0, to=50, textvariable=var,
                       font=("Segoe UI", 9),
                       width=5).pack(side="left")

    def _col_fisico(self, parent, P):
        """Columna derecha: sliders 0-100 para estado fisico."""
        col = tk.LabelFrame(
            parent, text=" Estado Físico (0 = mínimo  |  100 = óptimo) ",
            font=("Segoe UI", 10, "bold"),
            bg=P["fondo"], fg=P["acento"], padx=10, pady=6
        )
        col.pack(side="left", fill="y")
        self._fis_widgets = []   # guardar refs para toggle
        for asp in FISICO:
            row = tk.Frame(col, bg=P["fondo"])
            row.pack(fill="x", pady=4)
            lbl = tk.Label(row, text=asp, font=("Segoe UI", 9),
                           bg=P["fondo"], width=14, anchor="w")
            lbl.pack(side="left")
            var = tk.IntVar(value=70)
            self._vars_fis[asp] = var
            scale = tk.Scale(
                row, from_=0, to=100, orient="horizontal",
                variable=var, length=150,
                bg=P["fondo"], fg=P["texto"],
                troughcolor=P["borde"],
                highlightthickness=0,
                font=("Segoe UI", 8)
            )
            scale.pack(side="left")
            self._fis_widgets.append((lbl, scale))
        return col

    def _toggle_fisico(self):
        """Habilita o deshabilita los sliders de fisico."""
        activo = self._var_hizo_fisico.get()
        state  = "normal" if activo else "disabled"
        fg     = PALETA["texto"] if activo else PALETA["texto_suave"]
        for lbl, scale in self._fis_widgets:
            lbl.config(fg=fg)
            scale.config(state=state)

    # ── Guardar ───────────────────────────────────────────────

    def _guardar(self):
        fecha = self._var_fecha.get().strip()

        # Validar formato de fecha
        try:
            datetime.strptime(fecha, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror(
                "Fecha inválida",
                "Usa el formato YYYY-MM-DD (ej. 2025-05-20).",
                parent=self)
            return

        errores     = {g: v.get() for g, v in self._vars_golpe.items()
                       if v.get() > 0}
        hizo_fisico = self._var_hizo_fisico.get()
        fisico      = ({f: v.get() for f, v in self._vars_fis.items()}
                       if hizo_fisico else {})
        nota        = self._txt_nota.get().strip()

        if self.tipo == "sesion":
            self.jugador.agregar_sesion(errores, hizo_fisico,
                                        fisico, nota, fecha=fecha)
        else:
            # Verificar semana con sesiones
            per = _periodo_de_fecha(fecha)
            sesiones_en_semana = [
                s for s in self.jugador.sesiones
                if s.get("periodo") == per
            ]
            if not sesiones_en_semana:
                messagebox.showerror(
                    "Sin sesiones en esta semana",
                    "No hay sesiones de entrenamiento en {}.\n"
                    "Registra al menos una sesión antes de "
                    "guardar un partido.".format(per),
                    parent=self)
                return

            op = getattr(self, "_var_oponente",
                         tk.StringVar()).get().strip() or "Desconocido"
            rs = getattr(self, "_var_resultado",
                         tk.StringVar()).get().strip() or "?"
            self.jugador.agregar_partido(op, rs, errores,
                                         fisico, fecha=fecha)

        self.repo.guardar(self.jugador)
        messagebox.showinfo(
            "Guardado",
            "{} registrada correctamente.".format(
                "Sesión" if self.tipo == "sesion" else "Partido"
            ),
            parent=self
        )
        self.destroy()
        self.callback()

    # ── Centrar ventana ───────────────────────────────────────

    def _centrar(self):
        self.update_idletasks()
        x = (self.winfo_screenwidth()  - self.winfo_width())  // 2
        y = (self.winfo_screenheight() - self.winfo_height()) // 2
        self.geometry("+{}+{}".format(x, y))
