from tkinter import ttk

# Paleta de colores de GATO
FONDO = "#F1F5F9"
SUPERFICIE = "#FFFFFF"
NAVEGACION = "#0F172A"
PRIMARIO = "#0F766E"
PRIMARIO_HOVER = "#115E59"
TEXTO = "#1E293B"
TEXTO_SECUNDARIO = "#64748B"
BORDE = "#CBD5E1"
ERROR = "#DC2626"
FONDO_SESION = "#E6F3F1"

FUENTE = ("Segoe UI", 10)
FUENTE_NEGRITA = ("Segoe UI", 10, "bold")
FUENTE_NAVEGACION = ("Segoe UI", 10, "bold")

PADDING_PESTANAS = (16, 15)


def aplicar_tema(ventana):

    ventana.configure(bg=FONDO)

    # Estilo general
    estilo = ttk.Style(ventana)
    estilo.theme_use("clam")

    estilo.configure(
        ".",
        font=FUENTE,
        background=FONDO,
        foreground=TEXTO
    )

    # Contenedores
    estilo.configure(
        "TFrame",
        background=FONDO
    )

    estilo.configure(
        "TLabel",
        background=FONDO,
        foreground=TEXTO,
        font=FUENTE
    )

    # Encabezado principal
    estilo.configure(
        "Encabezado.TFrame",
        background=SUPERFICIE
    )

    estilo.configure(
        "Acento.TFrame",
        background=PRIMARIO
    )

    estilo.configure(
        "Titulo.TLabel",
        background=SUPERFICIE,
        font=("Segoe UI", 26, "bold"),
        foreground=NAVEGACION
    )

    estilo.configure(
        "Subtitulo.TLabel",
        background=SUPERFICIE,
        font=FUENTE,
        foreground=TEXTO_SECUNDARIO
    )

    # Información de la sesión
    estilo.configure(
        "Sesion.TFrame",
        background=FONDO_SESION
    )

    estilo.configure(
        "Usuario.TLabel",
        background=FONDO_SESION,
        foreground=PRIMARIO,
        font=("Segoe UI", 12, "bold")
    )

    estilo.configure(
        "Rol.TLabel",
        background=FONDO_SESION,
        foreground=TEXTO,
        font=FUENTE
    )

    # Botones
    estilo.configure(
        "TButton",
        background=PRIMARIO,
        foreground=SUPERFICIE,
        font=FUENTE_NEGRITA,
        padding=(12, 7),
        borderwidth=0
    )

    estilo.map(
        "TButton",
        background=[
            ("disabled", BORDE),
            ("pressed", PRIMARIO_HOVER),
            ("active", PRIMARIO_HOVER)
        ],
        foreground=[
            ("disabled", TEXTO_SECUNDARIO),
            ("!disabled", SUPERFICIE)
        ]
    )

    # Campos de texto
    estilo.configure(
        "TEntry",
        fieldbackground=SUPERFICIE,
        foreground=TEXTO,
        bordercolor=BORDE,
        padding=7
    )

    # Listas desplegables
    estilo.configure(
        "TCombobox",
        fieldbackground=SUPERFICIE,
        foreground=TEXTO,
        padding=6
    )

    estilo.map(
        "TCombobox",
        fieldbackground=[
            ("readonly", SUPERFICIE)
        ]
    )

    # Barra de navegación
    estilo.configure(
        "TNotebook",
        background=NAVEGACION,
        borderwidth=0,
        tabmargins=(6, 6, 6, 6)
    )

    # Pestañas más amplias y centradas
    estilo.configure(
        "TNotebook.Tab",
        background=NAVEGACION,
        foreground="#CBD5E1",
        font=FUENTE_NAVEGACION,
        padding=PADDING_PESTANAS,
        borderwidth=0,
        expand=(0, 0, 0, 0),
        lightcolor=NAVEGACION,
        darkcolor=NAVEGACION,
        bordercolor=NAVEGACION,
        anchor="center"
    )

    # Mantener todas las pestañas alineadas
    estilo.map(
        "TNotebook.Tab",
        padding=[
            ("selected", PADDING_PESTANAS),
            ("!selected", PADDING_PESTANAS)
        ],
        expand=[
            ("selected", (0, 0, 0, 0)),
            ("!selected", (0, 0, 0, 0))
        ],
        background=[
            ("disabled", NAVEGACION),
            ("selected", PRIMARIO),
            ("active", "#334155"),
            ("!selected", NAVEGACION)
        ],
        foreground=[
            ("disabled", TEXTO_SECUNDARIO),
            ("selected", SUPERFICIE),
            ("active", SUPERFICIE),
            ("!selected", "#CBD5E1")
        ],
        lightcolor=[
            ("selected", PRIMARIO),
            ("active", "#334155"),
            ("!selected", NAVEGACION)
        ],
        darkcolor=[
            ("selected", PRIMARIO),
            ("active", "#334155"),
            ("!selected", NAVEGACION)
        ],
        bordercolor=[
            ("selected", PRIMARIO),
            ("active", "#334155"),
            ("!selected", NAVEGACION)
        ]
    )

    # Marcos con título
    estilo.configure(
        "TLabelframe",
        background=FONDO,
        bordercolor=BORDE,
        relief="solid"
    )

    estilo.configure(
        "TLabelframe.Label",
        background=FONDO,
        foreground=NAVEGACION,
        font=FUENTE_NEGRITA
    )

    # Tablas
    estilo.configure(
        "Treeview",
        background=SUPERFICIE,
        fieldbackground=SUPERFICIE,
        foreground=TEXTO,
        rowheight=30,
        borderwidth=0,
        font=FUENTE
    )

    estilo.configure(
        "Treeview.Heading",
        background=NAVEGACION,
        foreground=SUPERFICIE,
        font=FUENTE_NEGRITA,
        padding=8
    )

    estilo.map(
        "Treeview.Heading",
        background=[
            ("active", "#334155")
        ]
    )

    estilo.map(
        "Treeview",
        background=[
            ("selected", PRIMARIO)
        ],
        foreground=[
            ("selected", SUPERFICIE)
        ]
    )

    # Listas tradicionales de Tkinter
    ventana.option_add("*Listbox.background", SUPERFICIE)
    ventana.option_add("*Listbox.foreground", TEXTO)
    ventana.option_add("*Listbox.selectBackground", PRIMARIO)
    ventana.option_add("*Listbox.selectForeground", SUPERFICIE)
    ventana.option_add("*Listbox.font", FUENTE)


    # Estilos adicionales de formularios

    # Botones secundarios
    estilo.configure(
        "Secundario.TButton",
        background="#E2E8F0",
        foreground=NAVEGACION,
        font=FUENTE_NEGRITA,
        padding=(12, 7),
        borderwidth=0
    )

    estilo.map(
        "Secundario.TButton",
        background=[
            ("disabled", BORDE),
            ("pressed", "#94A3B8"),
            ("active", "#CBD5E1")
        ],
        foreground=[
            ("disabled", TEXTO_SECUNDARIO),
            ("!disabled", NAVEGACION)
        ]
    )

    # Botones de eliminacion
    estilo.configure(
        "Peligro.TButton",
        background="#B91C1C",
        foreground=SUPERFICIE,
        font=FUENTE_NEGRITA,
        padding=(12, 7),
        borderwidth=0
    )

    estilo.map(
        "Peligro.TButton",
        background=[
            ("disabled", BORDE),
            ("pressed", "#991B1B"),
            ("active", "#991B1B")
        ],
        foreground=[
            ("disabled", TEXTO_SECUNDARIO),
            ("!disabled", SUPERFICIE)
        ]
    )

    # Campos de entrada con foco visual
    estilo.map(
        "TEntry",
        bordercolor=[
            ("focus", PRIMARIO),
            ("!focus", BORDE)
        ],
        fieldbackground=[
            ("disabled", "#E2E8F0"),
            ("readonly", "#F8FAFC"),
            ("!disabled", SUPERFICIE)
        ]
    )

    # Listas desplegables
    estilo.map(
        "TCombobox",
        bordercolor=[
            ("focus", PRIMARIO),
            ("!focus", BORDE)
        ],
        fieldbackground=[
            ("disabled", "#E2E8F0"),
            ("readonly", SUPERFICIE)
        ]
    )

    return estilo


def ajustar_ventana(ventana, ancho, alto, minimo=None):
    ancho_disponible = max(1, ventana.winfo_screenwidth() - 40)
    alto_disponible = max(1, ventana.winfo_screenheight() - 100)

    ancho = min(ancho, ancho_disponible)
    alto = min(alto, alto_disponible)

    if minimo is not None:
        ventana.minsize(*minimo)
        ancho = max(ancho, minimo[0])
        alto = max(alto, minimo[1])

    ventana.geometry(f"{ancho}x{alto}")
    ventana.resizable(True, True)
