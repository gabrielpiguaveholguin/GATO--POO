import math
import tkinter as tk
from tkinter import messagebox


from services.inicializacion_service import InicializacionService
from repositories.json_repository import RepositorioJSON
from services.autenticacion_service import AutenticacionService
from services.usuario_service import UsuarioService
from services.auditoria_service import AuditoriaService
from ui import App


# =====================================================
# PALETA DE COLORES - MIDNIGHT CAT
# =====================================================

BG = "#070b14"
BG_GRAD_END = "#0f172a"
PANEL = "#0d1322"
CARD = "#151f34"
CARD_FOCUS = "#192640"

BORDER = "#24324d"
BORDER_GLOW = "#38bdf8"

BLUE = "#38bdf8"
BLUE_DARK = "#2563eb"
BLUE_HOVER = "#3b82f6"
BLUE_LIGHT = "#bae6fd"

PINK = "#f472b6"
PINK_SOFT = "#fbcfe8"
PURPLE = "#a78bfa"

WHITE = "#f8fafc"
GRAY = "#94a3b8"
MUTED = "#64748b"

GREEN = "#34d399"
RED = "#fb7185"


# =====================================================
# UTILIDADES DE DIBUJO EN CANVAS
# =====================================================

def rounded_rectangle(canvas, x1, y1, x2, y2, radius=14,
                      fill="", outline="", width=1, tags=""):
    points = [
        x1 + radius, y1,
        x2 - radius, y1,
        x2, y1,
        x2, y1 + radius,
        x2, y2 - radius,
        x2, y2,
        x2 - radius, y2,
        x1 + radius, y2,
        x1, y2,
        x1, y2 - radius,
        x1, y1 + radius,
        x1, y1
    ]
    return canvas.create_polygon(
        points,
        smooth=True,
        fill=fill,
        outline=outline,
        width=width,
        tags=tags
    )


class RoundedInput(tk.Canvas):
    """Campo de entrada con bordes redondeados y brillo al enfocar."""

    def __init__(self, parent, icon, icon_color, is_password=False,
                 width=390, height=50, bg_parent=PANEL):
        super().__init__(
            parent,
            width=width,
            height=height,
            bg=bg_parent,
            highlightthickness=0,
            bd=0
        )
        self.width = width
        self.height = height
        self.is_password = is_password
        self.show_pass = False
        self.is_focused = False
        self.has_error = False

        self.bg_shape = rounded_rectangle(
            self, 2, 2, width - 2, height - 2,
            radius=14, fill=CARD, outline=BORDER, width=1.5
        )

        # Ícono izquierdo
        self.create_text(
            24, height // 2,
            text=icon,
            font=("Segoe UI", 13),
            fill=icon_color
        )

        # Entry interno
        entry_width = width - (115 if is_password else 65)
        self.entry = tk.Entry(
            self,
            font=("Segoe UI", 11),
            bg=CARD,
            fg=WHITE,
            insertbackground=BLUE,
            relief="flat",
            bd=0,
            show="•" if is_password else ""
        )
        self.create_window(
            44, height // 2,
            window=self.entry,
            anchor="w",
            width=entry_width
        )

        # Botón VER / OCULTAR si es contraseña
        if is_password:
            self.toggle_text = self.create_text(
                width - 36, height // 2,
                text="VER",
                font=("Segoe UI", 8, "bold"),
                fill=BLUE
            )
            self.tag_bind(self.toggle_text, "<Button-1>", self._on_toggle_click)
            self.tag_bind(
                self.toggle_text, "<Enter>",
                lambda e: (self.configure(cursor="hand2"),
                           self.itemconfigure(self.toggle_text, fill=WHITE))
            )
            self.tag_bind(
                self.toggle_text, "<Leave>",
                lambda e: (self.configure(cursor=""),
                           self.itemconfigure(self.toggle_text, fill=BLUE))
            )

        self.on_toggle_callback = None

    def set_focus_style(self, focused, error=False):
        self.is_focused = focused
        self.has_error = error
        if error:
            outline = RED
            fill = "#231524"
        elif focused:
            outline = BORDER_GLOW
            fill = CARD_FOCUS
        else:
            outline = BORDER
            fill = CARD

        self.itemconfigure(self.bg_shape, outline=outline, fill=fill)
        self.entry.configure(bg=fill)

    def _on_toggle_click(self, _event=None):
        self.show_pass = not self.show_pass
        self.entry.configure(show="" if self.show_pass else "•")
        self.itemconfigure(
            self.toggle_text,
            text="OCULTAR" if self.show_pass else "VER"
        )
        if self.on_toggle_callback:
            self.on_toggle_callback(self.show_pass)


class RoundedButton(tk.Canvas):
    """Botón principal con esquinas redondeadas y efecto hover."""

    def __init__(self, parent, text, command, width=390, height=50, bg_parent=PANEL):
        super().__init__(
            parent,
            width=width,
            height=height,
            bg=bg_parent,
            highlightthickness=0,
            bd=0,
            cursor="hand2"
        )
        self.command = command
        self.enabled = True
        self.base_text = text

        # Sombra sutil inferior
        self.shadow = rounded_rectangle(
            self, 2, 5, width - 2, height,
            radius=14, fill="#172554", outline=""
        )
        self.rect = rounded_rectangle(
            self, 2, 2, width - 2, height - 3,
            radius=14, fill=BLUE_DARK, outline="#60a5fa", width=1
        )
        self.label = self.create_text(
            width // 2, (height - 2) // 2,
            text=text,
            font=("Segoe UI", 10, "bold"),
            fill=WHITE
        )

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)

    def _on_enter(self, _e):
        if self.enabled:
            self.itemconfigure(self.rect, fill=BLUE_HOVER, outline=BLUE_LIGHT)

    def _on_leave(self, _e):
        if self.enabled:
            self.itemconfigure(self.rect, fill=BLUE_DARK, outline="#60a5fa")

    def _on_click(self, _e):
        if self.enabled and self.command:
            self.command()

    def set_state(self, enabled, text=None):
        self.enabled = enabled
        if text:
            self.itemconfigure(self.label, text=text)
        if enabled:
            self.configure(cursor="hand2")
            self.itemconfigure(self.rect, fill=BLUE_DARK, outline="#60a5fa")
            self.itemconfigure(self.label, fill=WHITE)
        else:
            self.configure(cursor="arrow")
            self.itemconfigure(self.rect, fill="#1e293b", outline=BORDER)
            self.itemconfigure(self.label, fill=GRAY)


# =====================================================
# GATITO ANIMADO
# =====================================================

class AnimatedCatCanvas(tk.Canvas):

    def __init__(self, parent, width=420, height=680):
        super().__init__(
            parent,
            width=width,
            height=height,
            bg=BG,
            highlightthickness=0
        )

        self.width = width
        self.height = height
        self.cx = width // 2
        self.cy = height // 2

        # Estados del personaje
        self.is_covering_eyes = False
        self.is_blinking = False
        self.mood = "normal"

        # Seguimiento suavizado
        self.look_target_x = self.cx
        self.look_target_y = self.cy
        self.current_look_x = float(self.cx)
        self.current_look_y = float(self.cy)

        self.stars = [
            (48, 130, 9),
            (355, 145, 11),
            (72, 270, 7),
            (360, 350, 8),
            (45, 450, 10),
            (345, 495, 9),
            (110, 535, 6),
            (295, 95, 6)
        ]
        self.star_phase = 0

        self.draw_background()
        self.draw_cat()

        self.after(3500, self.blink_animation)
        self.after(700, self.animate_stars)
        self.after(30, self.smooth_tracking_loop)

    def draw_background(self):
        self.delete("background")

        for i in range(self.height):
            ratio = i / self.height
            r = int(7 + ratio * 8)
            g = int(11 + ratio * 12)
            b = int(20 + ratio * 22)
            self.create_line(
                0, i, self.width, i,
                fill=f"#{r:02x}{g:02x}{b:02x}",
                tags="background"
            )

        self.create_oval(
            self.cx - 165, self.cy - 165,
            self.cx + 165, self.cy + 165,
            fill="#0e172a",
            outline="#172540",
            width=1,
            tags="background"
        )
        self.create_oval(
            self.cx - 125, self.cy - 125,
            self.cx + 125, self.cy + 125,
            fill="#111d33",
            outline="#1e3154",
            width=1,
            tags="background"
        )

        mx, my = 345, 95
        self.create_oval(
            mx - 22, my - 22, mx + 22, my + 22,
            fill="#fef08a", outline="", tags="background"
        )
        self.create_oval(
            mx - 12, my - 26, mx + 28, my + 14,
            fill="#090e1a", outline="", tags="background"
        )

        for idx, (x, y, size) in enumerate(self.stars):
            self.create_text(
                x, y,
                text="✦" if idx % 2 == 0 else "✧",
                fill=BLUE_LIGHT,
                font=("Segoe UI", size, "bold"),
                tags=("background", f"star_{idx}")
            )

        self.create_text(
            34, 42,
            text="✦  GATO",
            anchor="w",
            fill=WHITE,
            font=("Segoe UI", 12, "bold"),
            tags="background"
        )

        rounded_rectangle(
            self, 305, 30, 388, 54,
            radius=12, fill="#0f2922", outline="#164e3f", tags="background"
        )
        self.create_text(
            320, 42,
            text="●",
            fill=GREEN,
            font=("Segoe UI", 9),
            tags="background"
        )
        self.create_text(
            354, 42,
            text="ACTIVO",
            fill=GREEN,
            font=("Segoe UI", 7, "bold"),
            tags="background"
        )

    def draw_cat(self):
        self.delete("cat")

        dx = self.current_look_x - self.cx
        dy = self.current_look_y - self.cy
        dist = math.hypot(dx, dy) or 1

        head_shift_x = (dx / dist) * min(dist / 45, 5)
        head_shift_y = (dy / dist) * min(dist / 45, 4)

        cx = self.cx + head_shift_x
        cy = self.cy + head_shift_y

        self.create_oval(
            self.cx - 88, self.cy + 94,
            self.cx + 88, self.cy + 118,
            fill="#060911",
            outline="",
            tags="cat"
        )

        self.create_arc(
            self.cx - 66, self.cy + 52,
            self.cx + 66, self.cy + 145,
            start=0, extent=180,
            style="chord",
            fill="#1b2840",
            outline=BORDER,
            width=2,
            tags="cat"
        )

        ear_x = cx + head_shift_x * 0.35
        ear_y = cy + head_shift_y * 0.35

        self.create_polygon(
            ear_x - 50, ear_y - 36,
            ear_x - 78, ear_y - 116,
            ear_x - 12, ear_y - 82,
            fill="#22324d",
            outline=BLUE,
            width=2.5,
            tags="cat"
        )
        self.create_polygon(
            ear_x + 50, ear_y - 36,
            ear_x + 78, ear_y - 116,
            ear_x + 12, ear_y - 82,
            fill="#22324d",
            outline=BLUE,
            width=2.5,
            tags="cat"
        )

        self.create_polygon(
            ear_x - 47, ear_y - 48,
            ear_x - 67, ear_y - 103,
            ear_x - 23, ear_y - 80,
            fill=PINK,
            outline="",
            tags="cat"
        )
        self.create_polygon(
            ear_x + 47, ear_y - 48,
            ear_x + 67, ear_y - 103,
            ear_x + 23, ear_y - 80,
            fill=PINK,
            outline="",
            tags="cat"
        )

        head_outline = (
            RED if self.mood == "error"
            else GREEN if self.mood == "success"
            else BLUE
        )
        self.create_oval(
            cx - 86, cy - 80,
            cx + 86, cy + 66,
            fill="#22324d",
            outline=head_outline,
            width=3,
            tags="cat"
        )

        self.create_arc(
            cx - 60, cy - 72,
            cx + 60, cy - 20,
            start=35, extent=110,
            style="arc",
            outline="#4b6694",
            width=2,
            tags="cat"
        )

        self.create_oval(
            cx - 46, cy + 4,
            cx + 46, cy + 54,
            fill="#2c3e5e",
            outline="",
            tags="cat"
        )

        cheek_color = (
            "#833862" if self.mood in ("typing", "success")
            else "#3a4c6e"
        )
        self.create_oval(
            cx - 68, cy + 3,
            cx - 42, cy + 21,
            fill=cheek_color,
            outline="",
            tags="cat"
        )
        self.create_oval(
            cx + 42, cy + 3,
            cx + 68, cy + 21,
            fill=cheek_color,
            outline="",
            tags="cat"
        )

        for side in (-1, 1):
            start = cx + side * 44
            end = cx + side * 102
            self.create_line(start, cy + 14, end, cy + 2, fill="#cbd5e1", width=2, tags="cat")
            self.create_line(start, cy + 23, end, cy + 24, fill="#cbd5e1", width=2, tags="cat")
            self.create_line(start, cy + 32, end, cy + 45, fill="#cbd5e1", width=2, tags="cat")

        if self.is_covering_eyes:
            for side in (-1, 1):
                px1 = cx - 50 if side == -1 else cx + 4
                px2 = cx - 4 if side == -1 else cx + 50
                self.create_oval(
                    px1, cy - 38, px2, cy + 14,
                    fill=BLUE, outline=BLUE_LIGHT, width=2, tags="cat"
                )
                pad_cx = (px1 + px2) / 2
                self.create_oval(
                    pad_cx - 8, cy - 18, pad_cx + 8, cy - 3,
                    fill=PINK_SOFT, outline="", tags="cat"
                )
                for offset in (-10, 0, 10):
                    self.create_oval(
                        pad_cx + offset - 3.5, cy - 28,
                        pad_cx + offset + 3.5, cy - 21,
                        fill=PINK_SOFT, outline="", tags="cat"
                    )

        elif self.mood == "error":
            for eye_x in (cx - 28, cx + 28):
                self.create_line(
                    eye_x - 12, cy - 28, eye_x + 12, cy - 6,
                    fill=RED, width=4, capstyle="round", tags="cat"
                )
                self.create_line(
                    eye_x + 12, cy - 28, eye_x - 12, cy - 6,
                    fill=RED, width=4, capstyle="round", tags="cat"
                )

        elif self.mood == "success":
            for eye_x in (cx - 28, cx + 28):
                self.create_arc(
                    eye_x - 16, cy - 30, eye_x + 16, cy + 4,
                    start=15, extent=150, style="arc",
                    outline=GREEN, width=4, tags="cat"
                )

        elif self.is_blinking:
            for eye_x in (cx - 28, cx + 28):
                self.create_arc(
                    eye_x - 18, cy - 34, eye_x + 18, cy + 4,
                    start=195, extent=150, style="arc",
                    outline=WHITE, width=3.5, tags="cat"
                )

        else:
            self.create_oval(cx - 48, cy - 42, cx - 8, cy + 5, fill=WHITE, outline="", tags="cat")
            self.create_oval(cx + 8, cy - 42, cx + 48, cy + 5, fill=WHITE, outline="", tags="cat")

            movement = min(dist / 22, 7.5)
            px = (dx / dist) * movement
            py = (dy / dist) * movement

            for base_x in (cx - 28, cx + 28):
                lx = base_x + px
                ly = cy - 19 + py
                self.create_oval(
                    lx - 10, ly - 13, lx + 10, ly + 13,
                    fill=BLUE_DARK, outline="#1e40af", width=1.5, tags="cat"
                )
                self.create_oval(
                    lx - 5, ly - 7, lx + 5, ly + 7,
                    fill="#0f172a", outline="", tags="cat"
                )
                self.create_oval(
                    lx - 6, ly - 9, lx - 1, ly - 4,
                    fill=WHITE, outline="", tags="cat"
                )
                self.create_oval(
                    lx + 2, ly + 2, lx + 5, ly + 5,
                    fill=BLUE_LIGHT, outline="", tags="cat"
                )

        self.create_polygon(
            cx - 7, cy + 18,
            cx + 7, cy + 18,
            cx, cy + 27,
            fill=PINK,
            outline="",
            tags="cat"
        )

        if self.mood == "error":
            self.create_arc(
                cx - 14, cy + 31, cx + 14, cy + 46,
                start=20, extent=140, style="arc",
                outline=RED, width=2.5, tags="cat"
            )
        else:
            self.create_arc(
                cx - 15, cy + 23, cx, cy + 40,
                start=185, extent=170, style="arc",
                outline=WHITE, width=2.2, tags="cat"
            )
            self.create_arc(
                cx, cy + 23, cx + 15, cy + 40,
                start=185, extent=170, style="arc",
                outline=WHITE, width=2.2, tags="cat"
            )

        self.create_arc(
            cx - 42, cy + 52, cx + 42, cy + 102,
            start=200, extent=140, style="arc",
            outline=PURPLE, width=4.5, tags="cat"
        )
        self.create_oval(
            cx - 8, cy + 74, cx + 8, cy + 90,
            fill="#fbbf24", outline="#d97706", width=1.5, tags="cat"
        )
        self.create_line(
            cx - 4, cy + 82, cx + 4, cy + 82,
            fill="#78350f", width=1.5, tags="cat"
        )

    def set_mood(self, mood):
        self.mood = mood
        self.draw_cat()

    def cover_eyes(self, cover):
        self.is_covering_eyes = cover
        self.draw_cat()

    def set_look_position(self, x, y):
        self.look_target_x = x
        self.look_target_y = y

    def smooth_tracking_loop(self):
        diff_x = self.look_target_x - self.current_look_x
        diff_y = self.look_target_y - self.current_look_y

        if abs(diff_x) > 0.5 or abs(diff_y) > 0.5:
            self.current_look_x += diff_x * 0.22
            self.current_look_y += diff_y * 0.22
            if not self.is_covering_eyes and not self.is_blinking and self.mood not in ("error", "success"):
                self.draw_cat()

        self.after(30, self.smooth_tracking_loop)

    def blink_animation(self):
        if not self.is_covering_eyes and self.mood not in ("error", "success"):
            self.is_blinking = True
            self.draw_cat()
            self.after(160, self.open_eyes)
        self.after(3600, self.blink_animation)

    def open_eyes(self):
        self.is_blinking = False
        self.draw_cat()

    def animate_stars(self):
        self.star_phase = (self.star_phase + 1) % 3
        palette = [BLUE_LIGHT, PINK, WHITE]
        for idx in range(len(self.stars)):
            color = palette[(idx + self.star_phase) % 3]
            self.itemconfigure(f"star_{idx}", fill=color)
        self.after(850, self.animate_stars)


# =====================================================
# VENTANA DE LOGIN
# =====================================================

class LoginGatoApp(tk.Tk):

    def __init__(self, auth, usuarios, on_success):
        super().__init__()

        self.auth = auth
        self.usuarios = usuarios
        self.on_success = on_success

        self.usuario_actual = None
        self.show_password = False

        self.title("GATO | Midnight Cat")
        self.configure(bg=BG)
        self.resizable(False, False)

        self._centrar(960, 680)

        self.main_frame = tk.Frame(self, bg=BG)
        self.main_frame.pack(fill="both", expand=True)

        # PANEL IZQUIERDO
        self.left_panel = tk.Frame(self.main_frame, bg=BG, width=420, height=680)
        self.left_panel.pack(side="left", fill="y")
        self.left_panel.pack_propagate(False)

        self.cat_canvas = AnimatedCatCanvas(self.left_panel, width=420, height=680)
        self.cat_canvas.pack(fill="both", expand=True)

        tk.Frame(self.main_frame, bg="#1e2d4a", width=1).pack(side="left", fill="y")

        # PANEL DERECHO
        self.right_panel = tk.Frame(self.main_frame, bg=PANEL, width=539, height=680)
        self.right_panel.pack(side="right", fill="both", expand=True)
        self.right_panel.pack_propagate(False)

        self.form = tk.Frame(self.right_panel, bg=PANEL)
        self.form.place(relx=0.5, rely=0.5, anchor="center", width=390)

        tk.Label(
            self.form,
            text="Bienvenido",
            font=("Segoe UI", 28, "bold"),
            bg=PANEL,
            fg=WHITE
        ).pack(anchor="w", pady=(0, 22))

        tk.Frame(self.form, bg="#1e293b", height=1).pack(fill="x", pady=(0, 24))

        # CAMPO USUARIO
        tk.Label(
            self.form,
            text="Nombre de usuario",
            font=("Segoe UI", 9, "bold"),
            bg=PANEL,
            fg="#cbd5e1"
        ).pack(anchor="w", pady=(0, 8))

        self.user_input = RoundedInput(
            self.form,
            icon="♙",
            icon_color=BLUE,
            is_password=False,
            width=390,
            height=50,
            bg_parent=PANEL
        )
        self.user_input.pack(fill="x")
        self.user_entry = self.user_input.entry

        self.user_entry.bind("<FocusIn>", lambda e: self._on_user_focus())
        self.user_entry.bind("<FocusOut>", lambda e: self._on_user_unfocus())
        self.user_entry.bind("<KeyRelease>", lambda e: self._on_user_typing())

        # CAMPO CONTRASEÑA
        tk.Label(
            self.form,
            text="Contraseña",
            font=("Segoe UI", 9, "bold"),
            bg=PANEL,
            fg="#cbd5e1"
        ).pack(anchor="w", pady=(22, 8))

        self.pass_input = RoundedInput(
            self.form,
            icon="◆",
            icon_color=PURPLE,
            is_password=True,
            width=390,
            height=50,
            bg_parent=PANEL
        )
        self.pass_input.pack(fill="x")
        self.pass_entry = self.pass_input.entry
        self.pass_input.on_toggle_callback = self._on_toggle_password

        self.pass_entry.bind("<FocusIn>", lambda e: self._on_pass_focus())
        self.pass_entry.bind("<FocusOut>", lambda e: self._on_pass_unfocus())

        # BARRA INFORMATIVA
        self.info_frame = tk.Frame(self.form, bg=PANEL)
        self.info_frame.pack(fill="x", pady=(16, 0))

        tk.Label(
            self.info_frame,
            text="✦",
            font=("Segoe UI", 9),
            bg=PANEL,
            fg=PINK
        ).pack(side="left")

        tk.Label(
            self.info_frame,
            text="Sesión cifrada localmente",
            font=("Segoe UI", 8),
            bg=PANEL,
            fg=GRAY
        ).pack(side="left", padx=6)

        tk.Label(
            self.info_frame,
            text="● SEGURO",
            font=("Segoe UI", 8, "bold"),
            bg=PANEL,
            fg=GREEN
        ).pack(side="right")

        # MENSAJES DE ESTADO
        self.status_label = tk.Label(
            self.form,
            text="",
            font=("Segoe UI", 9, "bold"),
            bg=PANEL,
            fg=RED,
            wraplength=380
        )
        self.status_label.pack(pady=(14, 10))

        # BOTÓN INGRESAR
        self.login_btn = RoundedButton(
            self.form,
            text="INICIAR SESIÓN   →",
            command=self.login_action,
            width=390,
            height=52,
            bg_parent=PANEL
        )
        self.login_btn.pack(fill="x")

        # ATAJOS Y EVENTOS
        self.user_entry.bind("<Return>", lambda e: self.pass_entry.focus_set())
        self.pass_entry.bind("<Return>", lambda e: self.login_action())
        self.bind("<Motion>", self.on_mouse_move)

        self.user_entry.focus_set()

    def _centrar(self, ancho, alto):
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.winfo_screenheight() // 2) - (alto // 2)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

    def _on_user_focus(self):
        self.user_input.set_focus_style(True)
        self.cat_canvas.cover_eyes(False)
        if self.cat_canvas.mood == "error":
            self.cat_canvas.set_mood("normal")

    def _on_user_unfocus(self):
        self.user_input.set_focus_style(False)
        if self.cat_canvas.mood == "typing":
            self.cat_canvas.set_mood("normal")

    def _on_user_typing(self):
        self.cat_canvas.set_look_position(410, 310)
        if self.user_entry.get().strip():
            if self.cat_canvas.mood != "typing":
                self.cat_canvas.set_mood("typing")
        else:
            self.cat_canvas.set_mood("normal")

    def _on_pass_focus(self):
        self.pass_input.set_focus_style(True)
        if self.cat_canvas.mood == "error":
            self.cat_canvas.set_mood("normal")
        self.cat_canvas.cover_eyes(not self.show_password)

    def _on_pass_unfocus(self):
        self.pass_input.set_focus_style(False)
        if self.focus_get() != self.pass_entry:
            self.cat_canvas.cover_eyes(False)

    def _on_toggle_password(self, is_visible):
        self.show_password = is_visible
        self.cat_canvas.cover_eyes(not is_visible)
        if is_visible:
            self.cat_canvas.set_look_position(410, 410)

    def on_mouse_move(self, event):
        try:
            if not self.cat_canvas.winfo_exists():
                return

            x = event.x_root - self.cat_canvas.winfo_rootx()
            y = event.y_root - self.cat_canvas.winfo_rooty()

            self.cat_canvas.set_look_position(x, y)

        except tk.TclError:
            return

    # =================================================
    # AUTENTICACIÓN
    # =================================================

    def login_action(self):
        user = self.user_entry.get().strip()
        pwd = self.pass_entry.get()

        if not user or not pwd:
            self.status_label.configure(
                text="⚠  Completa todos los campos para continuar.",
                fg=RED
            )
            if not user:
                self.user_input.set_focus_style(False, error=True)
            if not pwd:
                self.pass_input.set_focus_style(False, error=True)
            self.cat_canvas.cover_eyes(False)
            self.cat_canvas.set_mood("error")
            return

        self.login_btn.set_state(False, "VERIFICANDO...")
        self.status_label.configure(
            text="Verificando credenciales...",
            fg=BLUE
        )
        self.update_idletasks()

        usuario_autenticado = None

        try:
            usuario_autenticado = self.auth.autenticar(
                user,
                pwd,
                self.usuarios
            )
        except Exception as error:
            self.login_btn.set_state(True, "INICIAR SESIÓN   →")
            self.status_label.configure(
                text="No se pudo completar la autenticación.",
                fg=RED
            )
            self.cat_canvas.cover_eyes(False)
            self.cat_canvas.set_mood("error")
            messagebox.showerror(
                "Error de autenticación",
                str(error),
                parent=self
            )
            return

        if usuario_autenticado:
            self.usuario_actual = usuario_autenticado
            self.user_input.set_focus_style(False, error=False)
            self.pass_input.set_focus_style(False, error=False)
            self.cat_canvas.cover_eyes(False)
            self.cat_canvas.set_mood("success")
            self.status_label.configure(
                text="✓  ¡Bienvenido! Accediendo al sistema...",
                fg=GREEN
            )
            self.after(650, self._abrir_panel_principal)
        else:
            self.login_btn.set_state(True, "INICIAR SESIÓN   →")
            self.pass_input.set_focus_style(True, error=True)
            self.cat_canvas.cover_eyes(False)
            self.cat_canvas.set_mood("error")
            self.status_label.configure(
                text="✕  Usuario o contraseña incorrectos.",
                fg=RED
            )
            self.pass_entry.delete(0, "end")
            self.pass_entry.focus_set()

    def _abrir_panel_principal(self):
        self.unbind("<Motion>")

        for tarea in self.cat_canvas.tk.call("after", "info"):
            informacion = self.cat_canvas.tk.call(
                "after", "info", tarea
            )

            comando = str(informacion[0])

            if comando.endswith((
                "smooth_tracking_loop",
                "animate_stars",
                "blink_animation",
                "open_eyes"
            )):
                self.cat_canvas.after_cancel(tarea)

        usuario = self.usuario_actual
        callback = self.on_success

        self.destroy()
        callback(usuario)

# =====================================================
# FUNCIÓN PRINCIPAL
# =====================================================

def main():
    from services.sesion_ui_service import sesion_valida

    repo = RepositorioJSON("data")
    InicializacionService(repo).inicializar()

    usuario_service = UsuarioService(repo)
    auth = AutenticacionService
    auditoria = AuditoriaService(repo.directorio)

    while True:
        sesion = {}

        def recibir_usuario(usuario):
            sesion["usuario"] = usuario

        login = LoginGatoApp(
            auth=auth,
            usuarios=usuario_service.obtener_usuarios(),
            on_success=recibir_usuario
        )

        login.mainloop()

        usuario_actual = sesion.get("usuario")

        if usuario_actual is None:
            break

        root_app = tk.Tk()

        if not sesion_valida(usuario_actual, repo.cargar()):
            root_app.withdraw()

            messagebox.showerror(
                "Acceso denegado",
                "Usuario inactivo o sin acceso autorizado.",
                parent=root_app
            )

            root_app.destroy()
            continue

        def registrar_sesion(accion):
            try:
                auditoria.registrar(
                    usuario_actual["usuario"],
                    "Autenticacion",
                    accion
                )
            except (ValueError, OSError) as error:
                messagebox.showwarning(
                    "Auditoria",
                    str(error),
                    parent=root_app
                )

        def cerrar_sesion():
            if messagebox.askyesno(
                "Cerrar sesion",
                "Deseas cerrar la sesion actual?",
                parent=root_app
            ):
                sesion["volver"] = True
                registrar_sesion("Cierre de sesion")
                root_app.destroy()

        def cerrar_programa():
            sesion["volver"] = False
            registrar_sesion("Cierre de sesion")
            root_app.destroy()

        App(
            root_app,
            repo,
            usuario_actual,
            al_cerrar_sesion=cerrar_sesion
        )

        try:
            existe = root_app.winfo_exists()
        except tk.TclError:
            existe = False

        if not existe:
            continue

        registrar_sesion("Inicio de sesion")

        root_app.protocol("WM_DELETE_WINDOW", cerrar_programa)
        root_app.mainloop()

        volver = sesion.get("volver", False)
        sesion.clear()
        usuario_actual = None

        if not volver:
            break


if __name__ == "__main__":
    main()
