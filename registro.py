"""PepeNator - pantalla para crear cuenta (la abre main.py). Solo acepta correos @gmail.com."""
import re
import tkinter as tk

FONDO, LIMA, NARANJA, GRIS, BLANCO = "#0b2a1c", "#8cc63f", "#f7941d", "#c9d8cf", "#ffffff"
GMAIL = re.compile(r"^[a-z0-9._%+-]+@gmail\.com$", re.IGNORECASE)

TEXTOS = {
    "es": {"sub": "Crea tu cuenta con tu correo Gmail", "usuario": "Usuario (correo Gmail)",
           "clave": "Contraseña (mínimo 6 caracteres)", "clave2": "Confirmar contraseña", "crear": "Crear cuenta",
           "tiene": "¿Ya tienes cuenta? Inicia sesión", "vacio": "Completa todos los campos.",
           "gmail": "Solo se aceptan correos de Gmail (terminan en @gmail.com).",
           "corta": "La contraseña debe tener al menos 6 caracteres.",
           "distinta": "Las contraseñas no coinciden.", "existe": "Ya existe una cuenta con ese correo.",
           "ok": "Cuenta creada. Te llevamos a iniciar sesión..."},
    "en": {"sub": "Create your account with your Gmail address", "usuario": "Username (Gmail address)",
           "clave": "Password (at least 6 characters)", "clave2": "Confirm password", "crear": "Create account",
           "tiene": "Already have an account? Log in", "vacio": "Fill in all fields.",
           "gmail": "Only Gmail addresses are accepted (ending in @gmail.com).",
           "corta": "The password must be at least 6 characters long.",
           "distinta": "The passwords do not match.", "existe": "An account with that email already exists.",
           "ok": "Account created. Taking you to log in..."},
    "fr": {"sub": "Crée ton compte avec ton adresse Gmail", "usuario": "Utilisateur (adresse Gmail)",
           "clave": "Mot de passe (6 caractères minimum)", "clave2": "Confirmer le mot de passe",
           "crear": "Créer le compte", "tiene": "Tu as déjà un compte ? Se connecter",
           "vacio": "Remplis tous les champs.",
           "gmail": "Seules les adresses Gmail sont acceptées (finissant par @gmail.com).",
           "corta": "Le mot de passe doit contenir au moins 6 caractères.",
           "distinta": "Les mots de passe ne correspondent pas.", "existe": "Un compte existe déjà avec cet e-mail.",
           "ok": "Compte créé. Direction la connexion..."},
}


class PantallaRegistro(tk.Frame):
    def __init__(self, app):
        super().__init__(app, bg=FONDO)
        self.app, self.items, self.estado = app, [], None

        top = tk.Frame(self, bg=FONDO)
        top.pack(fill="x", padx=20, pady=(16, 0))
        atras = tk.Label(top, text="‹", font=("Segoe UI", 20), bg=FONDO, fg=BLANCO, cursor="hand2")
        atras.pack(side="left")
        atras.bind("<Button-1>", lambda e: app.mostrar("inicio"))
        app.selector_idioma(top).pack(side="right")

        titulo = tk.Frame(self, bg=FONDO)
        titulo.pack(anchor="w", padx=24, pady=(26, 0))
        tk.Label(titulo, text="Pepe", font=("Segoe UI", 28, "bold"), bg=FONDO, fg=BLANCO).pack(side="left")
        tk.Label(titulo, text="Nator", font=("Segoe UI", 28, "bold"), bg=FONDO, fg=NARANJA).pack(side="left")
        sub = tk.Label(self, font=("Segoe UI", 11), bg=FONDO, fg=GRIS)
        sub.pack(anchor="w", padx=24, pady=(0, 14))

        form = tk.Frame(self, bg=FONDO)
        form.pack(fill="x", padx=24)
        l1 = self._etiqueta(form)
        self.e_user = self._entrada(form)
        l2 = self._etiqueta(form)
        self.e_clave = self._entrada(form, oculto=True)
        l3 = self._etiqueta(form)
        self.e_clave2 = self._entrada(form, oculto=True)

        self.msg = tk.Label(form, font=("Segoe UI", 10), bg=FONDO, justify="left", anchor="w", wraplength=340)
        self.msg.pack(fill="x", pady=(12, 0))
        crear = app.boton(form, "", self.crear)
        crear.pack(fill="x", pady=(12, 0))
        tiene = tk.Label(self, font=("Segoe UI", 10, "underline"), bg=FONDO, fg=LIMA, cursor="hand2")
        tiene.pack(pady=16)
        tiene.bind("<Button-1>", lambda e: app.mostrar("login"))

        self.items += [(sub, "sub"), (l1, "usuario"), (l2, "clave"), (l3, "clave2"),
                       (crear, "crear"), (tiene, "tiene")]
        app.bind("<Return>", lambda e: self.crear())
        self.e_user.focus_set()
        self.refrescar()

    def _etiqueta(self, padre):
        l = tk.Label(padre, font=("Segoe UI", 11, "bold"), bg=FONDO, fg=BLANCO, anchor="w")
        l.pack(fill="x", pady=(10, 4))
        return l

    def _entrada(self, padre, oculto=False):
        e = tk.Entry(padre, font=("Segoe UI", 12), bg="#14392a", fg=BLANCO, insertbackground=BLANCO,
                     relief="flat", highlightthickness=1, highlightbackground="#4d6b5b",
                     highlightcolor=LIMA, show="•" if oculto else "")
        e.pack(fill="x", ipady=8)
        return e

    def crear(self):
        correo = self.e_user.get().strip().lower()
        c1, c2 = self.e_clave.get(), self.e_clave2.get()
        if not correo or not c1 or not c2:
            self.estado = ("vacio", False)
        elif not GMAIL.match(correo):
            self.estado = ("gmail", False)          # solo @gmail.com
        elif len(c1) < 6:
            self.estado = ("corta", False)
        elif c1 != c2:
            self.estado = ("distinta", False)
        elif not self.app.crear_usuario(correo, c1):
            self.estado = ("existe", False)
        else:
            self.estado = ("ok", True)
            self.after(1200, lambda: self.app.mostrar("login"))
        self.refrescar()

    def refrescar(self):
        self.app.aplicar(self.items, TEXTOS)
        if self.estado:
            clave, ok = self.estado
            self.msg.config(text=TEXTOS[self.app.lang][clave], fg=LIMA if ok else "#ff8a80")
        else:
            self.msg.config(text="")

    def destroy(self):
        self.app.unbind("<Return>")
        super().destroy()
