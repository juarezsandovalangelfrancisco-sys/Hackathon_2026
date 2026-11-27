"""PepeNator - archivo principal (pantalla de bienvenida y navegación).
Ejecutar:  python main.py
Requiere en la misma carpeta: login.py, registro.py, principal.py, mapa.py,
logros.py, configuracion.py y perfil.py."""
import tkinter as tk
from tkinter import ttk, messagebox
import json, os, hashlib, secrets

from login import PantallaLogin
from registro import PantallaRegistro
from principal import PantallaPrincipal
from mapa import PantallaMapa
from logros import PantallaLogros
from configuracion import PantallaConfiguracion
from perfil import PantallaPerfil

RUTA_USUARIOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "usuarios.json")
FONDO, LIMA, NARANJA, GRIS, BLANCO = "#0b2a1c", "#8cc63f", "#f7941d", "#c9d8cf", "#ffffff"

TEXTOS = {
    "es": {"pregunta": "¿Ya tienes tu cuenta en PepeNator?", "login": "Inicia sesión", "o": "o",
           "hint": "Crea una cuenta para acceder\na las mejores rutas y precios", "crear": "Crear tu cuenta",
           "ayuda": "¿Necesitas ayuda? ›", "t1": "Encuentra, recicla y", "t2": "gana más",
           "ayuda_msg": "Si ya tienes cuenta, inicia sesión con tu correo Gmail.\nSi no, crea una cuenta nueva.",
           "hola": "Hola,", "sub": "Esta es tu página principal.", "r1": "Rutas cercanas", "r2": "Mis puntos",
           "r3": "Mejores precios", "salir": "Cerrar sesión"},
    "en": {"pregunta": "Do you already have a PepeNator account?", "login": "Log in", "o": "or",
           "hint": "Create an account to access\nthe best routes and prices", "crear": "Create your account",
           "ayuda": "Need help? ›", "t1": "Find, recycle and", "t2": "earn more",
           "ayuda_msg": "If you already have an account, log in with your Gmail address.\nIf not, create a new account.",
           "hola": "Hello,", "sub": "This is your home page.", "r1": "Nearby routes", "r2": "My points",
           "r3": "Best prices", "salir": "Log out"},
    "fr": {"pregunta": "Tu as déjà un compte PepeNator ?", "login": "Se connecter", "o": "ou",
           "hint": "Crée un compte pour accéder\naux meilleurs itinéraires et prix", "crear": "Créer ton compte",
           "ayuda": "Besoin d'aide ? ›", "t1": "Trouve, recycle et", "t2": "gagne plus",
           "ayuda_msg": "Si tu as déjà un compte, connecte-toi avec ton adresse Gmail.\nSinon, crée un nouveau compte.",
           "hola": "Bonjour,", "sub": "Voici ta page principale.", "r1": "Itinéraires proches", "r2": "Mes points",
           "r3": "Meilleurs prix", "salir": "Se déconnecter"},
}


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PepeNator")
        self.geometry("400x720")
        self.resizable(False, False)
        self.configure(bg=FONDO)
        self.lang = "es"
        self.usuario = None
        self.pantalla = None
        self.mostrar("inicio")

    # ---------- navegación ----------
    def mostrar(self, nombre):
        if self.pantalla is not None:
            self.pantalla.destroy()
        clases = {"inicio": PantallaInicio, "login": PantallaLogin,
                  "registro": PantallaRegistro, "principal": PantallaPrincipal,
                  "mapa": PantallaMapa, "logros": PantallaLogros,
                  "configuracion": PantallaConfiguracion, "perfil": PantallaPerfil}
        self.pantalla = clases[nombre](self)
        self.pantalla.pack(fill="both", expand=True)

    # ---------- idioma ----------
    def cambiar_idioma(self, codigo):
        self.lang = codigo.lower()
        self.pantalla.refrescar()

    def selector_idioma(self, padre):
        caja = ttk.Combobox(padre, values=["ES", "EN", "FR"], width=4, state="readonly")
        caja.set(self.lang.upper())
        caja.bind("<<ComboboxSelected>>", lambda e: self.cambiar_idioma(caja.get()))
        return caja

    def aplicar(self, items, textos):
        """items = [(widget, clave)] -> pone el texto en el idioma actual."""
        for w, clave in items:
            w.config(text=textos[self.lang][clave])

    # ---------- botón reutilizable ----------
    def boton(self, padre, texto, comando, relleno=True):
        b = tk.Label(padre, text=texto, font=("Segoe UI", 13, "bold"), cursor="hand2", pady=12,
                     bg=LIMA if relleno else FONDO, fg=FONDO if relleno else LIMA,
                     highlightthickness=2, highlightbackground=LIMA)
        b.bind("<Button-1>", lambda e: comando())
        return b

    # ---------- usuarios (guardados en usuarios.json) ----------
    def _cargar(self):
        try:
            with open(RUTA_USUARIOS, encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    @staticmethod
    def _hash(clave, sal):
        return hashlib.pbkdf2_hmac("sha256", clave.encode(), bytes.fromhex(sal), 100_000).hex()

    def crear_usuario(self, correo, clave):
        usuarios = self._cargar()
        if correo in usuarios:
            return False
        sal = secrets.token_hex(16)
        usuarios[correo] = {"sal": sal, "hash": self._hash(clave, sal)}
        with open(RUTA_USUARIOS, "w", encoding="utf-8") as f:
            json.dump(usuarios, f, indent=2)
        return True

    def verificar(self, correo, clave):
        datos = self._cargar().get(correo)
        return bool(datos) and secrets.compare_digest(datos["hash"], self._hash(clave, datos["sal"]))


class PantallaInicio(tk.Frame):
    def __init__(self, app):
        super().__init__(app, bg=FONDO)
        self.app, self.items = app, []

        top = tk.Frame(self, bg=FONDO)
        top.pack(fill="x", padx=20, pady=(16, 0))
        app.selector_idioma(top).pack(side="right")

        logo = tk.Canvas(self, width=96, height=96, bg=FONDO, highlightthickness=0)
        logo.pack(pady=(6, 0))
        logo.create_rectangle(4, 4, 92, 92, fill="#4a9e3a", outline="")
        logo.create_line(4, 60, 40, 40, 60, 60, 92, 30, fill="#f7c948", width=4)
        logo.create_line(30, 4, 45, 92, fill="#f7c948", width=4)
        logo.create_oval(28, 26, 68, 66, fill=FONDO, outline="")
        logo.create_arc(34, 32, 62, 60, start=30, extent=270, style="arc", outline=LIMA, width=4)

        titulo = tk.Frame(self, bg=FONDO)
        titulo.pack(pady=(8, 0))
        tk.Label(titulo, text="Pepe", font=("Segoe UI", 32, "bold"), bg=FONDO, fg=BLANCO).pack(side="left")
        tk.Label(titulo, text="Nator", font=("Segoe UI", 32, "bold"), bg=FONDO, fg=NARANJA).pack(side="left")

        eslogan = tk.Frame(self, bg=FONDO)
        eslogan.pack()
        l1 = tk.Label(eslogan, font=("Segoe UI", 12), bg=FONDO, fg=BLANCO)
        l1.pack(side="left")
        l2 = tk.Label(eslogan, font=("Segoe UI", 12, "underline"), bg=FONDO, fg=LIMA)
        l2.pack(side="left", padx=(4, 0))
        self.items += [(l1, "t1"), (l2, "t2")]

        cuerpo = tk.Frame(self, bg=FONDO)
        cuerpo.pack(fill="x", padx=24, pady=(36, 0))
        pregunta = tk.Label(cuerpo, font=("Segoe UI", 14, "bold"), bg=FONDO, fg=BLANCO, wraplength=340)
        pregunta.pack(pady=(0, 16))
        b_login = app.boton(cuerpo, "", lambda: app.mostrar("login"))
        b_login.pack(fill="x")
        o = tk.Label(cuerpo, font=("Segoe UI", 11), bg=FONDO, fg=GRIS)
        o.pack(pady=14)
        hint = tk.Label(cuerpo, font=("Segoe UI", 11), bg=FONDO, fg=GRIS, justify="center")
        hint.pack(pady=(0, 14))
        b_crear = app.boton(cuerpo, "", lambda: app.mostrar("registro"), relleno=False)
        b_crear.pack(fill="x")

        ayuda = tk.Label(self, font=("Segoe UI", 10), bg=FONDO, fg=GRIS, cursor="hand2")
        ayuda.pack(side="bottom", pady=14)
        ayuda.bind("<Button-1>", lambda e: messagebox.showinfo("PepeNator", TEXTOS[app.lang]["ayuda_msg"]))

        self.items += [(pregunta, "pregunta"), (b_login, "login"), (o, "o"),
                       (hint, "hint"), (b_crear, "crear"), (ayuda, "ayuda")]
        self.refrescar()

    def refrescar(self):
        self.app.aplicar(self.items, TEXTOS)


if __name__ == "__main__":
    App().mainloop()
