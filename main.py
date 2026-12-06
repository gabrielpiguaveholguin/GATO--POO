import math
import tkinter as tk
from tkinter import messagebox

from repositories.json_repository import RepositorioJSON
from services.autenticacion_service import AutenticacionService
from services.usuario_service import UsuarioService
from services.auditoria_service import AuditoriaService
from ui import App

class AnimatedCatCanvas(tk.Canvas):
    """Lienzo que dibuja el gatito interactivo de GATO."""
    def __init__(self, parent, width=170, height=140, bg="#181b24", **kwargs):
        super().__init__(
            parent,
            width=width,
            height=height,
            bg=bg,
            highlightthickness=0,
            **kwargs
        )
        self.width = width
        self.height = height
        self.cx = width // 2
        self.cy = height // 2 + 10
        self.is_covering_eyes = False
        self.look_target_x = self.cx
        self.look_target_y = self.cy

        self.draw_cat()

    def draw_cat(self):
        self.delete("all")

        # 1. Orejas externas
        self.create_polygon([self.cx - 52, self.cy - 18, self.cx - 68, self.cy - 65, self.cx - 24, self.cy - 48],
                            fill="#313645", outline="#474f63", width=2)
        self.create_polygon([self.cx + 52, self.cy - 18, self.cx + 68, self.cy - 65, self.cx + 24, self.cy - 48],
                            fill="#313645", outline="#474f63", width=2)

        # 2. Interior de las orejas (rosado)
        self.create_polygon([self.cx - 48, self.cy - 22, self.cx - 60, self.cy - 56, self.cx - 28, self.cy - 44],
                            fill="#f472b6")
        self.create_polygon([self.cx + 48, self.cy - 22, self.cx + 60, self.cy - 56, self.cx + 28, self.cy - 44],
                            fill="#f472b6")

        # 3. Cabeza
        self.create_oval(self.cx - 58, self.cy - 45, self.cx + 58, self.cy + 45,
                         fill="#1e222d", outline="#3b82f6", width=2)

        # 4. Bigotitos
        self.create_line(self.cx - 25, self.cy + 5, self.cx - 62, self.cy + 2, fill="#64748b", width=2)
        self.create_line(self.cx - 25, self.cy + 12, self.cx - 60, self.cy + 17, fill="#64748b", width=2)
        self.create_line(self.cx + 25, self.cy + 5, self.cx + 62, self.cy + 2, fill="#64748b", width=2)
        self.create_line(self.cx + 25, self.cy + 12, self.cx + 60, self.cy + 17, fill="#64748b", width=2)

        # 5. Nariz y boquita (^ . ^)
        self.create_polygon([self.cx - 5, self.cy + 4, self.cx + 5, self.cy + 4, self.cx, self.cy + 10], fill="#fb7185")
        self.create_arc(self.cx - 11, self.cy + 10, self.cx, self.cy + 18, start=180, extent=180, style="arc", outline="#94a3b8", width=2)
        self.create_arc(self.cx, self.cy + 10, self.cx + 11, self.cy + 18, start=180, extent=180, style="arc", outline="#94a3b8", width=2)

        # 6. Ojos o Patitas
        if not self.is_covering_eyes:
            self.create_oval(self.cx - 36, self.cy - 22, self.cx - 12, self.cy + 2, fill="#ffffff", outline="")
            self.create_oval(self.cx + 12, self.cy - 22, self.cx + 36, self.cy + 2, fill="#ffffff", outline="")

            dx = self.look_target_x - self.cx
            dy = self.look_target_y - self.cy
            dist = math.hypot(dx, dy) or 1
            max_r = 4.5
            pupil_x = (dx / dist) * min(dist / 18, max_r)
            pupil_y = (dy / dist) * min(dist / 18, max_r)

            # Ojo Izquierdo
            lx, ly = self.cx - 24 + pupil_x, self.cy - 10 + pupil_y
            self.create_oval(lx - 5, ly - 5, lx + 5, ly + 5, fill="#2563eb")
            self.create_oval(lx - 2, ly - 3, lx, ly - 1, fill="#ffffff")

            # Ojo Derecho
            rx, ry = self.cx + 24 + pupil_x, self.cy - 10 + pupil_y
            self.create_oval(rx - 5, ry - 5, rx + 5, ry + 5, fill="#2563eb")
            self.create_oval(rx - 2, ry - 3, rx, ry - 1, fill="#ffffff")
        else:
            self.create_oval(self.cx - 38, self.cy - 25, self.cx - 8, self.cy + 7, fill="#38bdf8", outline="#0284c7", width=2)
            self.create_oval(self.cx + 8, self.cy - 25, self.cx + 38, self.cy + 7, fill="#38bdf8", outline="#0284c7", width=2)
            self.create_oval(self.cx - 27, self.cy - 15, self.cx - 19, self.cy - 7, fill="#fda4af", outline="")
            self.create_oval(self.cx + 19, self.cy - 15, self.cx + 27, self.cy - 7, fill="#fda4af", outline="")

    def cover_eyes(self, cover: bool):
        self.is_covering_eyes = cover
        self.draw_cat()

    def set_look_position(self, x, y):
        self.look_target_x = x
        self.look_target_y = y
        if not self.is_covering_eyes:
            self.draw_cat()


class LoginGatoApp(tk.Tk):
    def __init__(self, auth, usuarios, on_success):
        super().__init__()

        self.auth = auth
        self.usuarios = usuarios
        self.on_success = on_success
        self.usuario_actual = None

        self.title("GATO - Iniciar Sesión")
        self.resizable(False, False)
        self.configure(bg="#0f1117")

        self._centrar(430, 640)

        # Card container
        self.card = tk.Frame(
            self,
            bg="#181b24",
            highlightthickness=1,
            highlightbackground="#2b3142"
        )
        self.card.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.88, relheight=0.92)

        # Gatito animado
        self.cat_canvas = AnimatedCatCanvas(self.card, bg="#181b24")
        self.cat_canvas.pack(pady=(20, 2))

        # Título y subtítulo
        tk.Label(
            self.card,
            text="GATO",
            font=("Segoe UI", 24, "bold"),
            bg="#181b24",
            fg="#60a5fa"
        ).pack(pady=(0, 2))

        tk.Label(
            self.card,
            text="Gestión Académica de Tiempos y Organización",
            font=("Segoe UI", 9),
            bg="#181b24",
            fg="#94a3b8"
        ).pack(pady=(0, 16))

        # Campo Usuario
        tk.Label(
            self.card,
            text="Usuario",
            font=("Segoe UI", 10, "bold"),
            bg="#181b24",
            fg="#cbd5e1"
        ).pack(anchor="w", padx=28, pady=(0, 4))

        self.user_entry = tk.Entry(
            self.card,
            font=("Segoe UI", 11),
            bg="#10121a",
            fg="#ffffff",
            insertbackground="#ffffff",
            relief="flat",
            highlightthickness=1,
            highlightbackground="#334155",
            highlightcolor="#3b82f6"
        )
        self.user_entry.pack(fill="x", padx=28, pady=(0, 12), ipady=6)
        self.user_entry.bind("<FocusIn>", lambda e: self.cat_canvas.cover_eyes(False))

        # Campo Contraseña
        tk.Label(
            self.card,
            text="Contraseña",
            font=("Segoe UI", 10, "bold"),
            bg="#181b24",
            fg="#cbd5e1"
        ).pack(anchor="w", padx=28, pady=(0, 4))

        f_pass = tk.Frame(self.card, bg="#181b24")
        f_pass.pack(fill="x", padx=28, pady=(0, 8))

        self.pass_entry = tk.Entry(
            f_pass,
            show="*",
            font=("Segoe UI", 11),
            bg="#10121a",
            fg="#ffffff",
            insertbackground="#ffffff",
            relief="flat",
            highlightthickness=1,
            highlightbackground="#334155",
            highlightcolor="#3b82f6"
        )
        self.pass_entry.pack(side="left", fill="x", expand=True, ipady=6)
        self.pass_entry.bind("<FocusIn>", lambda e: self.cat_canvas.cover_eyes(True))
        self.pass_entry.bind("<FocusOut>", lambda e: self._on_pass_focus_out())

        self.show_password = False
        self.toggle_eye_btn = tk.Button(
            f_pass,
            text="👁",
            font=("Segoe UI", 10),
            bg="#1e2433",
            fg="#cbd5e1",
            activebackground="#273147",
            activeforeground="#ffffff",
            relief="flat",
            cursor="hand2",
            command=self.toggle_show_password
        )
        self.toggle_eye_btn.pack(side="right", padx=(6, 0), ipady=4, ipadx=8)

        # Mensaje de estado
        self.status_label = tk.Label(
            self.card,
            text="",
            font=("Segoe UI", 9),
            bg="#181b24",
            fg="#f87171"
        )
        self.status_label.pack(pady=(4, 6))

        # Botón Ingresar
        self.login_btn = tk.Button(
            self.card,
            text="Ingresar al Sistema",
            font=("Segoe UI", 11, "bold"),
            bg="#2563eb",
            fg="#ffffff",
            activebackground="#1d4ed8",
            activeforeground="#ffffff",
            relief="flat",
            cursor="hand2",
            command=self.login_action
        )
        self.login_btn.pack(fill="x", padx=28, pady=(0, 8), ipady=6)

        # Atajos
        self.user_entry.bind("<Return>", lambda e: self.login_action())
        self.pass_entry.bind("<Return>", lambda e: self.login_action())
        self.bind("<Motion>", self.on_mouse_move)

    def _centrar(self, ancho, alto):
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.winfo_screenheight() // 2) - (alto // 2)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

    def _on_pass_focus_out(self):
        if not self.show_password:
            self.cat_canvas.cover_eyes(False)

    def on_mouse_move(self, event):
        cat_rel_x = event.x - self.cat_canvas.winfo_rootx() + self.winfo_rootx()
        cat_rel_y = event.y - self.cat_canvas.winfo_rooty() + self.winfo_rooty()
        self.cat_canvas.set_look_position(cat_rel_x, cat_rel_y)

    def toggle_show_password(self):
        self.show_password = not self.show_password
        if self.show_password:
            self.pass_entry.configure(show="")
            self.toggle_eye_btn.configure(text="🔒")
            self.cat_canvas.cover_eyes(False)
        else:
            self.pass_entry.configure(show="*")
            self.toggle_eye_btn.configure(text="👁")
            self.cat_canvas.cover_eyes(True)

    def login_action(self):
        user = self.user_entry.get().strip()
        pwd = self.pass_entry.get()

        if not user or not pwd:
            self.status_label.configure(
                text="Completa todos los campos.",
                fg="#f87171"
            )
            return

        usuario_autenticado = self.auth.autenticar(
            user,
            pwd,
            self.usuarios
        )

        if usuario_autenticado:
            self.usuario_actual = usuario_autenticado

            self.status_label.configure(
                text="¡Autenticado con éxito!",
                fg="#4ade80"
            )

            self.after(300, self._abrir_panel_principal)

        else:
            self.status_label.configure(
                text="Usuario o contraseña incorrectos.",
                fg="#f87171"
            )

            messagebox.showerror(
                "Error",
                "Usuario o clave incorrectos.",
                parent=self
            )

            self.pass_entry.delete(0, "end")
            self.pass_entry.focus_set()

    def _abrir_panel_principal(self):
        self.destroy()
        self.on_success(self.usuario_actual)

def main():
    repo = RepositorioJSON("data")

    usuario_service = UsuarioService(repo)

    usuarios = usuario_service.obtener_usuarios()

    auth = AutenticacionService

    def abrir_sistema(usuario_actual):
        root_app = tk.Tk()

        App(
            root_app,
            repo,
            usuario_actual
        )

        auditoria = AuditoriaService(repo.directorio)

        def registrar_sesion(accion):
            try:
                auditoria.registrar(
                    usuario_actual['usuario'],
                    'Autenticación', accion
                )
            except (ValueError, OSError) as error:
                messagebox.showwarning(
                    'Auditoría', str(error), parent=root_app
                )

        def cerrar():
            registrar_sesion('Cierre de sesión')
            root_app.destroy()

       
        registrar_sesion('Inicio de sesión')
        root_app.protocol('WM_DELETE_WINDOW', cerrar)

        root_app.mainloop()

    app = LoginGatoApp(
        auth=auth,
        usuarios=usuarios,
        on_success=abrir_sistema
    )

    app.mainloop()


if __name__ == "__main__":
    main()
