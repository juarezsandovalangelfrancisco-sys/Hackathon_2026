"""PepeNator - pantalla de inicio de sesión (la abre main.py)."""
import tkinter as tk

FONDO, LIMA, NARANJA, GRIS, BLANCO = "#0b2a1c", "#8cc63f", "#f7941d", "#c9d8cf", "#ffffff"

TEXTOS = {
    "es": {"sub": "Inicia sesión para continuar", "usuario": "Usuario (correo Gmail)", "clave": "Contraseña",
           "entrar": "Entrar", "sin": "¿No tienes cuenta? Crear tu cuenta",
           "vacio": "Escribe tu usuario y tu contraseña.",
           "mal": "Usuario o contraseña incorrectos.\nRevisa los datos e intenta de nuevo."},
    "en": {"sub": "Log in to continue", "usuario": "Username (Gmail address)", "clave": "Password",
           "entrar": "Enter", "sin": "Don't have an account? Create one",
           "vacio": "Enter your username and password.",
           "mal": "Incorrect username or password.\nCheck your details and try again."},
    "fr": {"sub": "Connecte-toi pour continuer", "usuario": "Utilisateur (adresse Gmail)", "clave": "Mot de passe",
           "entrar": "Entrer", "sin": "Pas de compte ? Créer ton compte",
           "vacio": "Saisis ton utilisateur et ton mot de passe.",
           "mal": "Utilisateur ou mot de passe incorrect.\nVérifie tes données et réessaie."},
}


class PantallaLogin(tk.Frame):
    def __init__(self, app):
        super().__init__(app, bg=FONDO)
        self.app, self.items, self.error = app, [], None

        top = tk.Frame(self, bg=FONDO)
        top.pack(fill="x", padx=20, pady=(16, 0))
        atras = tk.Label(top, text="‹", font=("Segoe UI", 20), bg=FONDO, fg=BLANCO, cursor="hand2")
        atras.pack(side="left")
        atras.bind("<Button-1>", lambda e: app.mostrar("inicio"))
        app.selector_idioma(top).pack(side="right")

        titulo = tk.Frame(self, bg=FONDO)
        titulo.pack(anchor="w", padx=24, pady=(30, 0))
        tk.Label(titulo, text="Pepe", font=("Segoe UI", 28, "bold"), bg=FONDO, fg=BLANCO).pack(side="left")
        tk.Label(titulo, text="Nator", font=("Segoe UI", 28, "bold"), bg=FONDO, fg=NARANJA).pack(side="left")
        sub = tk.Label(self, font=("Segoe UI", 11), bg=FONDO, fg=GRIS)
        sub.pack(anchor="w", padx=24, pady=(0, 20))

        form = tk.Frame(self, bg=FONDO)
        form.pack(fill="x", padx=24)
        l_user = tk.Label(form, font=("Segoe UI", 11, "bold"), bg=FONDO, fg=BLANCO, anchor="w")
        l_user.pack(fill="x", pady=(8, 4))
        self.e_user = self._entrada(form)
        l_clave = tk.Label(form, font=("Segoe UI", 11, "bold"), bg=FONDO, fg=BLANCO, anchor="w")
        l_clave.pack(fill="x", pady=(14, 4))
        self.e_clave = self._entrada(form, oculto=True)

        self.msg = tk.Label(form, font=("Segoe UI", 10), bg=FONDO, fg="#ff8a80", justify="left", anchor="w")
        self.msg.pack(fill="x", pady=(12, 0))

        entrar = app.boton(form, "", self.entrar)
        entrar.pack(fill="x", pady=(14, 0))
        sin = tk.Label(self, font=("Segoe UI", 10, "underline"), bg=FONDO, fg=LIMA, cursor="hand2")
        sin.pack(pady=18)
        sin.bind("<Button-1>", lambda e: app.mostrar("registro"))

        self.items += [(sub, "sub"), (l_user, "usuario"), (l_clave, "clave"), (entrar, "entrar"), (sin, "sin")]
        app.bind("<Return>", lambda e: self.entrar())
        self.e_user.focus_set()
        self.refrescar()

    def _entrada(self, padre, oculto=False):
        e = tk.Entry(padre, font=("Segoe UI", 12), bg="#14392a", fg=BLANCO, insertbackground=BLANCO,
                     relief="flat", highlightthickness=1, highlightbackground="#4d6b5b",
                     highlightcolor=LIMA, show="•" if oculto else "")
        e.pack(fill="x", ipady=8)
        return e

    def entrar(self):
        usuario = self.e_user.get().strip().lower()
        clave = self.e_clave.get()
        if not usuario or not clave:
            self.error = "vacio"
        elif self.app.verificar(usuario, clave):
            self.app.unbind("<Return>")
            self.app.usuario = usuario
            self.app.mostrar("principal")      # acceso concedido -> página principal
            return
        else:
            self.error = "mal"
        self.refrescar()

    def refrescar(self):
        self.app.aplicar(self.items, TEXTOS)
        self.msg.config(text=TEXTOS[self.app.lang][self.error] if self.error else "")

    def destroy(self):
        self.app.unbind("<Return>")
        super().destroy()
