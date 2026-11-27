"""PepeNator - Pantalla principal (Inicio).

La abre main.py con app.mostrar("principal") cuando el login es correcto.
Este archivo también contiene las utilidades que comparten mapa.py, logros.py,
configuracion.py y perfil.py (colores, datos guardados, menú inferior, widgets).
"""
import datetime
import json
import os
import random
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog

try:                                    # Pillow es opcional (solo para fotos)
    from PIL import Image, ImageOps, ImageTk
except ImportError:                     # pragma: no cover
    Image = ImageOps = ImageTk = None

RUTA_DATOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pepenator_datos.json")

# ----------------------------------------------------------------- colores
OSCURO = dict(fondo="#0b2a1c", tarjeta="#123524", tarjeta2="#14392a", borde="#2f6b3f",
              texto="#ffffff", suave="#c9d8cf", lima="#8cc63f", lima2="#a6e22e",
              naranja="#f7941d", mapa="#0f2a1d", calle="#1f4a30", error="#ff8a80",
              boton_txt="#0b2a1c", sel="#2a5a1f")
CLARO = dict(fondo="#eef5ec", tarjeta="#ffffff", tarjeta2="#e3efe0", borde="#8cc63f",
             texto="#0b2a1c", suave="#4a6455", lima="#5a9a22", lima2="#8cc63f",
             naranja="#e07b00", mapa="#d9e8d4", calle="#b9d1b0", error="#c62828",
             boton_txt="#ffffff", sel="#cfe8b8")


def F(tam, negrita=False, sub=False):
    est = ("bold " if negrita else "") + ("underline" if sub else "")
    return ("Segoe UI", tam, est.strip() or "normal")


# ------------------------------------------------------------------- datos
MATERIALES = {
    "Aluminio": dict(etiqueta="Aluminio", precio=18.5, co2=2.0, color="#f7941d", icono="🥫",
                     ej="Latas de refresco y cerveza, perfiles, papel aluminio limpio"),
    "PET": dict(etiqueta="PET / Plástico", precio=6.2, co2=1.5, color="#2e9e4f", icono="🧴",
                ej="Botellas de agua y refresco (PET #1), envases transparentes"),
    "Cartón": dict(etiqueta="Cartón / Papel", precio=2.1, co2=1.2, color="#f5c518", icono="📦",
                   ej="Cajas, periódico, revistas, hojas de oficina"),
    "Vidrio": dict(etiqueta="Vidrio", precio=1.2, co2=0.3, color="#4fc3f7", icono="🍾",
                   ej="Botellas y frascos sin tapa ni etiquetas gruesas"),
    "Chatarra": dict(etiqueta="Chatarra", precio=5.4, co2=0.8, color="#b0bec5", icono="🔩",
                     ej="Fierro, láminas, herrajes, piezas metálicas"),
}

CENTROS = [
    dict(nombre="ReciclaMás", km=2.9, min=8, factor=1.00, pos=(0.78, 0.20)),
    dict(nombre="EcoAcopio Norte", km=1.4, min=5, factor=0.90, pos=(0.17, 0.62)),
    dict(nombre="Recicladora La Verde", km=3.8, min=11, factor=0.85, pos=(0.84, 0.62)),
]

UBICACIONES = ["Tu ubicación actual", "Centro Histórico, CDMX", "Coyoacán, CDMX", "Iztapalapa, CDMX"]

CONSEJOS = [
    "Enjuaga y aplasta las latas y botellas: ocupan menos espacio y se pagan mejor.",
    "Separa el cartón limpio del mojado: el mojado se paga menos o no se recibe.",
    "Junta tus materiales y haz una sola ruta: ahorras tiempo y gasolina.",
    "Quita las tapas de las botellas de vidrio antes de entregarlas.",
]


MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]


def fecha_larga(txt):
    """'15/03/1995' -> '15 de marzo de 1995'."""
    try:
        d = datetime.datetime.strptime(txt, "%d/%m/%Y")
        return f"{d.day} de {MESES[d.month - 1]} de {d.year}"
    except ValueError:
        return txt


def hoy():
    return datetime.date.today()


def _nuevo(usuario):
    return {
        "perfil": {"nombre": "Usuario PepeNator",
                   "correo": usuario if usuario and usuario != "invitado" else "usuario@pepenator.com",
                   "telefono": "+52 55 1234 5678", "nacimiento": "15/03/1995", "foto": ""},
        "ajustes": {"notif": True, "ubic": True, "tema": "Oscuro"},
        "pagos": ["Efectivo"],
        "ubicacion": UBICACIONES[0],
        # Jornada de ejemplo para que Logros no aparezca vacío. Se puede borrar.
        "historial": [{"fecha": hoy().isoformat(), "km": 5.2,
                       "kg": {"PET": 20.0, "Cartón": 12.0, "Aluminio": 6.5}}],
    }


def cargar(app):
    """Devuelve (y guarda en app._pn) los datos del usuario que inició sesión."""
    usuario = getattr(app, "usuario", None) or "invitado"
    st = getattr(app, "_pn", None)
    if st is not None and st.get("_u") == usuario:
        return st
    try:
        with open(RUTA_DATOS, encoding="utf-8") as f:
            todo = json.load(f)
    except (OSError, ValueError):
        todo = {}
    base = _nuevo(usuario)
    st = todo.get(usuario) or base
    for k, v in base.items():                       # completa claves que falten
        st.setdefault(k, v)
    for k, v in base["perfil"].items():
        st["perfil"].setdefault(k, v)
    for k, v in base["ajustes"].items():
        st["ajustes"].setdefault(k, v)
    st["_u"] = usuario
    app._pn = st
    return st


def guardar(app):
    st = cargar(app)
    try:
        with open(RUTA_DATOS, encoding="utf-8") as f:
            todo = json.load(f)
    except (OSError, ValueError):
        todo = {}
    todo[st["_u"]] = {k: v for k, v in st.items() if k != "_u"}
    try:
        with open(RUTA_DATOS, "w", encoding="utf-8") as f:
            json.dump(todo, f, ensure_ascii=False, indent=2)
    except OSError:
        messagebox.showwarning("PepeNator", "No se pudieron guardar los datos en disco.", parent=app)


def paleta(app):
    return CLARO if cargar(app)["ajustes"].get("tema") == "Claro" else OSCURO


def precio(app, mat):
    return getattr(app, "_precios", {}).get(mat, MATERIALES[mat]["precio"])


def resumen(app, periodo):
    """(km, kg_por_material, kg_total, ingreso, co2) del periodo Hoy / Semana / Mes."""
    dias = {"Hoy": 1, "Semana": 7, "Mes": 30}[periodo]
    desde = hoy() - datetime.timedelta(days=dias - 1)
    km, kg = 0.0, {}
    for h in cargar(app)["historial"]:
        try:
            f = datetime.date.fromisoformat(h["fecha"])
        except (ValueError, KeyError):
            continue
        if desde <= f <= hoy():
            km += h.get("km", 0)
            for m, v in h.get("kg", {}).items():
                kg[m] = kg.get(m, 0) + v
    total = sum(kg.values())
    ingreso = sum(v * precio(app, m) for m, v in kg.items() if m in MATERIALES)
    co2 = sum(v * MATERIALES[m]["co2"] for m, v in kg.items() if m in MATERIALES)
    return km, kg, total, ingreso, co2


def kg_totales(app):
    return sum(sum(h.get("kg", {}).values()) for h in cargar(app)["historial"])


def nivel(app):
    kg = kg_totales(app)
    if kg < 10:
        return "Principiante"
    if kg < 500:
        return "Reciclador"
    if kg < 2000:
        return "Reciclador Pro"
    return "Eco Héroe"


def mejor_oferta(app):
    """(centro, material, precio/kg) con el mejor pago."""
    return max(((c, m, precio(app, m) * c["factor"]) for c in CENTROS for m in MATERIALES),
               key=lambda t: t[2])


# ---------------------------------------------------------------- widgets
def clic(w, fn):
    """Hace clicable un widget y todos sus hijos."""
    w.bind("<Button-1>", lambda e: fn())
    try:
        w.config(cursor="hand2")
    except tk.TclError:
        pass
    for h in w.winfo_children():
        clic(h, fn)


def rect_red(cv, x1, y1, x2, y2, r=14, **kw):
    pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
           x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return cv.create_polygon(pts, smooth=True, **kw)


class Boton(tk.Label):
    """Botón en forma de píldora. estilo: 'lleno' | 'borde'."""

    def __init__(self, padre, texto, comando, c, estilo="lleno", fuente=None):
        self.c, self.comando, self.habilitado, self.estilo = c, comando, True, estilo
        if estilo == "lleno":
            bg, fg, self.hover = c["lima"], c["boton_txt"], c["lima2"]
            borde = bg
        else:
            bg, fg, self.hover = c["fondo"], c["naranja"], c["tarjeta"]
            borde = c["naranja"]
        super().__init__(padre, text=texto, bg=bg, fg=fg, font=fuente or F(12, True),
                         cursor="hand2", highlightthickness=2, highlightbackground=borde)
        self._bg = bg
        self.bind("<Enter>", lambda e: self.habilitado and self.config(bg=self.hover))
        self.bind("<Leave>", lambda e: self.config(bg=self._bg))
        self.bind("<Button-1>", lambda e: self.habilitado and self.comando())

    def habilitar(self, valor):
        self.habilitado = valor
        self.config(cursor="hand2" if valor else "arrow",
                    fg=self.c["boton_txt"] if self.estilo == "lleno" and valor else
                    (self.c["naranja"] if valor else self.c["suave"]))


class BotonCirculo(tk.Canvas):
    def __init__(self, padre, texto, comando, c, tam=42, fuente=None):
        super().__init__(padre, width=tam, height=tam, bg=c["fondo"], highlightthickness=0, cursor="hand2")
        self.o = self.create_oval(2, 2, tam - 2, tam - 2, fill=c["tarjeta"], outline=c["lima"], width=2)
        self.create_text(tam / 2, tam / 2 - 1, text=texto, fill=c["texto"], font=fuente or F(15, True))
        self.bind("<Button-1>", lambda e: comando())
        self.bind("<Enter>", lambda e: self.itemconfig(self.o, fill=c["tarjeta2"]))
        self.bind("<Leave>", lambda e: self.itemconfig(self.o, fill=c["tarjeta"]))


class Interruptor(tk.Canvas):
    """Switch encendido/apagado. comando(valor) se llama al cambiar."""

    def __init__(self, padre, valor, comando, c):
        super().__init__(padre, width=52, height=28, bg=c["tarjeta"], highlightthickness=0, cursor="hand2")
        self.valor, self.comando, self.c = bool(valor), comando, c
        self.bind("<Button-1>", lambda e: self.alternar())
        self.dibujar()

    def dibujar(self):
        self.delete("all")
        rect_red(self, 2, 2, 50, 26, 12, fill="#4cc23a" if self.valor else "#566b5f", outline="")
        x = 38 if self.valor else 14
        self.create_oval(x - 10, 4, x + 10, 24, fill="#ffffff", outline="")

    def alternar(self):
        self.valor = not self.valor
        self.dibujar()
        self.comando(self.valor)


class Desplazable(tk.Frame):
    """Zona con scroll vertical (rueda del ratón) para el cuerpo de cada pantalla."""

    def __init__(self, padre, bg):
        super().__init__(padre, bg=bg)
        self.cv = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.cv.pack(fill="both", expand=True)
        self.interior = tk.Frame(self.cv, bg=bg)
        self._ventana = self.cv.create_window((0, 0), window=self.interior, anchor="nw")
        self.interior.bind("<Configure>", lambda e: self.cv.configure(scrollregion=self.cv.bbox("all")))
        self.cv.bind("<Configure>", lambda e: self.cv.itemconfigure(self._ventana, width=e.width))
        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.cv.bind_all(seq, self._rueda)

    def _rueda(self, e):
        try:
            donde = self.cv.winfo_containing(e.x_root, e.y_root)
            if donde is None or not str(donde).startswith(str(self)):
                return
            if self.interior.winfo_reqheight() <= self.cv.winfo_height():
                return
            sube = getattr(e, "num", 0) == 4 or e.delta > 0
            self.cv.yview_scroll(-2 if sube else 2, "units")
        except (tk.TclError, KeyError):
            pass

    def desligar(self):
        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            try:
                self.cv.unbind_all(seq)
            except tk.TclError:
                pass


def tarjeta(padre, c, **kw):
    return tk.Frame(padre, bg=c["tarjeta"], highlightthickness=1, highlightbackground=c["borde"], **kw)


def logo(padre, c, tam=48):
    cv = tk.Canvas(padre, width=tam, height=tam, bg=c["fondo"], highlightthickness=0)
    rect_red(cv, 2, 2, tam - 2, tam - 2, 10, fill="#3d9a2e", outline="#8cc63f", width=2)
    cv.create_line(6, tam - 10, tam - 8, 12, fill="#f7941d", width=4)
    cv.create_line(8, 14, tam - 6, tam - 16, fill="#f5d000", width=3)
    cv.create_oval(tam / 2 - 10, tam / 2 - 10, tam / 2 + 10, tam / 2 + 10, fill="#0b2a1c", outline="#ffffff", width=2)
    cv.create_text(tam / 2, tam / 2, text="♻", fill="#8cc63f", font=F(11, True))
    return cv


def marca(padre, c):
    f = tk.Frame(padre, bg=c["fondo"])
    fila = tk.Frame(f, bg=c["fondo"])
    fila.pack(anchor="w")
    tk.Label(fila, text="Pepe", font=F(22, True), bg=c["fondo"], fg=c["texto"]).pack(side="left")
    tk.Label(fila, text="Nator", font=F(22, True), bg=c["fondo"], fg=c["naranja"]).pack(side="left")
    tk.Label(f, text="Encuentra, recicla y gana más", font=F(9), bg=c["fondo"], fg=c["suave"]).pack(anchor="w")
    return f


def ola(padre, c, alto=70):
    """Adorno de ola verde/naranja de la parte baja."""
    cv = tk.Canvas(padre, height=alto, bg=c["fondo"], highlightthickness=0)

    def dibujar(_=None):
        w = cv.winfo_width()
        cv.delete("all")
        if w < 20:
            return
        cv.create_polygon(0, alto, 0, alto * .45, w * .25, alto * .15, w * .55, alto * .6, w * .8, alto * .5,
                          w, alto * .55, w, alto, smooth=True, fill="#2f8f2f", outline="")
        cv.create_polygon(w * .35, alto, w * .6, alto * .62, w * .85, alto * .45, w, alto * .5, w, alto,
                          smooth=True, fill=c["naranja"], outline="")
        for dx, s in ((w * .86, 1.0), (w * .93, 1.3)):
            cv.create_oval(dx - 9 * s, alto * .1, dx + 9 * s, alto * .5, fill="#4cae3b", outline="")
    cv.bind("<Configure>", dibujar)
    return cv


# -------------------------------------------------------------- mapa común
def fondo_mapa(cv, w, h, c, seed=1):
    rnd = random.Random(seed)
    cv.create_rectangle(0, 0, w, h, fill=c["mapa"], outline="")
    for k in range(-3, 9):
        x = k * w / 5 + rnd.randint(-10, 10)
        cv.create_line(x, 0, x + h * 0.45, h, fill=c["calle"], width=rnd.choice((5, 8, 10)))
    for k in range(-2, 8):
        y = k * h / 4 + rnd.randint(-8, 8)
        cv.create_line(0, y, w, y - w * 0.35, fill=c["calle"], width=rnd.choice((5, 8)))


def pin(cv, x, y, color, tag, icono="♻", r=17):
    cv.create_oval(x - r * .7, y + r * .8, x + r * .7, y + r * 1.1, fill="#06140d", outline="", tags=tag)
    cv.create_polygon(x - r * .8, y - r * .5, x + r * .8, y - r * .5, x, y + r, fill=color, outline="", tags=tag)
    cv.create_oval(x - r, y - 2 * r, x + r, y, fill=color, outline="#ffffff", width=2, tags=tag)
    cv.create_text(x, y - r, text=icono, fill="#ffffff", font=F(int(r * .8), True), tags=tag)


def punto_usuario(cv, x, y, tag="usuario", radio_halo=26):
    cv.create_oval(x - radio_halo, y - radio_halo, x + radio_halo, y + radio_halo,
                   fill="#1f5a7a", outline="", stipple="gray50", tags=tag)
    cv.create_oval(x - 11, y - 11, x + 11, y + 11, fill="#2f80ed", outline="#ffffff", width=3, tags=tag)


# ----------------------------------------------------------------- ventanas
def ventana(app, titulo, ancho=390, alto=560):
    c = paleta(app)
    v = tk.Toplevel(app)
    v.title(titulo)
    v.configure(bg=c["fondo"])
    v.geometry(f"{ancho}x{alto}")
    v.transient(app)
    try:
        v.grab_set()
    except tk.TclError:
        pass
    tk.Label(v, text=titulo, font=F(16, True), bg=c["fondo"], fg=c["texto"]).pack(anchor="w", padx=18, pady=(16, 8))
    return v, c


def pie_cerrar(v, c, texto="Cerrar"):
    Boton(v, texto, v.destroy, c, "borde").pack(side="bottom", fill="x", padx=18, pady=14, ipady=5)


# -------------------------------------------------------------- menú inferior
NAV = [("principal", "🏠", "Inicio"), ("mapa", "📍", "Mapa"),
       ("logros", "🏆", "Logros"), ("configuracion", "⚙", "Configuración")]


def nav_inferior(padre, app, activo, c):
    barra = tk.Frame(padre, bg=c["tarjeta"], highlightthickness=1, highlightbackground=c["borde"])
    for clave, icono, texto in NAV:
        es = clave == activo
        col = c["lima"] if es else c["suave"]
        celda = tk.Frame(barra, bg=c["tarjeta"])
        celda.pack(side="left", expand=True, fill="x")
        tk.Label(celda, text=icono, font=("Segoe UI Emoji", 17), bg=c["tarjeta"], fg=col).pack(pady=(8, 0))
        tk.Label(celda, text=texto, font=F(9, es), bg=c["tarjeta"], fg=col).pack()
        tk.Frame(celda, bg=c["lima"] if es else c["tarjeta"], height=3).pack(fill="x", padx=14, pady=(4, 6))
        if not es:
            clic(celda, lambda k=clave: app.mostrar(k))
    return barra


class PantallaBase(tk.Frame):
    """Estructura común: cuerpo con scroll + menú inferior."""
    activo = "principal"

    def __init__(self, app):
        c = paleta(app)
        super().__init__(app, bg=c["fondo"])
        self.app, self.c, self.st = app, c, cargar(app)
        self.nav = nav_inferior(self, app, self.activo, c)
        self.nav.pack(side="bottom", fill="x")
        self.cuerpo = Desplazable(self, c["fondo"])
        self.cuerpo.pack(fill="both", expand=True)
        self.body = self.cuerpo.interior

    def cabecera(self, atras=None):
        c = self.c
        f = tk.Frame(self.body, bg=c["fondo"])
        f.pack(fill="x", padx=16, pady=(14, 6))
        BotonCirculo(f, "👤", lambda: self.app.mostrar("perfil"), c, fuente=("Segoe UI Emoji", 14)).pack(side="right")
        if atras:
            BotonCirculo(f, "‹", lambda: self.app.mostrar(atras), c, fuente=F(20, True)).pack(side="left", padx=(0, 10))
        logo(f, c).pack(side="left", padx=(0, 10))
        marca(f, c).pack(side="left")

    def titulo(self, icono, texto, sub):
        c = self.c
        f = tk.Frame(self.body, bg=c["fondo"])
        f.pack(fill="x", padx=16, pady=(4, 10))
        tk.Label(f, text=icono, font=("Segoe UI Emoji", 26), bg=c["fondo"], fg=c["lima"]).pack(side="left", padx=(4, 12))
        t = tk.Frame(f, bg=c["fondo"])
        t.pack(side="left")
        tk.Label(t, text=texto, font=F(22, True), bg=c["fondo"], fg=c["texto"]).pack(anchor="w")
        tk.Label(t, text=sub, font=F(10), bg=c["fondo"], fg=c["suave"]).pack(anchor="w")

    def destroy(self):
        try:
            self.cuerpo.desligar()
        except Exception:
            pass
        super().destroy()


# ======================================================== PANTALLA PRINCIPAL
class PantallaPrincipal(PantallaBase):
    activo = "principal"

    def __init__(self, app):
        super().__init__(app)
        c, b, st = self.c, self.body, self.st
        self.cabecera()

        # --- selector de ubicación
        ub = tk.Frame(b, bg=c["tarjeta"], highlightthickness=1, highlightbackground=c["borde"])
        ub.pack(fill="x", padx=16, pady=(6, 10))
        tk.Label(ub, text="📍", font=("Segoe UI Emoji", 13), bg=c["tarjeta"], fg=c["lima"]).pack(side="left", padx=(12, 6), pady=10)
        self.l_ub = tk.Label(ub, font=F(11), bg=c["tarjeta"], fg=c["texto"], anchor="w")
        self.l_ub.pack(side="left", fill="x", expand=True)
        tk.Label(ub, text="⌄", font=F(14, True), bg=c["tarjeta"], fg=c["lima"]).pack(side="right", padx=12)
        clic(ub, self.menu_ubicacion)
        self.caja_ub = ub
        self.actualizar_ubicacion()

        # --- mapa
        self.cv = tk.Canvas(b, height=290, bg=c["mapa"], highlightthickness=1, highlightbackground=c["borde"])
        self.cv.pack(fill="x", padx=16)
        self.cv.bind("<Configure>", lambda e: self.dibujar_mapa())

        # --- mejor centro
        centro, mat, pr = mejor_oferta(app)
        t = tarjeta(b, c)
        t.pack(fill="x", padx=16, pady=12)
        sup = tk.Frame(t, bg=c["tarjeta"])
        sup.pack(fill="x", padx=14, pady=(12, 4))
        tk.Label(sup, text="🏆", font=("Segoe UI Emoji", 28), bg=c["tarjeta"], fg=c["naranja"]).pack(side="left", padx=(0, 12))
        tx = tk.Frame(sup, bg=c["tarjeta"])
        tx.pack(side="left")
        fila = tk.Frame(tx, bg=c["tarjeta"])
        fila.pack(anchor="w")
        tk.Label(fila, text="Centro ", font=F(15, True), bg=c["tarjeta"], fg=c["texto"]).pack(side="left")
        tk.Label(fila, text=centro["nombre"], font=F(15, True), bg=c["tarjeta"], fg=c["naranja"]).pack(side="left")
        tk.Label(tx, text="El mejor precio para tus materiales", font=F(10), bg=c["tarjeta"], fg=c["suave"]).pack(anchor="w")
        inf = tk.Frame(t, bg=c["tarjeta"])
        inf.pack(fill="x", padx=14, pady=(6, 12))
        tk.Label(inf, text="🪙", font=("Segoe UI Emoji", 18), bg=c["tarjeta"], fg=c["naranja"]).grid(row=0, column=0, rowspan=2, padx=(0, 6))
        tk.Label(inf, text=f"${pr:.2f}/kg", font=F(13, True), bg=c["tarjeta"], fg=c["texto"]).grid(row=0, column=1, sticky="w")
        tk.Label(inf, text=MATERIALES[mat]["etiqueta"], font=F(9), bg=c["tarjeta"], fg=c["suave"]).grid(row=1, column=1, sticky="w")
        tk.Label(inf, text="🕒", font=("Segoe UI Emoji", 16), bg=c["tarjeta"], fg=c["naranja"]).grid(row=0, column=2, rowspan=2, padx=(14, 6))
        tk.Label(inf, text=f"{centro['min']} min", font=F(12, True), bg=c["tarjeta"], fg=c["texto"]).grid(row=0, column=3, sticky="w")
        tk.Label(inf, text=f"({centro['km']} km)", font=F(9), bg=c["tarjeta"], fg=c["suave"]).grid(row=1, column=3, sticky="w")
        inf.columnconfigure(4, weight=1)
        Boton(inf, "➤  Ver ruta", lambda: self.ir_ruta([mat]), c).grid(row=0, column=5, rowspan=2, padx=(14, 0), ipadx=10, ipady=6)

        # --- acciones rápidas
        enc = tk.Frame(b, bg=c["fondo"])
        enc.pack(fill="x", padx=16, pady=(6, 6))
        tk.Label(enc, text="🍃", font=("Segoe UI Emoji", 14), bg=c["fondo"], fg=c["lima"]).pack(side="left")
        tk.Label(enc, text=" Acciones rápidas", font=F(13, True), bg=c["fondo"], fg=c["texto"]).pack(side="left")
        ver = tk.Label(enc, text="Ver todas ›", font=F(10, True), bg=c["fondo"], fg=c["lima"], cursor="hand2")
        ver.pack(side="right")
        ver.bind("<Button-1>", lambda e: self.ver_todas())

        self.acciones = [("♻", "Materiales aceptados", self.materiales_aceptados),
                         ("📈", "Precios en tiempo real", self.precios_tiempo_real),
                         ("📍", "Centros cercanos", self.centros_cercanos),
                         ("📷", "Identificar material", self.identificar)]
        rej = tk.Frame(b, bg=c["fondo"])
        rej.pack(fill="x", padx=16)
        for i, (ico, txt, fn) in enumerate(self.acciones):
            rej.columnconfigure(i, weight=1, uniform="acc")
            t = tarjeta(rej, c)
            t.grid(row=0, column=i, sticky="nsew", padx=3)
            tk.Label(t, text=ico, font=("Segoe UI Emoji", 20), bg=c["tarjeta"], fg=c["naranja"] if i in (1, 3) else c["lima"]).pack(pady=(10, 2))
            tk.Label(t, text=txt, font=F(9), bg=c["tarjeta"], fg=c["texto"], wraplength=70, justify="center").pack(padx=4, pady=(0, 10))
            clic(t, fn)

        # --- banner
        self.banner = tk.Canvas(b, height=96, bg=c["fondo"], highlightthickness=0, cursor="hand2")
        self.banner.pack(fill="x", padx=16, pady=14)
        self.banner.bind("<Configure>", lambda e: self.dibujar_banner())
        self.banner.bind("<Button-1>", lambda e: messagebox.showinfo("Consejo para reciclar", random.choice(CONSEJOS), parent=app))

    # ---- ubicación
    def actualizar_ubicacion(self):
        if not self.st["ajustes"]["ubic"]:
            self.l_ub.config(text="Ubicación desactivada")
        else:
            self.l_ub.config(text=self.st["ubicacion"])

    def menu_ubicacion(self):
        if not self.st["ajustes"]["ubic"]:
            if messagebox.askyesno("Ubicación desactivada", "Activa la ubicación en Configuración para usar esta función.\n¿Ir a Configuración?", parent=self.app):
                self.app.mostrar("configuracion")
            return
        m = tk.Menu(self.app, tearoff=0)
        for u in UBICACIONES:
            m.add_command(label=u, command=lambda u=u: self.fijar_ubicacion(u))
        m.add_separator()
        m.add_command(label="Escribir otra…", command=self.otra_ubicacion)
        m.tk_popup(self.caja_ub.winfo_rootx(), self.caja_ub.winfo_rooty() + self.caja_ub.winfo_height())

    def fijar_ubicacion(self, u):
        self.st["ubicacion"] = u
        guardar(self.app)
        self.actualizar_ubicacion()

    def otra_ubicacion(self):
        t = simpledialog.askstring("Ubicación", "Escribe colonia, calle o ciudad:", parent=self.app)
        if t and t.strip():
            self.fijar_ubicacion(t.strip()[:60])

    # ---- mapa
    def dibujar_mapa(self):
        cv, c, w, h = self.cv, self.c, self.cv.winfo_width(), self.cv.winfo_height()
        if w < 60:
            return
        cv.delete("all")
        fondo_mapa(cv, w, h, c, seed=7)
        ux, uy = .47 * w, .55 * h
        mejor = mejor_oferta(self.app)[0]
        ruta = [ux, uy, .56 * w, .44 * h, .66 * w, .44 * h, .72 * w, .30 * h, mejor["pos"][0] * w, mejor["pos"][1] * h]
        cv.create_line(*ruta, fill=c["naranja"], width=4, smooth=True)
        for i, cen in enumerate(CENTROS):
            es = cen is mejor
            tag = f"centro{i}"
            pin(cv, cen["pos"][0] * w, cen["pos"][1] * h, c["naranja"] if es else "#2e9e4f", tag)
            cv.tag_bind(tag, "<Button-1>", lambda e, cen=cen: self.info_centro(cen))
            cv.tag_bind(tag, "<Enter>", lambda e: cv.config(cursor="hand2"))
            cv.tag_bind(tag, "<Leave>", lambda e: cv.config(cursor=""))
        if self.st["ajustes"]["ubic"]:
            punto_usuario(cv, ux, uy)
        # tarjeta "Mejor precio"
        _, mat, pr = mejor_oferta(self.app)
        rect_red(cv, 12, 12, 190, 84, 12, fill="#0b1a12", outline=c["borde"], tags="mejor")
        cv.create_text(26, 26, text="🏆", anchor="w", font=("Segoe UI Emoji", 14), fill=c["naranja"], tags="mejor")
        cv.create_text(52, 26, text="Mejor precio", anchor="w", font=F(9), fill="#ffffff", tags="mejor")
        cv.create_text(26, 52, text=f"${pr:.2f}/kg  ›", anchor="w", font=F(14, True), fill=c["naranja"], tags="mejor")
        cv.create_text(26, 72, text=MATERIALES[mat]["etiqueta"], anchor="w", font=F(9), fill="#ffffff", tags="mejor")
        cv.tag_bind("mejor", "<Button-1>", lambda e: self.precios_tiempo_real())
        # botón centrar
        rect_red(cv, w - 58, h - 58, w - 12, h - 12, 10, fill="#0b1a12", outline=c["borde"], tags="centrar")
        cv.create_text(w - 35, h - 35, text="➤", fill="#ffffff", font=F(15, True), tags="centrar")
        cv.tag_bind("centrar", "<Button-1>", lambda e: self.centrar(ux, uy))

    def centrar(self, x, y):
        if not self.st["ajustes"]["ubic"]:
            self.menu_ubicacion()
            return
        for i, r in enumerate((30, 44, 58)):                       # pulso sobre tu ubicación
            self.after(i * 120, lambda r=r: self.cv.create_oval(x - r, y - r, x + r, y + r, outline="#2f80ed", width=2, tags="pulso"))
        self.after(600, lambda: self.cv.delete("pulso"))

    def info_centro(self, cen):
        lineas = "\n".join(f"• {MATERIALES[m]['etiqueta']}: ${precio(self.app, m) * cen['factor']:.2f}/kg" for m in MATERIALES)
        if messagebox.askyesno(f"Centro {cen['nombre']}", f"A {cen['km']} km (≈ {cen['min']} min)\n\n{lineas}\n\n¿Planear ruta hacia este centro?", parent=self.app):
            self.ir_ruta(["Aluminio", "PET"])

    def dibujar_banner(self):
        cv, c, w = self.banner, self.c, self.banner.winfo_width()
        if w < 60:
            return
        cv.delete("all")
        rect_red(cv, 1, 1, w - 1, 95, 16, fill="#1f6a2a", outline=c["lima"], width=2)
        cv.create_text(52, 48, text="♻", fill="#a6e22e", font=("Segoe UI", 44, "bold"))
        cv.create_text(105, 30, text="Recicla hoy,", anchor="w", fill="#ffffff", font=F(13, True))
        cv.create_text(105, 52, text="construyamos un", anchor="w", fill="#ffffff", font=F(13, True))
        cv.create_text(105, 74, text="México más limpio", anchor="w", fill=c["naranja"], font=F(13, True))
        cv.create_polygon(w * .55, 95, w * .75, 70, w - 2, 62, w - 2, 94, smooth=True, fill=c["naranja"], outline="")
        for x, s in ((w * .82, 1.0), (w * .9, 1.4)):
            cv.create_oval(x - 10 * s, 20, x + 10 * s, 60, fill="#4cae3b", outline="")

    # ---- navegación
    def ir_ruta(self, materiales):
        self.app.sel_materiales = list(materiales)
        self.app.mostrar("mapa")

    # ---- acciones rápidas
    def ver_todas(self):
        v, c = ventana(self.app, "Acciones rápidas", alto=430)
        extra = self.acciones + [("🏆", "Mi progreso", lambda: self.app.mostrar("logros")),
                                 ("⚙", "Configuración", lambda: self.app.mostrar("configuracion"))]
        for ico, txt, fn in extra:
            f = tarjeta(v, c)
            f.pack(fill="x", padx=18, pady=4)
            tk.Label(f, text=ico, font=("Segoe UI Emoji", 16), bg=c["tarjeta"], fg=c["lima"], width=3).pack(side="left", pady=8)
            tk.Label(f, text=txt, font=F(12), bg=c["tarjeta"], fg=c["texto"]).pack(side="left")
            tk.Label(f, text="›", font=F(16, True), bg=c["tarjeta"], fg=c["lima"]).pack(side="right", padx=12)
            clic(f, lambda fn=fn: (v.destroy(), fn()))
        pie_cerrar(v, c)

    def materiales_aceptados(self):
        v, c = ventana(self.app, "Materiales aceptados", alto=560)
        for m, d in MATERIALES.items():
            f = tarjeta(v, c)
            f.pack(fill="x", padx=18, pady=4)
            tk.Label(f, text=d["icono"], font=("Segoe UI Emoji", 20), bg=c["tarjeta"], fg=d["color"]).pack(side="left", padx=10, pady=8)
            t = tk.Frame(f, bg=c["tarjeta"])
            t.pack(side="left", fill="x", expand=True)
            tk.Label(t, text=f"{d['etiqueta']}  ·  ${precio(self.app, m):.2f}/kg", font=F(11, True), bg=c["tarjeta"], fg=c["texto"], anchor="w").pack(fill="x")
            tk.Label(t, text=d["ej"], font=F(9), bg=c["tarjeta"], fg=c["suave"], wraplength=200, justify="left", anchor="w").pack(fill="x")
            Boton(f, "Ruta", lambda m=m: (v.destroy(), self.ir_ruta([m])), c, fuente=F(9, True)).pack(side="right", padx=8, ipadx=6, ipady=2)
        pie_cerrar(v, c)

    def precios_tiempo_real(self):
        v, c = ventana(self.app, "Precios en tiempo real", alto=500)
        tk.Label(v, text="Precios de referencia por kg (simulados en esta versión).", font=F(9), bg=c["fondo"], fg=c["suave"]).pack(anchor="w", padx=18)
        filas = {}
        for m in MATERIALES:
            f = tarjeta(v, c)
            f.pack(fill="x", padx=18, pady=4)
            tk.Label(f, text=MATERIALES[m]["icono"] + "  " + MATERIALES[m]["etiqueta"], font=F(11), bg=c["tarjeta"], fg=c["texto"]).pack(side="left", padx=10, pady=10)
            lp = tk.Label(f, font=F(12, True), bg=c["tarjeta"], fg=c["naranja"])
            lp.pack(side="right", padx=12)
            filas[m] = lp
        hora = tk.Label(v, font=F(9), bg=c["fondo"], fg=c["suave"])
        hora.pack(anchor="w", padx=18, pady=6)

        def pintar():
            for m, lb in filas.items():
                lb.config(text=f"${precio(self.app, m):.2f}")
            hora.config(text="Actualizado: " + datetime.datetime.now().strftime("%H:%M:%S"))

        def actualizar():
            self.app._precios = {m: round(MATERIALES[m]["precio"] * random.uniform(0.95, 1.05), 2) for m in MATERIALES}
            pintar()
            self.dibujar_mapa()
        pintar()
        Boton(v, "🔄  Actualizar precios", actualizar, c).pack(fill="x", padx=18, pady=4, ipady=5)
        pie_cerrar(v, c)

    def centros_cercanos(self):
        v, c = ventana(self.app, "Centros cercanos", alto=430)
        for cen in sorted(CENTROS, key=lambda x: x["km"]):
            f = tarjeta(v, c)
            f.pack(fill="x", padx=18, pady=5)
            t = tk.Frame(f, bg=c["tarjeta"])
            t.pack(side="left", padx=12, pady=10, fill="x", expand=True)
            tk.Label(t, text=cen["nombre"], font=F(12, True), bg=c["tarjeta"], fg=c["texto"], anchor="w").pack(fill="x")
            tk.Label(t, text=f"{cen['km']} km · {cen['min']} min · Aluminio ${precio(self.app, 'Aluminio') * cen['factor']:.2f}/kg",
                     font=F(9), bg=c["tarjeta"], fg=c["suave"], anchor="w").pack(fill="x")
            Boton(f, "Ver ruta", lambda: (v.destroy(), self.ir_ruta(["Aluminio", "PET"])), c, fuente=F(9, True)).pack(side="right", padx=10, ipadx=6, ipady=3)
        pie_cerrar(v, c)

    def identificar(self):
        ruta = filedialog.askopenfilename(parent=self.app, title="Foto del material",
                                          filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.gif *.bmp"), ("Todos", "*.*")])
        if not ruta:
            return
        nombre = os.path.basename(ruta).lower()
        claves = {"Aluminio": ("lata", "alumin"), "PET": ("botella", "pet", "plast"), "Cartón": ("carton", "cartón", "caja", "papel"),
                  "Vidrio": ("vidrio", "frasco", "cristal"), "Chatarra": ("fierro", "chatarra", "metal")}
        sugerido = next((m for m, ks in claves.items() if any(k in nombre for k in ks)), "Aluminio")
        v, c = ventana(self.app, "Identificar material", alto=560)
        if Image is not None:
            try:
                img = ImageOps.fit(Image.open(ruta).convert("RGB"), (200, 150))
                self._foto = ImageTk.PhotoImage(img)
                tk.Label(v, image=self._foto, bg=c["fondo"]).pack(pady=4)
            except Exception:
                pass
        tk.Label(v, text="Esta versión no tiene reconocimiento por IA; confirma el material:",
                 font=F(9), bg=c["fondo"], fg=c["suave"], wraplength=340, justify="left").pack(anchor="w", padx=18)
        var = tk.StringVar(value=sugerido)
        for m, d in MATERIALES.items():
            tk.Radiobutton(v, text=f"{d['icono']}  {d['etiqueta']}", variable=var, value=m, font=F(11), bg=c["fondo"], fg=c["texto"],
                           selectcolor=c["tarjeta2"], activebackground=c["fondo"], activeforeground=c["texto"], anchor="w").pack(fill="x", padx=24, pady=2)

        def ver():
            m = var.get()
            v.destroy()
            if messagebox.askyesno(MATERIALES[m]["etiqueta"], f"Precio de referencia: ${precio(self.app, m):.2f}/kg\nSe acepta: {MATERIALES[m]['ej']}\n\n¿Planear ruta con este material?", parent=self.app):
                self.ir_ruta([m])
        Boton(v, "Ver precio y ruta", ver, c).pack(fill="x", padx=18, pady=10, ipady=5)
        pie_cerrar(v, c, "Cancelar")
