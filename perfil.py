"""PepeNator - Mi perfil. main.py: app.mostrar("perfil")  (botón de perfil arriba a la derecha)."""
import datetime
import re
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog

from principal import (F, Boton, Image, ImageOps, ImageTk, PantallaBase, cargar, clic, fecha_larga, guardar, kg_totales,
                       nivel, ola, pie_cerrar, rect_red, tarjeta, ventana)

CAMPOS = [("nombre", "Nombre", "👤"), ("correo", "Correo electrónico", "✉"),
          ("telefono", "Teléfono", "📞"), ("nacimiento", "Fecha de nacimiento", "📅")]
PISTAS = {"nombre": "Tu nombre completo", "correo": "ejemplo@gmail.com", "telefono": "+52 55 1234 5678",
          "nacimiento": "Formato dd/mm/aaaa (ej. 15/03/1995)"}


def validar(campo, valor):
    """Devuelve (valor_limpio, mensaje_de_error|None)."""
    v = valor.strip()
    if campo == "nombre":
        return v, None if 2 <= len(v) <= 60 else "El nombre debe tener entre 2 y 60 caracteres."
    if campo == "correo":
        return v, None if re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", v) else "Escribe un correo válido."
    if campo == "telefono":
        return v, None if re.fullmatch(r"\+?[\d\s\-()]+", v) and len(re.sub(r"\D", "", v)) >= 10 else "Escribe un teléfono válido (mínimo 10 dígitos)."
    try:
        d = datetime.datetime.strptime(v, "%d/%m/%Y").date()
    except ValueError:
        return v, "Usa el formato dd/mm/aaaa."
    if d > datetime.date.today() or d.year < 1900:
        return v, "La fecha no es válida."
    return d.strftime("%d/%m/%Y"), None


class PantallaPerfil(PantallaBase):
    activo = "configuracion"          # en el menú inferior se resalta Configuración

    def __init__(self, app):
        super().__init__(app)
        self.cabecera(atras="configuracion")
        self.titulo("👤", "Mi perfil", "Gestiona tu información personal")
        c, b, p = self.c, self.body, self.st["perfil"]
        self._foto = None

        t = tarjeta(b, c)
        t.pack(fill="x", padx=16, pady=6)
        self.av = tk.Canvas(t, width=160, height=160, bg=c["tarjeta"], highlightthickness=0)
        self.av.pack(pady=(16, 4))
        self.dibujar_avatar()
        self.av.tag_bind("cam", "<Button-1>", lambda e: self.cambiar_foto())
        self.av.tag_bind("foto", "<Button-1>", lambda e: self.cambiar_foto())
        tk.Label(t, text=p["nombre"], font=F(18, True), bg=c["tarjeta"], fg=c["texto"]).pack()

        ins = tk.Label(t, text=f"Nivel {nivel(app)}  ♻", font=F(11, True), bg=c["tarjeta"], fg=c["texto"], cursor="hand2",
                       highlightthickness=2, highlightbackground=c["lima2"], padx=14, pady=3)
        ins.pack(pady=8)
        ins.bind("<Button-1>", lambda e: messagebox.showinfo(
            "Tu nivel", f"Nivel actual: {nivel(app)}\nHas reciclado {kg_totales(app):.1f} kg en total.\n\n"
            "Niveles: Principiante (<10 kg) · Reciclador (<500 kg) · Reciclador Pro (<2000 kg) · Eco Héroe", parent=app))

        datos = tk.Frame(t, bg=c["tarjeta"], highlightthickness=1, highlightbackground=c["borde"])
        datos.pack(fill="x", padx=14, pady=6)
        for i, (k, etiqueta, ico) in enumerate(CAMPOS):
            if i:
                tk.Frame(datos, height=1, bg=c["borde"]).pack(fill="x", padx=8)
            f = tk.Frame(datos, bg=c["tarjeta"])
            f.pack(fill="x", padx=8, pady=6)
            tk.Label(f, text=ico, font=("Segoe UI Emoji", 14), bg=c["tarjeta"], fg=c["lima"], width=3).pack(side="left")
            tx = tk.Frame(f, bg=c["tarjeta"])
            tx.pack(side="left")
            tk.Label(tx, text=etiqueta, font=F(11, True), bg=c["tarjeta"], fg=c["texto"], anchor="w").pack(fill="x")
            val = fecha_larga(p[k]) if k == "nacimiento" else p[k]
            tk.Label(tx, text=val, font=F(10), bg=c["tarjeta"], fg=c["suave"], anchor="w").pack(fill="x")
            tk.Label(f, text="›", font=F(16, True), bg=c["tarjeta"], fg=c["texto"]).pack(side="right", padx=6)
            clic(f, lambda k=k: self.editar_campo(k))

        Boton(t, "✎  Editar perfil", self.editar_todo, c, fuente=F(14, True)).pack(fill="x", padx=14, pady=14, ipady=8)
        ola(b, c).pack(fill="x", pady=(6, 0))

    # ------------------------------------------------------------------ foto
    def dibujar_avatar(self):
        cv, c = self.av, self.c
        cv.delete("all")
        cv.create_oval(6, 6, 154, 154, outline=c["lima2"], width=4, fill=c["tarjeta2"])
        foto = self.cargar_foto(self.st["perfil"].get("foto"))
        if foto:
            self._foto = foto
            cv.create_image(80, 80, image=foto, tags="foto")
            cv.create_oval(4, 4, 156, 156, outline=c["lima2"], width=4)
        else:
            cv.create_oval(58, 34, 102, 78, fill="#ffffff", outline="")
            cv.create_arc(38, 84, 122, 168, start=0, extent=180, fill="#ffffff", outline="")
        cv.create_oval(112, 112, 148, 148, fill=c["lima2"], outline="", tags="cam")
        cv.create_text(130, 130, text="📷", font=("Segoe UI Emoji", 12), fill="#0b2a1c", tags="cam")
        cv.tag_bind("cam", "<Enter>", lambda e: cv.config(cursor="hand2"))
        cv.tag_bind("cam", "<Leave>", lambda e: cv.config(cursor=""))

    def cargar_foto(self, ruta):
        if not ruta:
            return None
        try:
            if Image is not None:
                img = ImageOps.fit(Image.open(ruta).convert("RGBA"), (140, 140))
                mascara = Image.new("L", (140, 140), 0)
                from PIL import ImageDraw
                ImageDraw.Draw(mascara).ellipse((0, 0, 139, 139), fill=255)
                img.putalpha(mascara)
                return ImageTk.PhotoImage(img)
            f = tk.PhotoImage(file=ruta)                   # sin Pillow solo PNG/GIF
            k = max(1, max(f.width(), f.height()) // 140)
            return f.subsample(k, k)
        except Exception:
            return None

    def cambiar_foto(self):
        ruta = filedialog.askopenfilename(parent=self.app, title="Elige tu foto de perfil",
                                          filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.gif *.bmp"), ("Todos", "*.*")])
        if not ruta:
            return
        if self.cargar_foto(ruta) is None:
            msg = "No se pudo abrir esa imagen."
            if Image is None:
                msg += "\nSin Pillow solo se admiten PNG y GIF (pip install pillow para JPG)."
            messagebox.showwarning("Foto de perfil", msg, parent=self.app)
            return
        self.st["perfil"]["foto"] = ruta
        guardar(self.app)
        self.dibujar_avatar()

    # ---------------------------------------------------------------- edición
    def editar_campo(self, k):
        etiqueta = next(e for kk, e, _ in CAMPOS if kk == k)
        actual = self.st["perfil"][k]
        while True:
            n = simpledialog.askstring(etiqueta, f"{etiqueta}\n{PISTAS[k]}", initialvalue=actual, parent=self.app)
            if n is None:
                return
            val, err = validar(k, n)
            if err:
                messagebox.showwarning(etiqueta, err, parent=self.app)
                actual = n
                continue
            self.st["perfil"][k] = val
            guardar(self.app)
            self.app.mostrar("perfil")
            return

    def editar_todo(self):
        v, c = ventana(self.app, "Editar perfil", alto=520)
        entradas = {}
        for k, etiqueta, _ in CAMPOS:
            tk.Label(v, text=etiqueta, font=F(11, True), bg=c["fondo"], fg=c["texto"]).pack(anchor="w", padx=18)
            e = tk.Entry(v, font=F(12), bg=c["tarjeta2"], fg=c["texto"], insertbackground=c["texto"], relief="flat")
            e.insert(0, self.st["perfil"][k])
            e.pack(fill="x", padx=18, pady=(2, 2), ipady=6)
            tk.Label(v, text=PISTAS[k], font=F(8), bg=c["fondo"], fg=c["suave"]).pack(anchor="w", padx=18, pady=(0, 6))
            entradas[k] = e

        def guardar_todo():
            nuevos = {}
            for k, e in entradas.items():
                val, err = validar(k, e.get())
                if err:
                    messagebox.showwarning("Revisa tus datos", err, parent=v)
                    e.focus_set()
                    return
                nuevos[k] = val
            self.st["perfil"].update(nuevos)
            guardar(self.app)
            v.destroy()
            self.app.mostrar("perfil")
        Boton(v, "Guardar cambios", guardar_todo, c).pack(fill="x", padx=18, pady=6, ipady=5)
        pie_cerrar(v, c, "Cancelar")
