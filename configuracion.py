"""PepeNator - Configuración. main.py: app.mostrar("configuracion")."""
import datetime
import os
import re
import tkinter as tk
from tkinter import messagebox, simpledialog

from principal import (F, Boton, Interruptor, PantallaBase, cargar, clic, guardar, ola, pie_cerrar, tarjeta, ventana)

FAQ = [
    ("¿Cómo se calculan los precios?", "Son precios de referencia por kilo. Cada centro puede pagar distinto; confirma al llegar."),
    ("¿Cómo planeo una ruta?", "Ve a Mapa, marca los materiales que tienes y pulsa «Iniciar ruta»."),
    ("¿Dónde veo mis ganancias?", "En Logros puedes ver distancia, kilos, ingreso potencial e impacto por día, semana o mes."),
    ("¿Cómo cambio mis datos?", "En Mi cuenta → Editar perfil, o toca el icono de perfil arriba a la derecha."),
]


class PantallaConfiguracion(PantallaBase):
    activo = "configuracion"

    def __init__(self, app):
        super().__init__(app)
        self.cabecera(atras="principal")
        self.titulo("⚙", "Configuración", "Personaliza tu experiencia en PepeNator+")
        c, b, aj = self.c, self.body, self.st["ajustes"]

        s = self.seccion("👤", "Mi cuenta")
        self.fila(s, "👤", "Editar perfil", lambda: app.mostrar("perfil"))
        self.fila(s, "🪪", "Datos personales", lambda: app.mostrar("perfil"))
        self.fila(s, "🪙", "Métodos de pago", self.metodos_pago, ultima=True)

        s = self.seccion("🎚", "Preferencias")
        self.fila(s, "🔔", "Notificaciones", None, extra=lambda p: Interruptor(p, aj["notif"], lambda v: self.cambiar("notif", v), c))
        self.fila(s, "📍", "Ubicación", None, extra=lambda p: Interruptor(p, aj["ubic"], lambda v: self.cambiar("ubic", v), c))
        self.fila(s, "🌙", "Tema", self.menu_tema, valor=aj["tema"], ultima=True)

        s = self.seccion("🎧", "Ayuda y soporte")
        self.fila(s, "❓", "Centro de ayuda", self.centro_ayuda)
        self.fila(s, "⚠", "Reportar un problema", self.reportar)
        self.fila(s, "ℹ", "Acerca de PepeNator+", self.acerca, ultima=True)

        Boton(b, "⏻  Cerrar sesión", self.cerrar_sesion, c, "borde", fuente=F(13, True)).pack(fill="x", padx=16, pady=14, ipady=8)
        ola(b, c).pack(fill="x")

    # ---------------------------------------------------------------- piezas
    def seccion(self, icono, titulo):
        c = self.c
        t = tarjeta(self.body, c)
        t.pack(fill="x", padx=16, pady=6)
        h = tk.Frame(t, bg=c["tarjeta"])
        h.pack(fill="x", padx=14, pady=(10, 2))
        tk.Label(h, text=icono, font=("Segoe UI Emoji", 15), bg=c["tarjeta"], fg=c["lima"]).pack(side="left", padx=(0, 8))
        tk.Label(h, text=titulo, font=F(14, True), bg=c["tarjeta"], fg=c["texto"]).pack(side="left")
        return t

    def fila(self, padre, icono, texto, comando, extra=None, valor=None, ultima=False):
        c = self.c
        tk.Frame(padre, height=1, bg=c["borde"]).pack(fill="x", padx=14)
        f = tk.Frame(padre, bg=c["tarjeta"])
        f.pack(fill="x", padx=14, pady=6)
        tk.Label(f, text=icono, font=("Segoe UI Emoji", 13), bg=c["tarjeta"], fg=c["lima"], width=3).pack(side="left")
        tk.Label(f, text=texto, font=F(11), bg=c["tarjeta"], fg=c["texto"]).pack(side="left")
        if extra:
            extra(f).pack(side="right")
        else:
            tk.Label(f, text="›", font=F(16, True), bg=c["tarjeta"], fg=c["texto"]).pack(side="right")
            if valor:
                tk.Label(f, text=valor, font=F(11), bg=c["tarjeta"], fg=c["texto"]).pack(side="right", padx=6)
            clic(f, comando)
        if ultima:
            tk.Frame(padre, height=4, bg=c["tarjeta"]).pack()

    # -------------------------------------------------------------- acciones
    def cambiar(self, clave, valor):
        self.st["ajustes"][clave] = valor
        guardar(self.app)

    def menu_tema(self):
        m = tk.Menu(self.app, tearoff=0)
        for t in ("Oscuro", "Claro"):
            m.add_command(label=t, command=lambda t=t: self.fijar_tema(t))
        m.tk_popup(self.winfo_pointerx(), self.winfo_pointery())

    def fijar_tema(self, t):
        self.cambiar("tema", t)
        self.app.mostrar("configuracion")          # se reconstruye con los colores nuevos

    def metodos_pago(self):
        v, c = ventana(self.app, "Métodos de pago", alto=440)
        lista = tk.Frame(v, bg=c["fondo"])
        lista.pack(fill="x", padx=18)

        def pintar():
            for w in lista.winfo_children():
                w.destroy()
            for i, m in enumerate(self.st["pagos"]):
                f = tarjeta(lista, c)
                f.pack(fill="x", pady=3)
                tk.Label(f, text="🪙  " + m, font=F(11), bg=c["tarjeta"], fg=c["texto"]).pack(side="left", padx=10, pady=10)
                x = tk.Label(f, text="✕", font=F(12, True), bg=c["tarjeta"], fg=c["error"], cursor="hand2")
                x.pack(side="right", padx=12)
                x.bind("<Button-1>", lambda e, i=i: quitar(i))
            if not self.st["pagos"]:
                tk.Label(lista, text="Sin métodos guardados.", font=F(10), bg=c["fondo"], fg=c["suave"]).pack(pady=10)

        def quitar(i):
            if messagebox.askyesno("Quitar", f"¿Quitar «{self.st['pagos'][i]}»?", parent=v):
                del self.st["pagos"][i]
                guardar(self.app)
                pintar()

        def agregar():
            n = simpledialog.askstring("Nuevo método", "Nombre o alias (ej. «Transferencia BBVA», «Efectivo»):", parent=v)
            if not n or not n.strip():
                return
            n = n.strip()[:40]
            if len(re.sub(r"\D", "", n)) >= 9:
                messagebox.showwarning("Por seguridad", "No guardes números de tarjeta o cuenta completos. Usa solo un alias.", parent=v)
                return
            self.st["pagos"].append(n)
            guardar(self.app)
            pintar()
        pintar()
        Boton(v, "➕  Agregar método", agregar, c).pack(fill="x", padx=18, pady=10, ipady=5)
        pie_cerrar(v, c)

    def centro_ayuda(self):
        v, c = ventana(self.app, "Centro de ayuda", alto=480)
        for preg, resp in FAQ:
            f = tarjeta(v, c)
            f.pack(fill="x", padx=18, pady=3)
            cab = tk.Label(f, text="▸  " + preg, font=F(11, True), bg=c["tarjeta"], fg=c["texto"], anchor="w", cursor="hand2")
            cab.pack(fill="x", padx=10, pady=8)
            cuerpo = tk.Label(f, text=resp, font=F(10), bg=c["tarjeta"], fg=c["suave"], wraplength=320, justify="left", anchor="w")

            def alternar(e=None, cab=cab, cuerpo=cuerpo, preg=preg):
                if cuerpo.winfo_ismapped():
                    cuerpo.pack_forget()
                    cab.config(text="▸  " + preg)
                else:
                    cuerpo.pack(fill="x", padx=12, pady=(0, 10))
                    cab.config(text="▾  " + preg)
            cab.bind("<Button-1>", alternar)
        pie_cerrar(v, c)

    def reportar(self):
        v, c = ventana(self.app, "Reportar un problema", alto=420)
        tk.Label(v, text="Cuéntanos qué pasó:", font=F(11), bg=c["fondo"], fg=c["texto"]).pack(anchor="w", padx=18)
        txt = tk.Text(v, height=9, font=F(11), bg=c["tarjeta2"], fg=c["texto"], insertbackground=c["texto"], relief="flat", wrap="word")
        txt.pack(fill="x", padx=18, pady=8)

        def enviar():
            t = txt.get("1.0", "end").strip()
            if len(t) < 10:
                messagebox.showwarning("Reporte", "Describe el problema con al menos 10 caracteres.", parent=v)
                return
            ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reportes_pepenator.txt")
            try:
                with open(ruta, "a", encoding="utf-8") as f:
                    f.write(f"[{datetime.datetime.now():%Y-%m-%d %H:%M}] {self.st['_u']}: {t}\n\n")
            except OSError as e:
                messagebox.showerror("Reporte", f"No se pudo guardar el reporte:\n{e}", parent=v)
                return
            v.destroy()
            messagebox.showinfo("Reporte", "¡Gracias! Tu reporte quedó guardado en reportes_pepenator.txt.", parent=self.app)
        Boton(v, "Enviar reporte", enviar, c).pack(fill="x", padx=18, pady=4, ipady=5)
        pie_cerrar(v, c, "Cancelar")

    def acerca(self):
        messagebox.showinfo("Acerca de PepeNator+", "PepeNator+\nVersión 1.0\n\nEncuentra, recicla y gana más.\n"
                            "Los precios y centros mostrados son de ejemplo.", parent=self.app)

    def cerrar_sesion(self):
        if not messagebox.askyesno("Cerrar sesión", "¿Seguro que quieres cerrar sesión?", parent=self.app):
            return
        guardar(self.app)
        self.app.usuario = None
        self.app._pn = None
        self.app.mostrar("inicio")                  # igual que tu _salir original
