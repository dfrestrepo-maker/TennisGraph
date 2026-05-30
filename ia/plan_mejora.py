# ══════════════════════════════════════════════════════════════
#  ia/plan_mejora.py
#  Clase PlanMejora — genera el plan con Ollama/Claude/Simulado
#  ahora con contexto semanal y comparativa partido.
# ══════════════════════════════════════════════════════════════

from constantes import MODELO_OLLAMA


class PlanMejora:
    """
    Genera el plan de mejora usando IA.
    Incluye el analisis semanal y la comparativa pre/durante partido.

    Uso:
        plan          = PlanMejora(jugador, analizador, partido=None)
        texto, fuente = plan.generar()
    """

    MODELO = MODELO_OLLAMA

    def __init__(self, jugador, analizador, partido=None):
        """
        Parametros:
            jugador    (Jugador)               : modelo del jugador
            analizador (AnalizadorDebilidades) : instancia ya construida
            partido    (dict | None)           : partido a analizar (opcional)
        """
        self.jugador    = jugador
        self.analizador = analizador
        self.partido    = partido

    def generar(self):
        prompt = self._construir_prompt()

        # Intento 1: Ollama
        try:
            import ollama
            resp = ollama.chat(
                model=self.MODELO,
                messages=[{"role": "user", "content": prompt}]
            )
            return resp["message"]["content"], "Ollama ({})".format(self.MODELO)
        except Exception:
            pass

        # Intento 2: Claude AI
        try:
            import anthropic
            client = anthropic.Anthropic()
            msg = client.messages.create(
                model="claude-sonnet-4-20250514", max_tokens=600,
                messages=[{"role": "user", "content": prompt}]
            )
            return msg.content[0].text, "Claude AI"
        except Exception:
            pass

        # Intento 3: Simulado
        return self._simulado(), "Modo simulado"

    # ── Construccion del prompt ───────────────────────────────

    def _construir_prompt(self):
        deb   = self.analizador.debilidades_globales()
        fis   = self.analizador.debilidades_fisicas_globales()
        sems  = self.jugador.periodos_disponibles()

        resumen_deb = "\n".join(
            "  - {}: {:.1f} errores prom/dia ({} errores total)".format(g, p, t)
            for g, t, p in deb[:4]
        ) or "  Sin datos tecnicos."

        resumen_fis = "\n".join(
            "  - {}: deficit {:.1f}%".format(a, d)
            for a, d in fis[:4]
        ) or "  Sin datos fisicos."

        # Contexto del partido si existe
        contexto_partido = ""
        if self.partido:
            comp = self.analizador.comparar_partido(self.partido)
            peores  = comp["peores"][:3]
            mejoras = comp["mejoras"][:2]
            contexto_partido = (
                "\nPARTIDO vs {}  resultado: {}\n"
                "Golpes que empeoraron en partido:\n{}\n"
                "Golpes que mejoraron en partido:\n{}\n"
            ).format(
                self.partido.get("oponente", "?"),
                self.partido.get("resultado", "?"),
                "\n".join("  - {}: prom {:.1f} → partido {:.1f}".format(
                    g, pr, pa) for g, pr, pa, _ in peores) or "  Ninguno",
                "\n".join("  - {}: prom {:.1f} → partido {:.1f}".format(
                    g, pr, pa) for g, pr, pa, _ in mejoras) or "  Ninguno",
            )

        return (
            "Eres entrenador de tenis experto. "
            "Analiza el siguiente perfil semanal y genera un plan.\n\n"
            "Jugador: {}  |  Nivel: {}\n"
            "Semanas registradas: {}  |  Partidos: {}\n\n"
            "DEBILIDADES TECNICAS ACUMULADAS:\n{}\n\n"
            "DEBILIDADES FISICAS:\n{}\n"
            "{}\n"
            "Responde con este formato:\n"
            "1. DIAGNOSTICO SEMANAL:\n"
            "2. GOLPE PRIORITARIO A TRABAJAR:\n"
            "3. EJERCICIOS PARA ESE GOLPE:\n"
            "4. ASPECTO FISICO PRIORITARIO:\n"
            "5. RUTINA FISICA:\n"
            "6. MEJORAS DETECTADAS EN PARTIDO:\n"
            "7. META PARA LA PROXIMA SEMANA:\n\n"
            "En espanol. Max 300 palabras. Tono motivador y concreto."
        ).format(
            self.jugador.nombre,
            self.jugador.nivel,
            len(sems),
            len(self.jugador.partidos),
            resumen_deb,
            resumen_fis,
            contexto_partido,
        )

    # ── Plan simulado ─────────────────────────────────────────

    def _simulado(self):
        deb = self.analizador.debilidades_globales()
        fis = self.analizador.debilidades_fisicas_globales()
        g1  = deb[0][0] if deb else "ningun golpe"
        f1  = fis[0][0] if fis else "ningun aspecto"

        comp_txt = ""
        if self.partido:
            comp     = self.analizador.comparar_partido(self.partido)
            peores   = comp["peores"]
            mejoras  = comp["mejoras"]
            if peores:
                g, pr, pa, d = peores[0]
                comp_txt = (
                    "\n6. MEJORAS DETECTADAS EN PARTIDO\n"
                    "   '{}' empero en partido ({:.1f} vs {:.1f} en entreno). "
                    "Priorizar en proxima semana.\n"
                ).format(g, pa, pr)
            if mejoras:
                g, pr, pa, d = mejoras[0]
                comp_txt += (
                    "   '{}' mejoro en partido ({:.1f} vs {:.1f} en entreno). "
                    "Buen trabajo.\n"
                ).format(g, pa, pr)

        return (
            "1. DIAGNOSTICO SEMANAL\n"
            "   {} muestra mayor deficit en '{}' y fisicamente en '{}'.\n\n"
            "2. GOLPE PRIORITARIO: {}\n"
            "   Mayor acumulacion de errores en las sesiones.\n\n"
            "3. EJERCICIOS\n"
            "   - 50 repeticiones con pelota lenta, foco en contacto.\n"
            "   - Sombra sin pelota para corregir la mecanica.\n\n"
            "4. ASPECTO FISICO: {}\n"
            "   Mayor deficit respecto al nivel optimo.\n\n"
            "5. RUTINA FISICA\n"
            "   - Intervalos 30s/30s x 8 series, 3 veces/semana.\n"
            "   - Agilidad con conos en cancha.\n"
            "{}\n"
            "7. META PROXIMA SEMANA\n"
            "   Reducir errores en '{}' un 15% respecto a esta semana.\n\n"
            "[Instala Ollama y ejecuta 'ollama pull llama3' para IA real.]"
        ).format(
            self.jugador.nombre, g1, f1,
            g1, f1, comp_txt, g1
        )