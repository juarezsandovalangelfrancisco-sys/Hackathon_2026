"""PepeNator - Planear ruta (Mapa). main.py: app.mostrar("mapa")."""
import tkinter as tk
from tkinter import messagebox, simpledialog

from principal import (F, MATERIALES, Boton, BotonCirculo, PantallaBase, clic, fondo_mapa, guardar, hoy,
                       pin, precio, punto_usuario, rect_red, tarjeta, cargar)

# Posiciones (fracción del mapa) de los puntos de recolección por material y de la tienda final
POS_MAT = {"Aluminio": (.22, .62), "PET": (.36, .30), "Cartón": (.14, .38), "Vidrio": (.52, .66), "Chatarra": (.62, .42)}
USUARIO = (.30, .90)
TIENDA = (.80, .14)
PASOS = 160


def estimar(n_materiales):
    """Estimación simple: paradas = materiales + tienda; km y minutos derivados."""
    paradas = n_materiales + 1 if n_materiales else 0
    km = round(1.0 + 1.4 * paradas, 1) if paradas else 0.0
    return paradas, km, round(km * 3.46)


class PantallaMapa(PantallaBase):
    activo = "mapa"

    def __init__(self, app):
        super().__init__(app)
        c, b = self.c, self.body
        if not hasattr(app, "sel_materiales"):
            app.sel_materiales = ["Aluminio", "PET"]
        self.sel = app.sel_materiales
        self.anim, self.paso, self.ruta_px = None, 0, []

        # --- encabezado
        f = tk.Frame(b, bg=c["fondo"])
        f.pack(fill="x", padx=16, pady=(14, 0))
        BotonCirculo(f, "‹", lambda: app.mostrar("principal"), c, fuente=F(20, True)).pack(side="left")
        BotonCirculo(f, "👤", lambda: app.mostrar("perfil"), c, fuente=("Segoe UI Emoji", 14)).pack(side="right")
        tk.Label(f, text="Planear ruta", font=F(20, True), bg=c["fondo"], fg=c["texto"]).pack(expand=True)
        tk.Label(b, text="Selecciona tus materiales y planifica tu ruta", font=F(10), bg=c["fondo"], fg=c["suave"]).pack(pady=(6, 8))

        # --- mapa
        self.cv = tk.Canvas(b, height=330, bg=c["mapa"], highlightthickness=1, highlightbackground=c["borde"])
        self.cv.pack(fill="x", padx=16)
        self.cv.bind("<Configure>", lambda e: self.dibujar())

        # --- materiales
        tk.Label(b, text="¿Qué materiales tienes?", font=F(13, True), bg=c["fondo"], fg=c["texto"]).pack(anchor="w", padx=16, pady=(12, 6))
        self.chips = tk.Frame(b, bg=c["fondo"])
        self.chips.pack(fill="x", padx=16)

        # --- resumen
        r = tarjeta(b, c)
        r.pack(fill="x", padx=16, pady=12)
        sup = tk.Frame(r, bg=c["tarjeta"])
        sup.pack(fill="x", padx=14, pady=(10, 4))
        tk.Label(sup, text="Ruta sugerida", font=F(13, True), bg=c["tarjeta"], fg=c["texto"]).pack(side="left")
        self.l_km = tk.Label(sup, font=F(13, True), bg=c["tarjeta"], fg=c["texto"])
        self.l_km.pack(side="right")
        inf = tk.Frame(r, bg=c["tarjeta"])
        inf.pack(fill="x", padx=14, pady=(0, 10))
        tk.Label(inf, text="🛣", font=("Segoe UI Emoji", 14), bg=c["tarjeta"], fg=c["lima"]).pack(side="left")
        self.l_par = tk.Label(inf, font=F(12), bg=c["tarjeta"], fg=c["texto"])
        self.l_par.pack(side="left", padx=6)
        self.l_min = tk.Label(inf, font=F(12), bg=c["tarjeta"], fg=c["texto"])
        self.l_min.pack(side="right")
        tk.Label(inf, text="🕒", font=("Segoe UI Emoji", 14), bg=c["tarjeta"], fg=c["lima"]).pack(side="right", padx=(0, 6))

        self.btn = Boton(b, "➤  Iniciar ruta", self.alternar, c, fuente=F(14, True))
        self.btn.pack(fill="x", padx=16, pady=(0, 14), ipady=8)
        self.refrescar()

    # ------------------------------------------------------------ materiales
    def refrescar(self):
        c = self.c
        for w in self.chips.winfo_children():
            w.destroy()
        for i, (m, d) in enumerate(MATERIALES.items()):
            self.chips.columnconfigure(i % 3, weight=1, uniform="chip")
            on = m in self.sel
            ch = tk.Frame(self.chips, bg=c["sel"] if on else c["tarjeta"], highlightthickness=2,
                          highlightbackground=c["lima2"] if on else c["borde"])
            ch.grid(row=i // 3, column=i % 3, sticky="nsew", padx=3, pady=3)
            bg = c["sel"] if on else c["tarjeta"]
            tk.Label(ch, text=d["icono"], font=("Segoe UI Emoji", 20), bg=bg, fg=d["color"]).pack(pady=(8, 0))
            tk.Label(ch, text=d["etiqueta"], font=F(9), bg=bg, fg=c["texto"] if on else c["suave"], wraplength=80).pack(pady=(0, 8), padx=4)
            if on:
                tk.Label(ch, text="✓", font=F(9, True), bg=c["lima2"], fg=c["boton_txt"]).place(relx=1.0, x=-2, y=2, anchor="ne")
            clic(ch, lambda m=m: self.alternar_material(m))
        paradas, km, minutos = estimar(len(self.sel))
        self.l_km.config(text=f"≈ {km} km")
        self.l_par.config(text=f"{paradas} paradas")
        self.l_min.config(text=f"≈ {minutos} min")
        self.dibujar()

    def alternar_material(self, m):
        if self.anim:
            messagebox.showinfo("Ruta en curso", "Detén la ruta para cambiar los materiales.", parent=self.app)
            return
        if m in self.sel:
            self.sel.remove(m)
        else:
            self.sel.append(m)
        self.refrescar()

    # ------------------------------------------------------------------ mapa
    def dibujar(self):
        cv, c, w, h = self.cv, self.c, self.cv.winfo_width(), self.cv.winfo_height()
        if w < 60:
            return
        cv.delete("all")
        fondo_mapa(cv, w, h, c, seed=11)
        orden, actual, pend = [], USUARIO, [m for m in self.sel]
        while pend:                                              # vecino más cercano
            sig = min(pend, key=lambda m: (POS_MAT[m][0] - actual[0]) ** 2 + (POS_MAT[m][1] - actual[1]) ** 2)
            pend.remove(sig)
            orden.append(sig)
            actual = POS_MAT[sig]
        puntos = [USUARIO] + [POS_MAT[m] for m in orden] + ([TIENDA] if orden else [])
        self.ruta_px = []
        for (x1, y1), (x2, y2) in zip(puntos, puntos[1:]):
            xm = (x1 + x2) / 2
            self.ruta_px += [(x1 * w, y1 * h), (xm * w, y1 * h), (xm * w, y2 * h), (x2 * w, y2 * h)]
        if len(self.ruta_px) >= 2:
            cv.create_line(*[v for p in self.ruta_px for v in p], fill=c["naranja"], width=5, smooth=True, capstyle="round")
        for m in orden:
            tag = "pin_" + m
            pin(cv, POS_MAT[m][0] * w, POS_MAT[m][1] * h, "#8cc63f", tag, "♻", 18)
            cv.tag_bind(tag, "<Button-1>", lambda e, m=m: messagebox.showinfo(
                MATERIALES[m]["etiqueta"], f"Punto de recolección de {MATERIALES[m]['etiqueta']}\nPrecio ref.: ${precio(self.app, m):.2f}/kg", parent=self.app))
        pin(cv, TIENDA[0] * w, TIENDA[1] * h, c["naranja"], "tienda", "🏪", 20)
        cv.tag_bind("tienda", "<Button-1>", lambda e: messagebox.showinfo("Centro de acopio", "Destino final: aquí vendes tus materiales.", parent=self.app))
        if self.st["ajustes"]["ubic"]:
            punto_usuario(cv, USUARIO[0] * w, USUARIO[1] * h)
        rect_red(cv, w - 62, h - 130, w - 14, h - 82, 10, fill="#0b1a12", outline=c["borde"], tags="centrar")
        cv.create_text(w - 38, h - 106, text="◎", fill="#ffffff", font=F(18, True), tags="centrar")
        cv.tag_bind("centrar", "<Button-1>", lambda e: self.centrar())
        if self.anim:
            x, y = self.pos_en(self.paso)
            cv.create_oval(x - 9, y - 9, x + 9, y + 9, fill="#a6e22e", outline="#ffffff", width=2, tags="mov")

    def centrar(self):
        if not self.st["ajustes"]["ubic"]:
            if messagebox.askyesno("Ubicación desactivada", "Activa la ubicación en Configuración.\n¿Ir a Configuración?", parent=self.app):
                self.app.mostrar("configuracion")
            return
        w, h = self.cv.winfo_width(), self.cv.winfo_height()
        x, y = USUARIO[0] * w, USUARIO[1] * h
        for i, r in enumerate((30, 44, 58)):
            self.after(i * 120, lambda r=r: self.cv.create_oval(x - r, y - r, x + r, y + r, outline="#2f80ed", width=2, tags="pulso"))
        self.after(600, lambda: self.cv.delete("pulso"))

    # -------------------------------------------------------------- recorrido
    def pos_en(self, i):
        pts = self.ruta_px
        tramos = [((x2 - x1) ** 2 + (y2 - y1) ** 2) ** .5 for (x1, y1), (x2, y2) in zip(pts, pts[1:])]
        d = min(i / PASOS, 1) * sum(tramos)
        for (x1, y1), (x2, y2), L in zip(pts, pts[1:], tramos):
            if d <= L or L == 0:
                t = d / L if L else 1
                return x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
            d -= L
        return pts[-1]

    def alternar(self):
        if self.anim:
            self.detener()
            return
        if not self.sel:
            messagebox.showinfo("Planear ruta", "Selecciona al menos un material para crear la ruta.", parent=self.app)
            return
        self.paso = 0
        self.btn.config(text="■  Detener ruta")
        self.anim = self.after(30, self.avanzar)

    def avanzar(self):
        self.paso += 1
        x, y = self.pos_en(self.paso)
        if not self.cv.find_withtag("mov"):
            self.cv.create_oval(0, 0, 0, 0, fill="#a6e22e", outline="#ffffff", width=2, tags="mov")
        self.cv.coords("mov", x - 9, y - 9, x + 9, y + 9)
        self.cv.tag_raise("mov")
        if self.paso >= PASOS:
            self.anim = None
            self.btn.config(text="➤  Iniciar ruta")
            self.finalizar()
        else:
            self.anim = self.after(30, self.avanzar)

    def detener(self):
        if self.anim:
            self.after_cancel(self.anim)
        self.anim = None
        self.cv.delete("mov")
        self.btn.config(text="➤  Iniciar ruta")

    def finalizar(self):
        self.cv.delete("mov")
        kg = {}
        for m in list(self.sel):
            v = simpledialog.askfloat("Material recolectado", f"¿Cuántos kg de {MATERIALES[m]['etiqueta']} recolectaste?\n(0 si ninguno)",
                                      parent=self.app, minvalue=0, maxvalue=10000, initialvalue=0)
            if v:
                kg[m] = round(v, 2)
        if not kg:
            messagebox.showinfo("Ruta completada", "Ruta completada. No se registró material.", parent=self.app)
            return
        _, km, _ = estimar(len(self.sel))
        cargar(self.app)["historial"].append({"fecha": hoy().isoformat(), "km": km, "kg": kg})
        guardar(self.app)
        if messagebox.askyesno("Ruta completada", "Jornada registrada. ¿Ver tu progreso en Logros?", parent=self.app):
            self.app.mostrar("logros")

    def destroy(self):
        if self.anim:
            try:
                self.after_cancel(self.anim)
            except tk.TclError:
                pass
            self.anim = None
        super().destroy()
