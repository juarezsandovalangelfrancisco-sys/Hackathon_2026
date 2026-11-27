"""PepeNator - Logros / Mi progreso. main.py: app.mostrar("logros")."""
import csv
import tkinter as tk
from tkinter import filedialog, messagebox

from principal import (F, MATERIALES, Boton, PantallaBase, cargar, clic, guardar, hoy, ola, precio, resumen,
                       tarjeta, ventana, pie_cerrar)


class PantallaLogros(PantallaBase):
    activo = "logros"

    def __init__(self, app):
        super().__init__(app)
        self.cabecera(atras="principal")
        c, b = self.c, self.body
        self.periodo = getattr(app, "_periodo_logros", "Hoy")

        # título con barras
        f = tk.Frame(b, bg=c["fondo"])
        f.pack(fill="x", padx=16, pady=(4, 10))
        ic = tk.Canvas(f, width=56, height=50, bg=c["fondo"], highlightthickness=0)
        ic.pack(side="left", padx=(4, 12))
        for i, alto in enumerate((18, 32, 46)):
            ic.create_rectangle(4 + i * 18, 50 - alto, 18 + i * 18, 50, fill=c["lima2"], outline="")
        t = tk.Frame(f, bg=c["fondo"])
        t.pack(side="left")
        tk.Label(t, text="Mi progreso", font=F(22, True), bg=c["fondo"], fg=c["texto"]).pack(anchor="w")
        tk.Label(t, text="Consulta tu rendimiento y ganancias", font=F(10), bg=c["fondo"], fg=c["suave"]).pack(anchor="w")

        # pestañas
        tabs = tk.Frame(b, bg=c["tarjeta"], highlightthickness=2, highlightbackground=c["borde"])
        tabs.pack(fill="x", padx=16, pady=(0, 10))
        for p in ("Hoy", "Semana", "Mes"):
            tabs.columnconfigure(("Hoy", "Semana", "Mes").index(p), weight=1, uniform="tab")
            es = p == self.periodo
            l = tk.Label(tabs, text=p, font=F(12, True), cursor="hand2",
                         bg=c["lima"] if es else c["tarjeta"], fg=c["boton_txt"] if es else c["texto"])
            l.grid(row=0, column=("Hoy", "Semana", "Mes").index(p), sticky="nsew", padx=2, pady=2, ipady=6)
            l.bind("<Button-1>", lambda e, p=p: self.cambiar(p))

        self.zona = tk.Frame(b, bg=c["fondo"])
        self.zona.pack(fill="x")
        self.contenido()

        # acciones
        ac = tk.Frame(b, bg=c["fondo"])
        ac.pack(fill="x", padx=16, pady=(6, 4))
        ac.columnconfigure((0, 1), weight=1, uniform="a")
        Boton(ac, "➕  Registrar entrega", self.registrar, c, fuente=F(11, True)).grid(row=0, column=0, sticky="ew", padx=(0, 4), ipady=6)
        Boton(ac, "⬇  Exportar CSV", self.exportar, c, "borde", fuente=F(11, True)).grid(row=0, column=1, sticky="ew", padx=(4, 0), ipady=6)
        ola(b, c).pack(fill="x", pady=(10, 0))

    def cambiar(self, p):
        self.app._periodo_logros = p
        self.app.mostrar("logros")

    # ------------------------------------------------------------- contenido
    def contenido(self):
        c, z = self.c, self.zona
        km, kg, total, ingreso, co2 = resumen(self.app, self.periodo)
        et = {"Hoy": "de la jornada", "Semana": "de la semana", "Mes": "del mes"}[self.periodo]

        t1 = tarjeta(z, c)
        t1.pack(fill="x", padx=16, pady=5)
        tk.Label(t1, text="📋  Resumen " + et, font=F(14, True), bg=c["tarjeta"], fg=c["texto"]).pack(anchor="w", padx=14, pady=(10, 4))
        for ico, txt, val, col in (("🛣", "Distancia recorrida", f"{km:.1f} km", c["texto"]),
                                   ("♻", "Material recolectado", f"{total:.1f} kg", c["texto"]),
                                   ("🪙", "Ingreso potencial", f"${ingreso:,.2f}", "#f5c518")):
            fila = tk.Frame(t1, bg=c["tarjeta"], highlightthickness=0)
            fila.pack(fill="x", padx=14, pady=3)
            tk.Label(fila, text=ico, font=("Segoe UI Emoji", 14), bg=c["tarjeta"], fg=c["lima"], width=3).pack(side="left")
            tk.Label(fila, text=txt, font=F(11), bg=c["tarjeta"], fg=c["texto"]).pack(side="left")
            tk.Label(fila, text=val, font=F(13, True), bg=c["tarjeta"], fg=col).pack(side="right")
        tk.Frame(t1, height=6, bg=c["tarjeta"]).pack()

        t2 = tarjeta(z, c)
        t2.pack(fill="x", padx=16, pady=5)
        cab = tk.Frame(t2, bg=c["tarjeta"])
        cab.pack(fill="x", padx=14, pady=(10, 4))
        dn = tk.Canvas(cab, width=44, height=44, bg=c["tarjeta"], highlightthickness=0)
        dn.pack(side="left", padx=(0, 10))
        tk.Label(cab, text="Material por tipo", font=F(14, True), bg=c["tarjeta"], fg=c["texto"]).pack(side="left")
        if not kg or total <= 0:
            dn.create_oval(5, 5, 39, 39, outline=c["borde"], width=7)
            tk.Label(t2, text="Aún no hay material registrado en este periodo.", font=F(10), bg=c["tarjeta"], fg=c["suave"]).pack(padx=14, pady=(2, 12))
        else:
            ini = 90
            for m, v in sorted(kg.items(), key=lambda kv: -kv[1]):
                ext = -359.9 if v == total else -360 * v / total
                dn.create_arc(5, 5, 39, 39, start=ini, extent=ext, style="arc", width=7, outline=MATERIALES[m]["color"])
                ini += ext
            for m, v in sorted(kg.items(), key=lambda kv: -kv[1]):
                fila = tk.Frame(t2, bg=c["tarjeta"])
                fila.pack(fill="x", padx=14, pady=3)
                p = tk.Canvas(fila, width=26, height=26, bg=c["tarjeta"], highlightthickness=0)
                p.pack(side="left", padx=(0, 10))
                p.create_oval(3, 3, 23, 23, fill=MATERIALES[m]["color"], outline="")
                tk.Label(fila, text=m, font=F(11), bg=c["tarjeta"], fg=c["texto"]).pack(side="left")
                tk.Label(fila, text=f"{v:.1f} kg", font=F(12, True), bg=c["tarjeta"], fg=c["texto"]).pack(side="right")
            tk.Frame(t2, height=8, bg=c["tarjeta"]).pack()

        t3 = tk.Frame(z, bg="#1f6a2a", highlightthickness=2, highlightbackground=c["lima"], cursor="hand2")
        t3.pack(fill="x", padx=16, pady=5)
        tk.Label(t3, text="♻", font=("Segoe UI", 38, "bold"), bg="#1f6a2a", fg=c["lima2"]).pack(side="left", padx=14, pady=8)
        tx = tk.Frame(t3, bg="#1f6a2a")
        tx.pack(side="left", pady=8)
        tk.Label(tx, text="Impacto ambiental", font=F(14, True), bg="#1f6a2a", fg="#ffffff").pack(anchor="w")
        tk.Label(tx, text=f"≈ {co2:.0f} kg de CO₂ evitados", font=F(13, True), bg="#1f6a2a", fg="#f5c518").pack(anchor="w")
        clic(t3, lambda: messagebox.showinfo(
            "Impacto ambiental", "Estimación: kg de CO₂ evitados = kg reciclados × factor del material\n"
            + "\n".join(f"• {m}: {d['co2']} kg CO₂/kg" for m, d in MATERIALES.items())
            + "\n\nSon valores aproximados, no una medición oficial.", parent=self.app))

    # --------------------------------------------------------------- acciones
    def registrar(self):
        v, c = ventana(self.app, "Registrar entrega", alto=380)
        mat = tk.StringVar(value="Aluminio")
        tk.Label(v, text="Material", font=F(11, True), bg=c["fondo"], fg=c["texto"]).pack(anchor="w", padx=18)
        om = tk.OptionMenu(v, mat, *MATERIALES)
        om.config(bg=c["tarjeta"], fg=c["texto"], activebackground=c["tarjeta2"], highlightthickness=0, font=F(11))
        om.pack(fill="x", padx=18, pady=(2, 10))
        entradas = {}
        for k, txt in (("kg", "Kilos entregados"), ("km", "Kilómetros recorridos (opcional)")):
            tk.Label(v, text=txt, font=F(11, True), bg=c["fondo"], fg=c["texto"]).pack(anchor="w", padx=18)
            e = tk.Entry(v, font=F(12), bg=c["tarjeta2"], fg=c["texto"], insertbackground=c["texto"], relief="flat")
            e.pack(fill="x", padx=18, pady=(2, 10), ipady=6)
            entradas[k] = e
        entradas["km"].insert(0, "0")

        def guardar_entrega():
            try:
                kg = float(entradas["kg"].get().replace(",", "."))
                km = float(entradas["km"].get().replace(",", ".") or 0)
            except ValueError:
                messagebox.showwarning("Datos inválidos", "Escribe números válidos.", parent=v)
                return
            if kg <= 0 or km < 0:
                messagebox.showwarning("Datos inválidos", "Los kilos deben ser mayores que 0.", parent=v)
                return
            cargar(self.app)["historial"].append({"fecha": hoy().isoformat(), "km": km, "kg": {mat.get(): kg}})
            guardar(self.app)
            v.destroy()
            self.app.mostrar("logros")
        Boton(v, "Guardar", guardar_entrega, c).pack(fill="x", padx=18, pady=4, ipady=5)
        pie_cerrar(v, c, "Cancelar")

    def exportar(self):
        ruta = filedialog.asksaveasfilename(parent=self.app, defaultextension=".csv", initialfile="pepenator_historial.csv",
                                            filetypes=[("CSV", "*.csv")])
        if not ruta:
            return
        try:
            with open(ruta, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.writer(f)
                w.writerow(["fecha", "km_jornada", "material", "kg", "precio_kg_ref", "ingreso_ref"])
                for h in cargar(self.app)["historial"]:
                    for m, kg in h["kg"].items():
                        w.writerow([h["fecha"], h["km"], m, kg, precio(self.app, m), round(kg * precio(self.app, m), 2)])
            messagebox.showinfo("Exportar", "Historial exportado correctamente.", parent=self.app)
        except OSError as e:
            messagebox.showerror("Exportar", f"No se pudo guardar el archivo:\n{e}", parent=self.app)
