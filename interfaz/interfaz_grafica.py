# ══════════════════════════════════════════════════════════════
#  interfaz/interfaz_grafica.py
#  Clase InterfazGrafica — ventana principal rediseñada.
#
#  Pestañas:
#    1. Resumen          → tarjetas + debilidades globales
#    2. Analisis por Periodo → selector de semana + detalle
#    3. Analisis Partido → comparativa pre vs durante partido
#    4. Plan de Mejora   → Ollama IA con contexto semanal
#    5. Historial        → trazabilidad completa
# ══════════════════════════════════════════════════════════════

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading

from constantes                    import PALETA
from modelos.jugador               import Jugador
from grafos.grafo_rendimiento      import GrafoRendimiento
from grafos.analizador_debilidades import AnalizadorDebilidades
from ia.plan_mejora                import PlanMejora
from datos.repositorio             import Repositorio
from interfaz.ventana_registro     import VentanaRegistro
from interfaz.ventana_avance       import VentanaAvance
from interfaz.ventana_coach        import VentanaCoach


class InterfazGrafica:

    def __init__(self, root):
        self.root            = root
        self.repo            = Repositorio()
        self._jugador_actual = None
        self._plan_texto     = ""

        self._configurar_ventana()
        self._construir_header()
        self._construir_layout()
        self._construir_nav()
        self._construir_pestanas()
        self._actualizar_selector()

    # ── Ventana ───────────────────────────────────────────────

    def _configurar_ventana(self):
        self.root.title("TennisGraph — Mejora de Rendimiento")
        self.root.configure(bg=PALETA["fondo"])
        self.root.geometry("1260x780")
        self.root.minsize(1050, 660)

    # ── Header ────────────────────────────────────────────────

    def _construir_header(self):
        P = PALETA
        h = tk.Frame(self.root, bg=P["nav"], pady=10)
        h.pack(fill="x")
        tk.Label(h, text="🎾  TennisGraph",
                 font=("Segoe UI", 18, "bold"),
                 bg=P["nav"], fg=P["nav_texto"]).pack(side="left", padx=20)
        tk.Label(h, text="Sistema de Mejora de Rendimiento",
                 font=("Segoe UI", 10),
                 bg=P["nav"], fg="#A8C8E8").pack(side="left")

        sel = tk.Frame(h, bg=P["nav"])
        sel.pack(side="right", padx=20)
        tk.Label(sel, text="Jugador:", font=("Segoe UI", 10, "bold"),
                 bg=P["nav"], fg=P["nav_texto"]).pack(side="left", padx=(0, 6))
        self._var_jugador = tk.StringVar()
        self._combo = ttk.Combobox(sel, textvariable=self._var_jugador,
                                   state="readonly", width=22,
                                   font=("Segoe UI", 10))
        self._combo.pack(side="left")
        self._combo.bind("<<ComboboxSelected>>",
                         lambda e: self._cargar_jugador())
        tk.Button(sel, text="+ Nuevo",
                  font=("Segoe UI", 9, "bold"),
                  bg=P["acento2"], fg="white", relief="flat",
                  cursor="hand2", padx=8,
                  command=self._nuevo_jugador).pack(side="left", padx=(8, 0))

    # ── Layout ────────────────────────────────────────────────

    def _construir_layout(self):
        self._frame_main = tk.Frame(self.root, bg=PALETA["fondo"])
        self._frame_main.pack(fill="both", expand=True)
        self._frame_nav = tk.Frame(self._frame_main,
                                   bg=PALETA["nav"], width=195)
        self._frame_nav.pack(side="left", fill="y")
        self._frame_nav.pack_propagate(False)
        self._frame_cont = tk.Frame(self._frame_main, bg=PALETA["fondo"])
        self._frame_cont.pack(side="left", fill="both", expand=True)

    # ── Nav ───────────────────────────────────────────────────

    def _construir_nav(self):
        P = PALETA

        def lbl(txt):
            tk.Label(self._frame_nav, text=txt,
                     font=("Segoe UI", 8, "bold"),
                     bg=P["nav"], fg="#80AACC",
                     padx=16, pady=10).pack(fill="x")

        def btn(txt, cmd):
            tk.Button(self._frame_nav, text=txt,
                      font=("Segoe UI", 10),
                      bg=P["nav"], fg=P["nav_texto"],
                      relief="flat", anchor="w",
                      padx=16, pady=10, cursor="hand2",
                      activebackground=P["acento"],
                      activeforeground="white",
                      command=cmd).pack(fill="x", pady=1)

        lbl("ANALISIS")
        btn("📋  Resumen",            self._mostrar_resumen)
        btn("📅  Analisis por Periodo",   self._mostrar_periodo)
        btn("🎾  Analisis Partido",   self._mostrar_partido)
        btn("🤖  Plan de Mejora IA",  self._mostrar_plan)
        btn("📖  Historial",          self._mostrar_historial)

        tk.Frame(self._frame_nav, bg="#2E5A7E",
                 height=1).pack(fill="x", pady=6)
        lbl("REGISTRAR")
        btn("💪  Sesion Entrenamiento",
            lambda: self._abrir_registro("sesion"))
        btn("🎾  Partido",
            lambda: self._abrir_registro("partido"))
        btn("✅  Avance",             self._abrir_avance)
        btn("🏫  Comentario Coach",   self._abrir_coach)

    # ── Pestanas ──────────────────────────────────────────────

    def _construir_pestanas(self):
        P  = PALETA
        nb = ttk.Notebook(self._frame_cont)
        nb.pack(fill="both", expand=True, padx=8, pady=8)
        self._nb = nb

        # 1. Resumen
        self._tab_res = tk.Frame(nb, bg=P["fondo"])
        nb.add(self._tab_res, text="  Resumen  ")
        self._frame_resumen = self._scrollable(self._tab_res)

        # 2. Analisis por Periodo
        self._tab_per = tk.Frame(nb, bg=P["fondo"])
        nb.add(self._tab_per, text="  Periodo  ")
        self._construir_tab_periodo()

        # 3. Analisis Partido
        self._tab_par = tk.Frame(nb, bg=P["fondo"])
        nb.add(self._tab_par, text="  Partido  ")
        self._construir_tab_partido()

        # 4. Plan IA
        self._tab_plan = tk.Frame(nb, bg=P["fondo"])
        nb.add(self._tab_plan, text="  Plan IA  ")
        self._construir_tab_plan()

        # 5. Historial
        self._tab_hist = tk.Frame(nb, bg=P["fondo"])
        nb.add(self._tab_hist, text="  Historial  ")
        self._construir_tab_hist()

    def _scrollable(self, parent):
        """Crea un frame con scroll vertical y retorna el frame interior."""
        P      = PALETA
        canvas = tk.Canvas(parent, bg=P["fondo"], highlightthickness=0)
        scroll = ttk.Scrollbar(parent, orient="vertical",
                               command=canvas.yview)
        frame  = tk.Frame(canvas, bg=P["fondo"])
        frame.bind("<Configure>",
                   lambda e: canvas.configure(
                       scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=frame, anchor="nw")
        canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        return frame

    # ── Tab Semanal ───────────────────────────────────────────

    def _construir_tab_periodo(self):
        P = PALETA
        f = tk.Frame(self._tab_per, bg=P["fondo"], padx=14, pady=10)
        f.pack(fill="both", expand=True)

        enc = tk.Frame(f, bg=P["fondo"])
        enc.pack(fill="x", pady=(0, 8))
        from constantes import PERIODO_ANALISIS
        lbl_periodo = "Analisis por Semana" if PERIODO_ANALISIS == "semanal" \
                      else "Analisis por Mes"
        tk.Label(enc, text=lbl_periodo,
                 font=("Segoe UI", 12, "bold"),
                 bg=P["fondo"], fg=P["acento"]).pack(side="left")

        sel = tk.Frame(f, bg=P["fondo"])
        sel.pack(fill="x", pady=(0, 10))
        from constantes import PERIODO_ANALISIS
        lbl_sel = "Semana:" if PERIODO_ANALISIS == "semanal" else "Mes:"
        tk.Label(sel, text=lbl_sel,
                 font=("Segoe UI", 10), bg=P["fondo"]).pack(side="left")
        self._var_periodo = tk.StringVar()
        self._combo_periodo_analisis = ttk.Combobox(
            sel, textvariable=self._var_periodo,
            state="readonly", width=18, font=("Segoe UI", 10))
        self._combo_periodo_analisis.pack(side="left", padx=8)
        tk.Button(sel, text="Ver periodo",
                  font=("Segoe UI", 10, "bold"),
                  bg=P["acento"], fg="white", relief="flat",
                  cursor="hand2",
                  command=self._ver_periodo).pack(side="left")

        self._frame_per_detalle = self._scrollable(f)

    def _construir_tab_partido(self):
        P = PALETA
        f = tk.Frame(self._tab_par, bg=P["fondo"], padx=14, pady=10)
        f.pack(fill="both", expand=True)

        enc = tk.Frame(f, bg=P["fondo"])
        enc.pack(fill="x", pady=(0, 8))
        tk.Label(enc, text="Analisis Pre-Partido vs Durante el Partido",
                 font=("Segoe UI", 12, "bold"),
                 bg=P["fondo"], fg=P["acento"]).pack(side="left")

        sel = tk.Frame(f, bg=P["fondo"])
        sel.pack(fill="x", pady=(0, 10))
        tk.Label(sel, text="Partido:",
                 font=("Segoe UI", 10), bg=P["fondo"]).pack(side="left")
        self._var_partido_sel = tk.StringVar()
        self._combo_partido = ttk.Combobox(
            sel, textvariable=self._var_partido_sel,
            state="readonly", width=28, font=("Segoe UI", 10))
        self._combo_partido.pack(side="left", padx=8)
        tk.Button(sel, text="Ver analisis",
                  font=("Segoe UI", 10, "bold"),
                  bg=P["acento"], fg="white", relief="flat",
                  cursor="hand2",
                  command=self._ver_partido).pack(side="left")

        self._frame_par_detalle = self._scrollable(f)

    def _construir_tab_plan(self):
        P = PALETA
        f = tk.Frame(self._tab_plan, bg=P["fondo"], padx=14, pady=10)
        f.pack(fill="both", expand=True)

        enc = tk.Frame(f, bg=P["fondo"])
        enc.pack(fill="x")
        tk.Label(enc, text="Plan de Mejora con Ollama IA",
                 font=("Segoe UI", 12, "bold"),
                 bg=P["fondo"], fg=P["acento"]).pack(side="left")
        self._lbl_fuente = tk.Label(enc, text="",
                                    font=("Segoe UI", 9, "italic"),
                                    bg=P["fondo"], fg=P["texto_suave"])
        self._lbl_fuente.pack(side="right")

        # Opcion de incluir partido en el analisis
        opt = tk.Frame(f, bg=P["fondo"])
        opt.pack(fill="x", pady=8)
        tk.Label(opt, text="Incluir partido en el analisis:",
                 font=("Segoe UI", 10), bg=P["fondo"]).pack(side="left")
        self._var_partido_plan = tk.StringVar(value="Ninguno")
        self._combo_partido_plan = ttk.Combobox(
            opt, textvariable=self._var_partido_plan,
            state="readonly", width=26, font=("Segoe UI", 10))
        self._combo_partido_plan.pack(side="left", padx=8)

        self._btn_generar = tk.Button(
            f, text="  Generar Plan con IA  ",
            font=("Segoe UI", 11, "bold"),
            bg=P["acento"], fg="white", relief="flat",
            cursor="hand2", pady=6,
            command=self._generar_plan)
        self._btn_generar.pack(pady=6)

        self._lbl_estado = tk.Label(f, text="",
                                    font=("Segoe UI", 9),
                                    bg=P["fondo"], fg=P["advertencia"])
        self._lbl_estado.pack()

        self._txt_plan = scrolledtext.ScrolledText(
            f, font=("Segoe UI", 10), wrap="word",
            state="disabled", height=16,
            bg=P["panel"], relief="flat", borderwidth=1)
        self._txt_plan.pack(fill="both", expand=True, pady=6)

        self._btn_guardar_plan = tk.Button(
            f, text="  Guardar como Avance  ",
            font=("Segoe UI", 10),
            bg=P["exito"], fg="white", relief="flat",
            cursor="hand2", state="disabled",
            command=self._guardar_plan)
        self._btn_guardar_plan.pack(pady=(4, 0))

    def _construir_tab_hist(self):
        P = PALETA
        f = tk.Frame(self._tab_hist, bg=P["fondo"], padx=14, pady=10)
        f.pack(fill="both", expand=True)
        tk.Label(f, text="Historial Completo",
                 font=("Segoe UI", 12, "bold"),
                 bg=P["fondo"], fg=P["acento"]).pack(anchor="w")
        self._txt_hist = scrolledtext.ScrolledText(
            f, font=("Courier New", 9), wrap="word",
            state="disabled", height=30,
            bg=P["panel"], relief="flat")
        self._txt_hist.pack(fill="both", expand=True, pady=8)

    # ── Navegacion ────────────────────────────────────────────

    def _mostrar_resumen(self):
        self._nb.select(self._tab_res)
        self._actualizar_resumen()

    def _mostrar_periodo(self):
        self._nb.select(self._tab_per)
        self._actualizar_combos_periodo()

    def _mostrar_partido(self):
        self._nb.select(self._tab_par)
        self._actualizar_combo_partidos()

    def _mostrar_plan(self):
        self._nb.select(self._tab_plan)
        self._actualizar_combo_partidos_plan()

    def _mostrar_historial(self):
        self._nb.select(self._tab_hist)
        self._actualizar_historial()

    # ── Selector de jugador ───────────────────────────────────

    def _actualizar_selector(self):
        nombres = self.repo.nombres()
        self._combo["values"] = nombres
        if nombres and not self._var_jugador.get():
            self._var_jugador.set(nombres[0])
            self._cargar_jugador()

    def _cargar_jugador(self):
        nombre = self._var_jugador.get()
        if nombre:
            self._jugador_actual = self.repo.obtener(nombre)
            self._actualizar_resumen()
            self._actualizar_historial()
            self._actualizar_combos_periodo()
            self._actualizar_combo_partidos()
            self._actualizar_combo_partidos_plan()

    def _actualizar_combos_periodo(self):
        if not self._jugador_actual:
            return
        sems = self._jugador_actual.periodos_disponibles()
        self._combo_periodo_analisis["values"] = sems
        if sems:
            self._combo_periodo_analisis.set(sems[-1])
            self._ver_periodo()

    def _actualizar_combo_partidos(self):
        if not self._jugador_actual:
            return
        opciones = [
            "#{} {} vs {}".format(
                p["id"], p["fecha"], p["oponente"])
            for p in self._jugador_actual.partidos
        ]
        self._combo_partido["values"] = opciones
        if opciones:
            self._combo_partido.set(opciones[-1])

    def _actualizar_combo_partidos_plan(self):
        if not self._jugador_actual:
            return
        opciones = ["Ninguno"] + [
            "#{} {} vs {}".format(
                p["id"], p["fecha"], p["oponente"])
            for p in self._jugador_actual.partidos
        ]
        self._combo_partido_plan["values"] = opciones
        self._combo_partido_plan.set("Ninguno")

    # ── Nuevo jugador ─────────────────────────────────────────

    def _nuevo_jugador(self):
        P   = PALETA
        ven = tk.Toplevel(self.root)
        ven.title("Nuevo Jugador")
        ven.configure(bg=P["fondo"])
        ven.resizable(False, False)
        ven.grab_set()

        f = tk.Frame(ven, bg=P["fondo"], padx=24, pady=20)
        f.pack()
        tk.Label(f, text="Nombre:", font=("Segoe UI", 10),
                 bg=P["fondo"]).grid(row=0, column=0, sticky="w")
        var_n = tk.StringVar()
        tk.Entry(f, textvariable=var_n,
                 font=("Segoe UI", 10),
                 width=24).grid(row=0, column=1, padx=8, pady=4)
        tk.Label(f, text="Nivel:", font=("Segoe UI", 10),
                 bg=P["fondo"]).grid(row=1, column=0, sticky="w")
        var_nv = tk.StringVar(value="Intermedio")
        ttk.Combobox(f, textvariable=var_nv,
                     values=["Principiante", "Intermedio", "Avanzado"],
                     state="readonly", width=22).grid(
            row=1, column=1, padx=8, pady=4)

        def guardar():
            nombre = var_n.get().strip()
            if not nombre:
                messagebox.showwarning("Aviso", "Escribe un nombre.",
                                       parent=ven); return
            if self.repo.existe(nombre):
                messagebox.showwarning("Aviso", "Ese jugador ya existe.",
                                       parent=ven); return
            self.repo.guardar(Jugador(nombre, var_nv.get()))
            ven.destroy()
            self._actualizar_selector()
            self._var_jugador.set(nombre)
            self._cargar_jugador()

        tk.Button(f, text="  Crear Jugador  ",
                  font=("Segoe UI", 10, "bold"),
                  bg=PALETA["exito"], fg="white", relief="flat",
                  cursor="hand2", command=guardar).grid(
            row=2, column=0, columnspan=2, pady=12)

        ven.update_idletasks()
        x = (ven.winfo_screenwidth()  - ven.winfo_width())  // 2
        y = (ven.winfo_screenheight() - ven.winfo_height()) // 2
        ven.geometry("+{}+{}".format(x, y))

    # ── Registro y callbacks ──────────────────────────────────

    def _check_jugador(self):
        if not self._jugador_actual:
            messagebox.showwarning("Sin jugador",
                                   "Selecciona o crea un jugador primero.")
            return False
        return True

    def _abrir_registro(self, tipo):
        if not self._check_jugador(): return
        VentanaRegistro(self.root, tipo, self._jugador_actual,
                        self.repo, callback=self._after_registro)

    def _abrir_avance(self):
        if not self._check_jugador(): return
        VentanaAvance(self.root, self._jugador_actual,
                      self.repo, callback=self._after_registro)

    def _abrir_coach(self):
        if not self._check_jugador(): return
        VentanaCoach(self.root, self._jugador_actual,
                     self.repo, callback=self._after_registro)

    def _after_registro(self):
        self.repo.recargar()
        self._jugador_actual = self.repo.obtener(
            self._jugador_actual.nombre)
        self._actualizar_resumen()
        self._actualizar_historial()
        self._actualizar_combos_periodo()
        self._actualizar_combo_partidos()
        self._actualizar_combo_partidos_plan()

    # ── Pestaña 1: Resumen ────────────────────────────────────

    def _actualizar_resumen(self):
        for w in self._frame_resumen.winfo_children():
            w.destroy()
        P = PALETA

        if not self._jugador_actual:
            tk.Label(self._frame_resumen,
                     text="Selecciona o crea un jugador.",
                     font=("Segoe UI", 11, "italic"),
                     bg=P["fondo"], fg=P["texto_suave"]).pack(pady=40)
            return

        j   = self._jugador_actual
        G   = GrafoRendimiento(j).construir()
        an  = AnalizadorDebilidades(j, G)

        # Fila 1: tarjetas de estadisticas
        f1 = tk.Frame(self._frame_resumen, bg=P["fondo"])
        f1.pack(fill="x", padx=14, pady=(14, 6))

        total_err = sum(
            sum(s.get("golpes_practicados", {}).values())
            for s in j.sesiones)
        dias_fis = sum(1 for s in j.sesiones if s.get("hizo_fisico"))

        self._tarjeta(f1, "Sesiones",     str(len(j.sesiones)),
                      "registradas",      P["acento"])
        self._tarjeta(f1, "Partidos",     str(len(j.partidos)),
                      "registrados",      P["nav"])
        self._tarjeta(f1, "Errores total",str(total_err),
                      "en entrenamientos",P["advertencia"])
        self._tarjeta(f1, "Dias con Fisico",str(dias_fis),
                      "de {} sesiones".format(len(j.sesiones)),
                      P["exito"])
        from constantes import PERIODO_ANALISIS
        lbl_per = "Semanas" if PERIODO_ANALISIS == "semanal" else "Meses"
        self._tarjeta(f1, lbl_per,
                      str(len(j.periodos_disponibles())),
                      "de entrenamiento", P["error"])

        if not j.sesiones and not j.partidos:
            tk.Label(self._frame_resumen,
                     text="Registra sesiones para ver el analisis.",
                     font=("Segoe UI", 10, "italic"),
                     bg=P["fondo"], fg=P["texto_suave"]).pack(pady=16)
            return

        # Debilidades tecnicas globales
        deb = an.debilidades_globales()
        sec_t = tk.LabelFrame(
            self._frame_resumen,
            text="  Debilidades Tecnicas  —  acumulado global  ",
            font=("Segoe UI", 10, "bold"),
            bg=P["fondo"], fg=P["acento"], padx=10, pady=8)
        sec_t.pack(fill="x", padx=14, pady=(8, 4))
        for i, (g, total, prom) in enumerate(deb):
            tend = an.tendencia_golpe(g)
            self._fila_deb(sec_t, i + 1, g, prom,
                           tend, "prom {:.1f} err/dia".format(prom))

        # Debilidades fisicas globales
        fis = an.debilidades_fisicas_globales()
        sec_f = tk.LabelFrame(
            self._frame_resumen,
            text="  Debilidades Fisicas  —  deficit promedio  ",
            font=("Segoe UI", 10, "bold"),
            bg=P["fondo"], fg=P["acento"], padx=10, pady=8)
        sec_f.pack(fill="x", padx=14, pady=(4, 14))
        if fis:
            for i, (asp, deficit) in enumerate(fis):
                self._fila_deb(sec_f, i + 1, asp, deficit,
                               "->", "deficit {:.1f}%".format(deficit))
        else:
            tk.Label(sec_f, text="Sin datos fisicos aun.",
                     font=("Segoe UI", 9, "italic"),
                     bg=P["fondo"],
                     fg=P["texto_suave"]).pack(anchor="w")

    # ── Pestaña 2: Semanal ────────────────────────────────────

    def _ver_periodo(self):
        for w in self._frame_per_detalle.winfo_children():
            w.destroy()
        P = PALETA

        if not self._jugador_actual: return
        periodo = self._var_periodo.get()
        if not periodo: return

        G  = GrafoRendimiento(self._jugador_actual).construir()
        an = AnalizadorDebilidades(self._jugador_actual, G)
        res = an.analisis_periodo(periodo)
        if not res:
            tk.Label(self._frame_per_detalle,
                     text="Sin datos para este periodo.",
                     font=("Segoe UI", 10, "italic"),
                     bg=P["fondo"], fg=P["texto_suave"]).pack(pady=20)
            return

        # Resumen del periodo
        from constantes import PERIODO_ANALISIS
        lbl_per = "Semana" if PERIODO_ANALISIS == "semanal" else "Mes"
        r = self._jugador_actual.resumen_periodo(periodo)
        f1 = tk.Frame(self._frame_per_detalle, bg=P["fondo"])
        f1.pack(fill="x", padx=14, pady=(10, 6))
        self._tarjeta(f1, lbl_per,          periodo,
                      "periodo ISO",         P["nav"])
        self._tarjeta(f1, "Sesiones",      str(r["total_sesiones"]),
                      "en este periodo",     P["acento"])
        self._tarjeta(f1, "Dias con Fisico",str(r["dias_fisico"]),
                      "sesiones fisicas",   P["exito"])
        total_sem = sum(r["golpes_err"].values())
        self._tarjeta(f1, "Errores Totales",str(total_sem),
                      "en el periodo",       P["advertencia"])

        # Golpes de la semana
        sec_g = tk.LabelFrame(
            self._frame_per_detalle,
            text="  Golpes practicados este periodo  ",
            font=("Segoe UI", 10, "bold"),
            bg=P["fondo"], fg=P["acento"], padx=10, pady=8)
        sec_g.pack(fill="x", padx=14, pady=(6, 4))

        if res["golpes"]:
            enc = tk.Frame(sec_g, bg=P["fondo"])
            enc.pack(fill="x")
            for h, w in [("#", 4), ("Golpe", 22), ("Errores total", 14),
                         ("Prom/sesion", 12), ("Dias", 6)]:
                tk.Label(enc, text=h, font=("Segoe UI", 9, "bold"),
                         bg=P["acento"], fg="white",
                         width=w, padx=4, pady=3).pack(side="left", padx=1)
            for i, (g, total, prom, dias) in enumerate(res["golpes"]):
                fila = tk.Frame(sec_g, bg=P["panel"] if i%2==0 else P["fondo"])
                fila.pack(fill="x")
                etq, color = an.nivel_error(prom * 5)
                for val, w in [(str(i+1), 4), (g, 22),
                               (str(total), 14),
                               ("{:.1f}".format(prom), 12),
                               (str(dias), 6)]:
                    tk.Label(fila, text=val,
                             font=("Segoe UI", 9),
                             bg=P["panel"] if i%2==0 else P["fondo"],
                             fg=P["texto"],
                             width=w, padx=4, pady=3).pack(side="left", padx=1)
        else:
            tk.Label(sec_g, text="Sin golpes practicados.",
                     font=("Segoe UI", 9, "italic"),
                     bg=P["fondo"],
                     fg=P["texto_suave"]).pack(anchor="w")

        # Partido de la semana si existe
        if res["partido"]:
            p = res["partido"]
            sec_p = tk.LabelFrame(
                self._frame_per_detalle,
                text="  Partido de este periodo  ",
                font=("Segoe UI", 10, "bold"),
                bg=P["fondo"], fg=P["nav"], padx=10, pady=8)
            sec_p.pack(fill="x", padx=14, pady=(4, 14))
            tk.Label(sec_p,
                     text="vs {}  |  {}  |  {}".format(
                         p["oponente"],
                         p.get("resultado", "?"),
                         p["fecha"]),
                     font=("Segoe UI", 11, "bold"),
                     bg=P["fondo"], fg=P["nav"]).pack(anchor="w")
            total_p = sum(p.get("errores_golpe", {}).values())
            tk.Label(sec_p,
                     text="Errores en partido: {}".format(total_p),
                     font=("Segoe UI", 10),
                     bg=P["fondo"], fg=P["texto"]).pack(anchor="w")
        else:
            tk.Label(self._frame_per_detalle,
                     text="No hubo partido este periodo.",
                     font=("Segoe UI", 9, "italic"),
                     bg=P["fondo"], fg=P["texto_suave"]).pack(
                anchor="w", padx=14, pady=(0, 14))

    # ── Pestaña 3: Partido ────────────────────────────────────

    def _ver_partido(self):
        for w in self._frame_par_detalle.winfo_children():
            w.destroy()
        P = PALETA

        if not self._jugador_actual: return
        sel = self._var_partido_sel.get()
        if not sel: return

        idx = int(sel.split("#")[1].split(" ")[0]) - 1
        if idx < 0 or idx >= len(self._jugador_actual.partidos): return
        partido = self._jugador_actual.partidos[idx]

        G  = GrafoRendimiento(self._jugador_actual).construir()
        an = AnalizadorDebilidades(self._jugador_actual, G)
        comp = an.comparar_partido(partido)

        previo = comp["previo"]
        prev = partido.get("analisis_previo", {})

        # Encabezado del partido
        enc = tk.Frame(self._frame_par_detalle, bg=P["nav"],
                       padx=14, pady=8)
        enc.pack(fill="x", padx=14, pady=(10, 6))
        tk.Label(enc,
                 text="vs {}   {}   {}".format(
                     partido["oponente"],
                     partido.get("resultado", "?"),
                     partido["fecha"]),
                 font=("Segoe UI", 13, "bold"),
                 bg=P["nav"], fg="white").pack(side="left")
        tk.Label(enc,
                 text="{} sesiones previas".format(
                     prev.get("total_sesiones", 0)),
                 font=("Segoe UI", 10),
                 bg=P["nav"], fg="#A8C8E8").pack(side="right")

        # Tabla comparativa pre vs durante
        sec_comp = tk.LabelFrame(
            self._frame_par_detalle,
            text="  Comparativa: Entrenamiento Previo vs Partido  ",
            font=("Segoe UI", 10, "bold"),
            bg=P["fondo"], fg=P["acento"], padx=10, pady=8)
        sec_comp.pack(fill="x", padx=14, pady=(6, 4))

        todos = set(list(comp["previo"].keys()) +
                    list(comp["en_partido"].keys()))

        if todos:
            enc2 = tk.Frame(sec_comp, bg=P["fondo"])
            enc2.pack(fill="x")
            for h, w in [("Golpe", 22), ("Prom Entreno", 13),
                         ("En Partido", 12), ("Diferencia", 12),
                         ("Estado", 12)]:
                tk.Label(enc2, text=h,
                         font=("Segoe UI", 9, "bold"),
                         bg=P["acento"], fg="white",
                         width=w, padx=4, pady=3).pack(side="left", padx=1)

            for i, g in enumerate(sorted(todos)):
                pr  = comp["previo"].get(g, 0)
                pa  = comp["en_partido"].get(g, 0)
                diff = pa - pr
                if diff < -0.5:
                    estado = "✅ Mejoro"
                    color  = P["exito"]
                elif diff > 0.5:
                    estado = "⚠ Empeoro"
                    color  = P["error"]
                else:
                    estado = "→ Igual"
                    color  = P["texto_suave"]

                bg_f = P["panel"] if i%2==0 else P["fondo"]
                fila = tk.Frame(sec_comp, bg=bg_f)
                fila.pack(fill="x")
                vals = [
                    (g, 22, P["texto"]),
                    ("{:.1f}".format(pr) if pr else "-", 13, P["texto"]),
                    (str(pa) if pa else "-", 12, P["texto"]),
                    ("{:+.1f}".format(diff) if pr else "-", 12,
                     P["error"] if diff > 0 else P["exito"]),
                    (estado, 12, color),
                ]
                for val, w, fg in vals:
                    tk.Label(fila, text=val,
                             font=("Segoe UI", 9),
                             bg=bg_f, fg=fg,
                             width=w, padx=4, pady=3).pack(
                        side="left", padx=1)
        else:
            tk.Label(sec_comp,
                     text="No hay sesiones previas a este partido.",
                     font=("Segoe UI", 9, "italic"),
                     bg=P["fondo"],
                     fg=P["texto_suave"]).pack(anchor="w", pady=6)

        # Recomendaciones
        if comp["recomendaciones"]:
            sec_rec = tk.LabelFrame(
                self._frame_par_detalle,
                text="  Recomendaciones para proximas sesiones  ",
                font=("Segoe UI", 10, "bold"),
                bg=P["fondo"], fg=P["acento"], padx=10, pady=8)
            sec_rec.pack(fill="x", padx=14, pady=(4, 14))
            for rec in comp["recomendaciones"]:
                tk.Label(sec_rec, text="• " + rec,
                         font=("Segoe UI", 10),
                         bg=P["fondo"], fg=P["texto"],
                         wraplength=900, justify="left",
                         anchor="w").pack(fill="x", pady=2)

    # ── Pestaña 4: Plan IA ────────────────────────────────────

    def _generar_plan(self):
        if not self._check_jugador(): return
        j = self._jugador_actual
        if not j.sesiones and not j.partidos:
            messagebox.showwarning("Sin datos",
                "Registra al menos una sesion primero."); return

        # Determinar partido seleccionado
        partido = None
        sel_p   = self._var_partido_plan.get()
        if sel_p and sel_p != "Ninguno":
            idx = int(sel_p.split("#")[1].split(" ")[0]) - 1
            if 0 <= idx < len(j.partidos):
                partido = j.partidos[idx]

        self._btn_generar.config(state="disabled",
                                 text="  Generando...")
        self._lbl_estado.config(
            text="Consultando IA, por favor espera...")
        self._txt_plan.config(state="normal")
        self._txt_plan.delete("1.0", "end")
        self._txt_plan.config(state="disabled")
        self._btn_guardar_plan.config(state="disabled")

        def tarea():
            G   = GrafoRendimiento(j).construir()
            an  = AnalizadorDebilidades(j, G)
            txt, fue = PlanMejora(j, an, partido).generar()
            self.root.after(0, lambda: self._mostrar_plan_resultado(
                txt, fue))

        threading.Thread(target=tarea, daemon=True).start()

    def _mostrar_plan_resultado(self, texto, fuente):
        self._plan_texto = texto
        self._txt_plan.config(state="normal")
        self._txt_plan.delete("1.0", "end")
        self._txt_plan.insert("1.0", texto)
        self._txt_plan.config(state="disabled")
        self._lbl_fuente.config(text="Fuente: {}".format(fuente))
        self._lbl_estado.config(text="")
        self._btn_generar.config(state="normal",
                                 text="  Generar Plan con IA  ")
        self._btn_guardar_plan.config(state="normal")

    def _guardar_plan(self):
        if not self._plan_texto: return
        self._jugador_actual.agregar_avance(self._plan_texto,
                                            tipo="plan_ia")
        self.repo.guardar(self._jugador_actual)
        self._actualizar_historial()
        messagebox.showinfo("Guardado", "Plan guardado en el historial.")

    # ── Pestaña 5: Historial ──────────────────────────────────

    def _actualizar_historial(self):
        self._txt_hist.config(state="normal")
        self._txt_hist.delete("1.0", "end")
        if not self._jugador_actual:
            self._txt_hist.config(state="disabled"); return

        j   = self._jugador_actual
        sep = "─" * 60 + "\n"

        def w(t): self._txt_hist.insert("end", t)

        w("JUGADOR: {}  |  Nivel: {}\n".format(j.nombre, j.nivel))
        w(sep)

        w("\nSESIONES DE ENTRENAMIENTO ({})\n".format(len(j.sesiones)))
        w(sep)
        for s in j.sesiones:
            golpes = ", ".join(
                "{}: {}".format(g, e)
                for g, e in s.get("golpes_practicados", {}).items()
            ) or "sin golpes"
            fis_txt = "Con fisico" if s.get("hizo_fisico") else "Sin fisico"
            w("  #{:<3} {}  [{}]  Periodo: {}\n".format(
                s["id"], s["fecha"], fis_txt, s.get("periodo", "?")))
            w("       Golpes: {}\n".format(golpes))
            if s.get("nota"):
                w("       Nota: {}\n".format(s["nota"]))

        w("\nPARTIDOS ({})\n".format(len(j.partidos)))
        w(sep)
        for p in j.partidos:
            errs = sum(p.get("errores_golpe", {}).values())
            prev = p.get("analisis_previo", {})
            n_ses = prev.get("total_sesiones", 0)
            w("  #{:<3} {}  vs {:<18} {}  Errores: {}  "
              "({} sesiones previas)\n".format(
                p["id"], p["fecha"], p["oponente"],
                p.get("resultado", "?"), errs, n_ses))

        w("\nAVANCES ({})\n".format(len(j.avances)))
        w(sep)
        for a in j.avances:
            tipo = "Plan IA" if a["tipo"] == "plan_ia" else "Manual"
            w("  {}  [{}]\n".format(a["fecha"], tipo))
            for linea in a["contenido"].split("\n")[:3]:
                w("    {}\n".format(linea))

        w("\nCOMENTARIOS DEL ENTRENADOR ({})\n".format(
            len(j.comentarios_coach)))
        w(sep)
        for c in j.comentarios_coach:
            w("  {}  [{}]  {}\n".format(
                c["fecha"], c["coach"], c["texto"]))

        self._txt_hist.config(state="disabled")

    # ── Componentes visuales reutilizables ────────────────────

    def _tarjeta(self, parent, titulo, valor, subtitulo, color):
        P    = PALETA
        card = tk.Frame(parent, bg=color, padx=14, pady=10,
                        relief="flat", bd=0)
        card.pack(side="left", padx=6, expand=True, fill="both")
        tk.Label(card, text=titulo, font=("Segoe UI", 9),
                 bg=color, fg="white").pack(anchor="w")
        tk.Label(card, text=valor, font=("Segoe UI", 22, "bold"),
                 bg=color, fg="white").pack(anchor="w")
        tk.Label(card, text=subtitulo, font=("Segoe UI", 8, "italic"),
                 bg=color, fg="#DDDDDD").pack(anchor="w")

    def _fila_deb(self, parent, pos, nombre, tasa, tend, extra=""):
        P        = PALETA
        etq, color = AnalizadorDebilidades.nivel_error(tasa)
        tend_txt = {"arriba": "↑ empeora", "abajo": "↓ mejora",
                    "igual":  "→ estable",  "->":    "-"
                    }.get(tend, "-")

        fila = tk.Frame(parent, bg=P["fondo"])
        fila.pack(fill="x", pady=3)

        tk.Label(fila, text="#{} {}".format(pos, nombre),
                 font=("Segoe UI", 10, "bold"),
                 bg=P["fondo"], fg=P["texto"],
                 width=26, anchor="w").pack(side="left")

        pct = min(int(tasa * 5), 100)
        cont_b = tk.Frame(fila, bg=P["borde"], width=180, height=14)
        cont_b.pack(side="left", padx=(0, 8))
        cont_b.pack_propagate(False)
        tk.Frame(cont_b, bg=color,
                 width=int(180 * pct / 100),
                 height=14).place(x=0, y=0)

        tk.Label(fila, text=etq,
                 font=("Segoe UI", 9, "bold"),
                 bg=color, fg="white",
                 padx=6, pady=1).pack(side="left", padx=(0, 8))

        tk.Label(fila, text=tend_txt,
                 font=("Segoe UI", 9),
                 bg=P["fondo"],
                 fg=P["texto_suave"]).pack(side="left", padx=(0, 8))

        if extra:
            tk.Label(fila, text=extra,
                     font=("Segoe UI", 8, "italic"),
                     bg=P["fondo"],
                     fg=P["texto_suave"]).pack(side="left")