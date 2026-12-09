from tema_ui import aplicar_tema
import tkinter as tk
from tkinter import ttk, messagebox
from copy import deepcopy
from configuracion_ui import ConfiguracionTab
from modelos import Docente, Curso, Materia, Persona, Aula
from services.validacion_service import ValidacionService
from services.autenticacion_service import AutenticacionService
from services.aula_service import AulaService
from services.docente_service import DocenteService
from services.usuario_service import UsuarioService
from services.auditoria_service import AuditoriaService
from services.horario_service import HorarioService
from auditoria_ui import crear_pestana_auditoria
from horarios_ui import HorariosUI
from usuarios_ui import UsuariosFrame
from respaldo_ui import RespaldoFrame
from services.respaldo_service import RespaldoService
from pathlib import Path


class VentanaLogin:

    def __init__(self, root, auth, al_entrar):
        self.root = root
        self.auth = auth
        self.al_entrar = al_entrar

        root.title("GATO - Iniciar sesión")
        root.geometry("360x300")
        root.resizable(False, False)

        f = ttk.Frame(root, padding=20)
        f.pack(fill="both", expand=True)

        ttk.Label(
            f, text="GATO",
            font=("Segoe UI", 22, "bold")
        ).pack(pady=(0, 2))

        ttk.Label(
            f,
            text="Gestión Académica de Tiempos y Organización",
            foreground="gray"
        ).pack(pady=(0, 16))

        ttk.Label(f, text="Usuario:").pack(anchor="w")

        self.u = ttk.Entry(f)
        self.u.pack(fill="x", pady=(0, 8))

        ttk.Label(f, text="Contraseña:").pack(anchor="w")

        self.c = ttk.Entry(f, show="*")
        self.c.pack(fill="x", pady=(0, 12))

        ttk.Button(
            f, text="Entrar",
            command=self._entrar
        ).pack(fill="x")

        self.u.bind("<Return>", lambda e: self._entrar())
        self.c.bind("<Return>", lambda e: self._entrar())
        self.u.focus_set()

    def _entrar(self):

        if self.auth.validar(self.u.get(), self.c.get()):
            self.root.destroy()
            self.al_entrar()

        else:
            messagebox.showerror(
                "Error",
                "Usuario o contraseña incorrectos."
            )

            self.c.delete(0, "end")
            self.c.focus_set()


class App:

    def __init__(self, root, repo, usuario_actual, al_cerrar_sesion=None):

        self.root = root
        aplicar_tema(root)

        self.repo = repo
        self.auditoria = AuditoriaService(repo.directorio)
        self.usuario_actual = usuario_actual

        self.datos = repo.cargar()
        self.registros = []

        root.title(
            "GATO - Gestión Académica de Tiempos y Organización"
        )

        from tema_ui import ajustar_ventana
        ajustar_ventana(root, 1000, 600, (850, 540))

        # ==========================================
        # NUEVO ENCABEZADO PRINCIPAL
        # ==========================================

        encabezado = ttk.Frame(
            root,
            style="Encabezado.TFrame",
            padding=(18, 14)
        )

        encabezado.pack(fill="x", pady=(0, 8))

        # Barra decorativa
        acento = ttk.Frame(
            encabezado,
            style="Acento.TFrame",
            width=5
        )

        acento.pack(
            side="left",
            fill="y",
            padx=(0, 14)
        )

        # Información de la sesión
        sesion = ttk.Frame(
            encabezado,
            style="Sesion.TFrame",
            padding=(24, 10)
        )

        sesion.pack(
            side="right",
            padx=(12, 0)
        )

        ttk.Label(
            sesion,
            text=usuario_actual["usuario"],
            style="Usuario.TLabel",
            wraplength=180,
            justify="center"
        ).pack()

        ttk.Label(
            sesion,
            text=usuario_actual["rol"].capitalize(),
            style="Rol.TLabel"
        ).pack(pady=(3, 0))

        if al_cerrar_sesion is not None:
            ttk.Button(
                sesion,
                text="Cerrar sesion",
                style="Secundario.TButton",
                command=al_cerrar_sesion
            ).pack(pady=(8, 0))


        # Información del sistema
        informacion = ttk.Frame(
            encabezado,
            style="Encabezado.TFrame"
        )

        informacion.pack(
            side="left",
            fill="both",
            expand=True
        )

        ttk.Label(
            informacion,
            text="GATO",
            style="Titulo.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            informacion,
            text="Gestión Académica de Tiempos y Organización",
            style="Subtitulo.TLabel",
            wraplength=400
        ).pack(anchor="w", pady=(2, 0))

        # ==========================================
        # PESTAÑAS DEL SISTEMA
        # ==========================================

        self.tabs = ttk.Notebook(root)

        self.tabs.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(0, 10)
        )

        self._construir_menu(root)

    def _construir_menu(self, root):

        if self._tiene_permiso("gestionar_docentes"):

            self._tab_docentes()
            if self._tiene_permiso("gestionar_cursos"):
                self._tab_cursos()

            if self._tiene_permiso("gestionar_materias"):
                self._tab_catalogo_academico()

            if self._tiene_permiso("gestionar_aulas"):
                self._tab_aulas()

            if self._tiene_permiso("gestionar_configuracion"):
                self.configuracion_ui = ConfiguracionTab(self)

            if self._tiene_permiso("gestionar_horarios"):
                self.horarios_ui = HorariosUI(
                    self.tabs,
                    self.repo,
                    self.usuario_actual,
                    self._guardar_nuevos_datos
                )

            self._tab_listado()

            if self._tiene_permiso("gestionar_usuarios"):

                self.usuarios_ui = UsuariosFrame(
                    self.tabs,
                    self.repo,
                    self.usuario_actual,
                    self.auditoria,
                    al_actualizar=self._sincronizar_usuarios
                )

                self.tabs.add(
                    self.usuarios_ui,
                    text="Usuarios"
                )

            crear_pestana_auditoria(
                self.tabs,
                self.auditoria,
                self.usuario_actual
            )

            if self._tiene_permiso("gestionar_configuracion"):
                try:
                    servicio = RespaldoService(
                        self.repo,
                        Path.home() / "GATO-Respaldos"
                    )

                    self.tabs.add(
                        RespaldoFrame(
                            self.tabs,
                            servicio,
                            self.usuario_actual
                        ),
                        text="Respaldos"
                    )

                except (ValueError, OSError) as error:
                    messagebox.showwarning(
                        "Respaldos",
                        str(error),
                        parent=root
                    )

        elif self._tiene_permiso("consultar_horario"):

            self._vista_docente()

        else:

            messagebox.showerror(
                "Acceso denegado",
                "Tu usuario no tiene permisos para acceder al sistema.",
                parent=root
            )

            root.destroy()

    def _tiene_permiso(self, permiso):

        from services.sesion_ui_service import sesion_valida

        try:
            datos = self.repo.cargar()

            if not sesion_valida(self.usuario_actual, datos):
                return False

        except (ValueError, RuntimeError, OSError):
            return False

        return AutenticacionService.tiene_permiso(
            self.usuario_actual,
            permiso
        )

    # ==========================================
    # VISTA DEL DOCENTE
    # ==========================================

    def _vista_docente(self):

        pestaña = ttk.Frame(self.tabs, padding=15)

        self.tabs.add(pestaña, text="Mi horario")

        self.servicio_horario_docente = HorarioService(
            self.repo
        )

        self.docente_id_actual = self.usuario_actual.get(
            "docente_id"
        )

        ttk.Label(
            pestaña,
            text="Mi espacio académico",
            font=("Segoe UI", 18, "bold")
        ).pack(pady=(5, 10))

        self.lbl_nombre_docente = ttk.Label(
            pestaña,
            text="",
            font=("Segoe UI", 12)
        )

        self.lbl_nombre_docente.pack(pady=5)

        marco_materias = ttk.LabelFrame(
            pestaña,
            text="Mis materias asignadas",
            padding=10
        )

        marco_materias.pack(fill="x", pady=5)

        self.lbl_materias_docente = ttk.Label(
            marco_materias,
            text="",
            justify="left",
            wraplength=650
        )

        self.lbl_materias_docente.pack(anchor="w")

        self.lbl_estado_horario = ttk.Label(
            pestaña,
            text=""
        )

        self.lbl_estado_horario.pack(pady=5)

        ttk.Button(
            pestaña,
            text="Actualizar horario",
            command=self._refrescar_horario_docente
        ).pack(pady=5)

        marco_horario = ttk.LabelFrame(
            pestaña,
            text="Mi horario académico",
            padding=10
        )

        marco_horario.pack(
            fill="both",
            expand=True,
            pady=10
        )

        columnas = (
            "dia", "materia", "curso",
            "aula", "inicio", "fin"
        )

        self.tabla_horario_docente = ttk.Treeview(
            marco_horario,
            columns=columnas,
            show="headings",
            height=5
        )

        titulos = (
            "Día", "Materia", "Curso",
            "Aula", "Inicio", "Fin"
        )

        anchos = (90, 180, 75, 75, 65, 65)

        for columna, titulo, ancho in zip(
            columnas, titulos, anchos
        ):

            self.tabla_horario_docente.heading(
                columna, text=titulo
            )

            self.tabla_horario_docente.column(
                columna,
                width=ancho,
                minwidth=50,
                anchor="center"
            )

        barra = ttk.Scrollbar(
            marco_horario,
            orient="vertical",
            command=self.tabla_horario_docente.yview
        )

        self.tabla_horario_docente.configure(
            yscrollcommand=barra.set
        )

        barra.pack(side="right", fill="y")

        self.tabla_horario_docente.pack(
            side="left",
            fill="both",
            expand=True
        )

        self._refrescar_horario_docente()

    def _refrescar_horario_docente(self):

        if not hasattr(self, "tabla_horario_docente"):
            return

        # Limpiar informacion anterior antes de consultar.
        for elemento in self.tabla_horario_docente.get_children():
            self.tabla_horario_docente.delete(elemento)

        self.lbl_nombre_docente.config(text="")
        self.lbl_materias_docente.config(text="")
        self.lbl_estado_horario.config(text="")


        try:

            if not self._tiene_permiso("consultar_horario"):
                raise PermissionError(
                    "No tienes permisos para consultar horarios."
                )

            datos = self.repo.cargar()
            docente_id = self.usuario_actual.get("docente_id")

            docente = next(
                (
                    registro
                    for registro in datos["docentes"]
                    if registro["id"] == docente_id
                ),
                None
            )

            if docente is None:
                raise ValueError(
                    "No existe un docente asociado a tu usuario."
                )

            self.lbl_nombre_docente.config(
                text=f"Docente: {docente['nombre']}"
            )

            materias = {
                materia["codigo"]: materia["nombre"]
                for materia in datos["materias"]
            }

            materias_asignadas = []

            if self._tiene_permiso(
                "consultar_materias_asignadas"
            ):

                for asignacion in datos["asignaciones"]:

                    if asignacion["docente_id"] == docente_id:

                        codigo = asignacion["materia_codigo"]

                        materias_asignadas.append(
                            f"{codigo} - "
                            f"{materias.get(codigo, codigo)}"
                        )

            self.lbl_materias_docente.config(
                text=(
                    "\n".join(materias_asignadas)
                    if materias_asignadas
                    else "No hay materias disponibles."
                )
            )

            for elemento in self.tabla_horario_docente.get_children():
                self.tabla_horario_docente.delete(elemento)

            horarios = (
                self.servicio_horario_docente
                .consultar_por_docente(docente_id)
            )

            orden_dias = {
                "lunes": 0,
                "martes": 1,
                "miércoles": 2,
                "jueves": 3,
                "viernes": 4,
                "sábado": 5,
                "domingo": 6
            }

            horarios.sort(
                key=lambda horario: (
                    orden_dias.get(
                        horario["dia"].strip().lower(),
                        99
                    ),
                    horario["hora_inicio"]
                )
            )

            for horario in horarios:

                codigo_materia = horario["materia_codigo"]

                self.tabla_horario_docente.insert(
                    "",
                    "end",
                    values=(
                        horario["dia"],
                        materias.get(
                            codigo_materia,
                            codigo_materia
                        ),
                        horario["curso_codigo"],
                        horario["aula_codigo"],
                        horario["hora_inicio"],
                        horario["hora_fin"]
                    )
                )

            self.lbl_estado_horario.config(
                text=(
                    f"Total de clases asignadas: {len(horarios)}"
                    if horarios
                    else "Todavía no tienes horarios asignados."
                )
            )

        except (
            ValueError,
            PermissionError,
            RuntimeError,
            OSError
        ) as error:

            for elemento in self.tabla_horario_docente.get_children():
                self.tabla_horario_docente.delete(elemento)

            self.lbl_nombre_docente.config(text="")
            self.lbl_materias_docente.config(text="")

            self.lbl_estado_horario.config(
                text="No se pudo consultar el horario."
            )

            messagebox.showerror(
                "Error de consulta",
                str(error)
            )

    # ==========================================
    # GESTIÓN DE DOCENTES
    # ==========================================

    def _tab_docentes(self):

        f = ttk.Frame(self.tabs, padding=10)
        self.tabs.add(f, text="Docentes")

        ttk.Label(f, text="Nombre:").grid(
            row=0, column=0, sticky="w", pady=4
        )

        self.d_nombre = ttk.Entry(f, width=30)

        self.d_nombre.grid(
            row=0, column=1, sticky="ew", pady=4
        )

        ttk.Label(f, text="Identificación:").grid(
            row=1, column=0, sticky="w", pady=4
        )

        self.d_ident = ttk.Entry(f, width=30)

        self.d_ident.grid(
            row=1, column=1, sticky="ew", pady=4
        )

        ttk.Label(f, text="Materias disponibles:").grid(
            row=2, column=0, sticky="nw", pady=4
        )

        self.d_materias = tk.Listbox(
            f,
            selectmode=tk.MULTIPLE,
            exportselection=False,
            height=8
        )

        self.d_materias.grid(
            row=2, column=1, sticky="ew", pady=4
        )

        self.d_materias_codigos = []

        ttk.Label(
            f,
            text="Selecciona una o varias materias."
        ).grid(
            row=3, column=1, sticky="w", pady=4
        )

        ttk.Button(
            f,
            text="Registrar docente",
            command=self._registrar_docente
        ).grid(
            row=4,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=8
        )

        f.columnconfigure(1, weight=1)

        self._actualizar_materias_docente()

    def _registrar_docente(self):

        if not self._tiene_permiso("gestionar_docentes"):
            return


        nombre = self.d_nombre.get().strip()
        identificacion = self.d_ident.get().strip()

        materias = [
            self.d_materias_codigos[indice]
            for indice in self.d_materias.curselection()
        ]

        if not nombre or not identificacion:

            messagebox.showwarning(
                "Datos incompletos",
                "Debes completar el nombre y la identificación."
            )

            return

        if not Persona.ident_valida(identificacion):

            messagebox.showwarning(
                "Identificación inválida",
                "Ingresa una cédula ecuatoriana válida de 10 dígitos."
            )

            return

        if not materias:

            messagebox.showwarning(
                "Materias",
                "Debes seleccionar al menos una materia."
            )

            return

        try:

            nuevos_datos = DocenteService.registrar_docente(
                self.datos,
                nombre,
                identificacion,
                materias
            )

            if self._guardar_nuevos_datos(nuevos_datos):

                self.d_nombre.delete(0, "end")
                self.d_ident.delete(0, "end")

                self.d_materias.selection_clear(0, "end")

                messagebox.showinfo(
                    "Registro exitoso",
                    "Docente y materias registrados correctamente."
                )

        except ValueError as error:

            messagebox.showerror(
                "Error de registro",
                str(error)
            )

        if not self._tiene_permiso("gestionar_docentes"):
            return

    def _actualizar_materias_docente(self):

        if not hasattr(self, "d_materias"):
            return

        seleccionadas = {
            self.d_materias_codigos[indice]
            for indice in self.d_materias.curselection()
        }

        self.d_materias.delete(0, "end")
        self.d_materias_codigos = []

        for materia in self.datos.get("materias", []):

            codigo = materia["codigo"]
            nombre = materia["nombre"]

            self.d_materias_codigos.append(codigo)

            self.d_materias.insert(
                "end",
                f"{codigo} - {nombre}"
            )

            if codigo in seleccionadas:
                self.d_materias.selection_set("end")

    # ==========================================
    # GESTIÓN DE CURSOS
    # ==========================================

    def _tab_cursos(self):

        f = ttk.Frame(self.tabs, padding=10)
        self.tabs.add(f, text="Cursos")

        ttk.Label(
            f,
            text="Código del curso\n(opcional):",
            justify="left"
        ).grid(
            row=0, column=0, sticky="nw", pady=4
        )

        self.c_codigo = ttk.Entry(f, width=30)

        self.c_codigo.grid(
            row=0, column=1, sticky="ew", pady=4
        )

        ttk.Label(f, text="Nivel:").grid(
            row=1, column=0, sticky="w", pady=4
        )

        self.c_nivel = ttk.Combobox(
            f,
            values=[
                "1er nivel",
                "2do nivel",
                "3er nivel"
            ],
            state="readonly"
        )

        self.c_nivel.current(0)

        self.c_nivel.grid(
            row=1, column=1, sticky="ew", pady=4
        )

        ttk.Label(f, text="Paralelo:").grid(
            row=2, column=0, sticky="w", pady=4
        )

        self.c_par = ttk.Combobox(
            f,
            values=["A", "B", "C"],
            state="readonly"
        )

        self.c_par.current(0)

        self.c_par.grid(
            row=2, column=1, sticky="ew", pady=4
        )

        ttk.Label(
            f, text="Cantidad de estudiantes:"
        ).grid(
            row=3, column=0, sticky="w", pady=4
        )

        self.c_cantidad = ttk.Entry(f, width=30)

        self.c_cantidad.grid(
            row=3, column=1, sticky="ew", pady=4
        )

        ttk.Label(
            f,
            text="Si dejas el código vacío, se generará automáticamente.",
            foreground="gray"
        ).grid(
            row=4,
            column=0,
            columnspan=2,
            sticky="w",
            pady=(0, 6)
        )

        ttk.Button(
            f,
            text="Registrar curso",
            command=self._registrar_curso
        ).grid(
            row=5,
            column=0,
            columnspan=2,
            pady=10
        )

        ttk.Button(
            f,
            text="Actualizar cantidad de estudiantes",
            style="Secundario.TButton",
            command=self._actualizar_cantidad_curso
        ).grid(
            row=6,
            column=0,
            columnspan=2,
            pady=5
        )

        ttk.Label(
            f,
            text="Para actualizar un curso, ingresa su código "
                 "y la nueva cantidad de estudiantes.",
            foreground="gray",
            wraplength=450
        ).grid(
            row=7,
            column=0,
            columnspan=2,
            pady=5
        )

        f.columnconfigure(1, weight=1)

    def _registrar_curso(self):

        if not self._tiene_permiso("gestionar_cursos"):
            return

        codigo = self.c_codigo.get().strip()
        nivel = self.c_nivel.get()
        paralelo = self.c_par.get()
        cantidad = self.c_cantidad.get().strip()

        if not nivel or not paralelo:

            messagebox.showwarning(
                "Datos incompletos",
                "Debes seleccionar el nivel y el paralelo."
            )

            return

        try:

            cantidad = int(cantidad)

            if cantidad <= 0:
                raise ValueError

        except ValueError:

            messagebox.showerror(
                "Cantidad inválida",
                "La cantidad de estudiantes debe ser "
                "un número entero mayor que cero."
            )

            return

        curso = Curso(
            codigo,
            nivel,
            paralelo,
            cantidad
        )

        nuevos_datos = deepcopy(self.datos)

        nuevos_datos["cursos"].append(
            curso.a_diccionario()
        )

        if self._guardar_nuevos_datos(nuevos_datos):

            self.c_codigo.delete(0, "end")
            self.c_cantidad.delete(0, "end")

            messagebox.showinfo(
                "Registro exitoso",
                "Curso registrado correctamente."
            )

    def _actualizar_cantidad_curso(self):

        if not self._tiene_permiso("gestionar_cursos"):
            return

        codigo = self.c_codigo.get().strip()
        cantidad = self.c_cantidad.get().strip()

        if not codigo:

            messagebox.showwarning(
                "Código obligatorio",
                "Ingresa el código del curso que deseas actualizar."
            )

            return

        try:

            cantidad = int(cantidad)

            if cantidad <= 0:
                raise ValueError

        except ValueError:

            messagebox.showerror(
                "Cantidad inválida",
                "La cantidad de estudiantes debe ser "
                "un número entero mayor que cero."
            )

            return

        nuevos_datos = deepcopy(self.datos)

        curso = next(
            (
                curso
                for curso in nuevos_datos["cursos"]
                if curso["codigo"].strip().casefold()
                == codigo.casefold()
            ),
            None
        )

        if curso is None:

            messagebox.showerror(
                "Curso inexistente",
                f"No existe un curso con el código {codigo}."
            )

            return

        if curso.get("cantidad_estudiantes") == cantidad:

            messagebox.showinfo(
                "Sin cambios",
                "El curso ya tiene registrada esa cantidad."
            )

            return

        confirmar = messagebox.askyesno(
            "Confirmar actualización",
            f"¿Deseas actualizar el curso {curso['codigo']} "
            f"a {cantidad} estudiantes?"
        )

        if not confirmar:
            return

        curso["cantidad_estudiantes"] = cantidad

        if self._guardar_nuevos_datos(nuevos_datos):

            self.c_codigo.delete(0, "end")
            self.c_cantidad.delete(0, "end")

            messagebox.showinfo(
                "Actualización exitosa",
                "La cantidad de estudiantes se actualizó correctamente."
            )

    # ==========================================
    # GESTIÓN DE MATERIAS
    # ==========================================

    def _tab_catalogo_academico(self):
        """Integra el catálogo actual sin modificar los otros módulos."""
        if not self._tiene_permiso("gestionar_materias"):
            return

        # Si este módulo falla, conservar las demás pestañas del sistema.
        componentes_anteriores = set(self.tabs.winfo_children())
        try:
            self._tab_materias()
        except Exception as error:
            # Limpiar únicamente los componentes nuevos del catálogo.
            for componente in self.tabs.winfo_children():
                if componente not in componentes_anteriores:
                    componente.destroy()
            self.catalogo_academico = None
            panel = ttk.Frame(self.tabs, padding=20)
            self.tabs.add(panel, text="Materias")
            ttk.Label(
                panel,
                text="No se pudo iniciar el catálogo académico.",
                font=("Segoe UI", 12, "bold")
            ).pack(anchor="w", pady=(0, 8))
            ttk.Label(
                panel,
                text=f"{type(error).__name__}: {error}",
                wraplength=650,
                justify="left"
            ).pack(anchor="w")

    def _tab_materias(self):
        from catalogo_academico_ui import CatalogoAcademicoUI

        self.catalogo_academico = CatalogoAcademicoUI(
            self.tabs, self
        )

        self.tabs.add(
            self.catalogo_academico,
            text="Materias"
        )

        self.tabs.bind(
            "<<NotebookTabChanged>>",
            lambda evento: self.catalogo_academico.refrescar(),
            add="+"
        )

    # Se conserva el formulario anterior como referencia, pero el menú
    # utiliza el catálogo para no omitir la gestión por carrera y facultad.
    def _tab_materias_legacy(self):

        f = ttk.Frame(self.tabs, padding=10)

        self.tabs.add(f, text="Materias")

        ttk.Label(
            f, text="Código de la materia:"
        ).grid(
            row=0, column=0, sticky="w", pady=4
        )

        self.m_codigo = ttk.Entry(f, width=30)

        self.m_codigo.grid(
            row=0, column=1, sticky="ew", pady=4
        )

        ttk.Label(
            f, text="Nombre de la materia:"
        ).grid(
            row=1, column=0, sticky="w", pady=4
        )

        self.m_nombre = ttk.Entry(f, width=30)

        self.m_nombre.grid(
            row=1, column=1, sticky="ew", pady=4
        )

        ttk.Button(
            f,
            text="Registrar materia",
            command=self._registrar_materia
        ).grid(
            row=2,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=8
        )

        f.columnconfigure(1, weight=1)

    def _registrar_materia(self):

        codigo = self.m_codigo.get().strip()
        nombre = self.m_nombre.get().strip()

        if not codigo or not nombre:

            messagebox.showwarning(
                "Datos incompletos",
                "Debes completar el código y el nombre de la materia."
            )

            return

        materia = Materia(codigo, nombre)

        nuevos_datos = deepcopy(self.datos)

        nuevos_datos["materias"].append({
            "codigo": materia.codigo,
            "nombre": materia.nombre
        })

        if self._guardar_nuevos_datos(nuevos_datos):

            self.m_codigo.delete(0, "end")
            self.m_nombre.delete(0, "end")

            messagebox.showinfo(
                "Registro exitoso",
                "Materia registrada correctamente."
            )

        if not self._tiene_permiso("gestionar_materias"):
            return

    # ==========================================
    # GESTIÓN DE AULAS
    # ==========================================

    def _tab_aulas(self):

        f = ttk.Frame(self.tabs, padding=15)
        self.tabs.add(f, text="Aulas")

        self.aula_codigo_actual = None

        ttk.Label(
            f,
            text="Gestión de aulas",
            font=("Segoe UI", 14, "bold")
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            pady=10
        )

        campos = [
            ("Código:", "a_codigo"),
            ("Nombre:", "a_nombre"),
            ("Capacidad:", "a_capacidad")
        ]

        for fila, (texto, atributo) in enumerate(campos, 1):

            ttk.Label(f, text=texto).grid(
                row=fila,
                column=0,
                sticky="w",
                pady=5
            )

            entrada = ttk.Entry(f)

            entrada.grid(
                row=fila,
                column=1,
                sticky="ew"
            )

            setattr(self, atributo, entrada)

        ttk.Label(f, text="Tipo:").grid(
            row=4, column=0, sticky="w"
        )

        self.a_tipo = ttk.Combobox(
            f,
            state="readonly",
            values=["Normal", "Laboratorio"]
        )

        self.a_tipo.grid(
            row=4, column=1, sticky="ew"
        )

        self.a_tipo.current(0)

        botones = ttk.Frame(f)

        botones.grid(
            row=5,
            column=0,
            columnspan=2,
            pady=10
        )

        for texto, accion in [
            ("Registrar", self._registrar_aula),
            ("Actualizar", self._editar_aula),
            ("Eliminar", self._eliminar_aula),
            ("Limpiar", self._limpiar_aula)
        ]:

            ttk.Button(
                botones,
                text=texto,
                style=(
                    "Peligro.TButton"
                    if texto == "Eliminar"
                    else "Secundario.TButton"
                    if texto in ("Actualizar", "Limpiar")
                    else "TButton"
                ),
                command=accion
            ).pack(side="left", padx=5)

        columnas = (
            "codigo",
            "nombre",
            "capacidad",
            "tipo"
        )

        self.tabla_aulas = ttk.Treeview(
            f,
            columns=columnas,
            show="headings",
            selectmode="browse",
            height=7
        )

        for col, titulo, ancho in zip(
            columnas,
            ("Código", "Nombre", "Capacidad", "Tipo"),
            (100, 220, 90, 120)
        ):

            self.tabla_aulas.heading(col, text=titulo)
            self.tabla_aulas.column(col, width=ancho)

        self.tabla_aulas.grid(
            row=6,
            column=0,
            columnspan=2,
            sticky="nsew"
        )

        self.tabla_aulas.bind(
            "<<TreeviewSelect>>",
            self._seleccionar_aula
        )

        f.columnconfigure(1, weight=1)
        f.rowconfigure(6, weight=1)

        self._refrescar_aulas()

    # ==========================================
    # LISTADO GENERAL
    # ==========================================

    def _tab_listado(self):

        f = ttk.Frame(self.tabs, padding=10)

        self.tabs.add(f, text="Listado")

        self.lista = tk.Listbox(f, height=18)

        self.lista.pack(
            fill="both",
            expand=True
        )

        ttk.Button(
            f,
            text="Eliminar seleccionado",
            style="Peligro.TButton",
            command=self._eliminar
        ).pack(
            fill="x",
            pady=(8, 0)
        )

        self._refrescar()

    def _refrescar(self):

        self.lista.delete(0, "end")
        self.registros = []

        for indice, docente in enumerate(
            self.datos["docentes"]
        ):

            docente_id = docente.get("id")

            codigos_materias = [
                asignacion["materia_codigo"]
                for asignacion in self.datos["asignaciones"]
                if asignacion["docente_id"] == docente_id
            ]

            objeto = Docente(
                docente["nombre"],
                docente["identificacion"],
                codigos_materias
            )

            self.lista.insert(
                "end",
                objeto.describir()
            )

            self.registros.append(
                ("docentes", indice)
            )

        for indice, curso in enumerate(
            self.datos["cursos"]
        ):

            objeto = Curso(
                curso["codigo"],
                curso["nivel"],
                curso["paralelo"],
                curso.get("cantidad_estudiantes")
            )

            self.lista.insert(
                "end",
                objeto.describir()
            )

            self.registros.append(
                ("cursos", indice)
            )

        for indice, materia in enumerate(
            self.datos["materias"]
        ):

            objeto = Materia(
                materia["codigo"],
                materia["nombre"]
            )

            self.lista.insert(
                "end",
                objeto.describir()
            )

            self.registros.append(
                ("materias", indice)
            )

        if self._tiene_permiso("gestionar_aulas"):

            for indice, aula in enumerate(
                self.datos["aulas"]
            ):

                objeto = Aula(
                    aula["codigo"],
                    aula["nombre"],
                    aula["capacidad"],
                    aula["tipo"]
                )

                self.lista.insert(
                    "end",
                    objeto.describir()
                )

                self.registros.append(
                    ("aulas", indice)
                )

    def _eliminar(self):

        seleccion = self.lista.curselection()

        if not seleccion:

            messagebox.showwarning(
                "Selección",
                "Selecciona un registro para eliminar."
            )

            return

        posicion = seleccion[0]
        entidad, indice = self.registros[posicion]

        permisos_entidades = {
            "docentes": "gestionar_docentes",
            "cursos": "gestionar_cursos",
            "materias": "gestionar_materias",
            "aulas": "gestionar_aulas"
        }

        permiso = permisos_entidades.get(entidad)

        if permiso is None or not self._tiene_permiso(permiso):

            messagebox.showerror(
                "Acceso denegado",
                "No tienes permisos para eliminar este registro."
            )

            return

        nuevos_datos = deepcopy(self.datos)

        registro = nuevos_datos[entidad][indice]

        try:

            if entidad == "docentes":

                docente_id = registro.get("id")

                if docente_id:

                    usuarios = UsuarioService(
                        self.repo
                    ).listar_usuarios()

                    for usuario in usuarios:

                        if usuario.get("docente_id") == docente_id:

                            raise ValueError(
                                "No puedes eliminar un docente "
                                "que tiene una cuenta de usuario asociada."
                            )

                    nuevos_datos["asignaciones"] = [
                        asignacion
                        for asignacion in nuevos_datos["asignaciones"]
                        if asignacion.get("docente_id") != docente_id
                    ]

            elif entidad == "materias":

                codigo = registro["codigo"]

                for asignacion in nuevos_datos["asignaciones"]:

                    if asignacion.get("materia_codigo") == codigo:

                        raise ValueError(
                            "No puedes eliminar una materia "
                            "que está asignada a un docente."
                        )

            confirmar = messagebox.askyesno(
                "Confirmar eliminación",
                "¿Estás seguro de que deseas eliminar este registro?"
            )

            if not confirmar:
                return

            nuevos_datos[entidad].pop(indice)

            if self._guardar_nuevos_datos(nuevos_datos):

                messagebox.showinfo(
                    "Eliminación exitosa",
                    "El registro fue eliminado correctamente."
                )

        except (ValueError, RuntimeError, OSError) as error:

            messagebox.showerror(
                "Error de eliminación",
                str(error)
            )

    # ==========================================
    # ALMACENAMIENTO Y AUDITORÍA
    # ==========================================

    def _sincronizar_usuarios(self):

        self.datos["usuarios"] = self.repo.cargar_usuarios()

    def _guardar_nuevos_datos(self, nuevos_datos):

        permisos = (
            "gestionar_docentes",
            "gestionar_cursos",
            "gestionar_materias",
            "gestionar_aulas",
            "gestionar_configuracion",
            "gestionar_horarios"
        )

        if not any(self._tiene_permiso(p) for p in permisos):
            return False



        try:

            antes = self.repo.cargar()

            nuevos_datos = deepcopy(nuevos_datos)

            # Conservar los usuarios actuales
            nuevos_datos["usuarios"] = deepcopy(
                antes.get("usuarios", [])
            )

            ValidacionService.validar_datos(nuevos_datos)

            self.repo.guardar(nuevos_datos)

            self.datos = nuevos_datos

            try:

                self.auditoria.registrar_cambios(
                    self.usuario_actual["usuario"],
                    antes,
                    nuevos_datos
                )

            except (ValueError, OSError, RuntimeError) as error:

                messagebox.showwarning(
                    "Auditoría",
                    f"Datos guardados, pero historial incompleto: {error}"
                )

            self._actualizar_materias_docente()
            self._refrescar()

            if hasattr(self, "tabla_aulas"):

                self._refrescar_aulas()
                self._limpiar_aula()

            if hasattr(self, "horarios_ui"):

                self.horarios_ui.refrescar()

            if hasattr(self, "usuarios_ui"):

                try:

                    self.usuarios_ui._actualizar()

                except (
                    ValueError,
                    RuntimeError,
                    OSError,
                    PermissionError
                ) as error:

                    messagebox.showwarning(
                        "Usuarios",
                        "Datos guardados, pero no se pudo "
                        f"actualizar la interfaz: {error}"
                    )

            return True

        except (ValueError, RuntimeError, OSError) as error:

            messagebox.showerror(
                "Error al guardar",
                str(error)
            )

            return False

    # ==========================================
    # OPERACIONES DE AULAS
    # ==========================================

    def _registrar_aula(self):

        if not self._tiene_permiso("gestionar_aulas"):
            return

        try:

            nuevos = AulaService.registrar_aula(
                self.datos,
                self.a_codigo.get(),
                self.a_nombre.get(),
                self.a_capacidad.get(),
                self.a_tipo.get()
            )

            if self._guardar_nuevos_datos(nuevos):

                self._limpiar_aula()

                messagebox.showinfo(
                    "Registro",
                    "Aula registrada."
                )

        except ValueError as error:

            messagebox.showerror(
                "Error",
                str(error)
            )

    def _refrescar_aulas(self):

        for elemento in self.tabla_aulas.get_children():

            self.tabla_aulas.delete(elemento)

        for aula in AulaService.listar_aulas(self.datos):

            self.tabla_aulas.insert(
                "",
                "end",
                values=(
                    aula["codigo"],
                    aula["nombre"],
                    aula["capacidad"],
                    aula["tipo"]
                )
            )

    def _seleccionar_aula(self, evento=None):

        seleccion = self.tabla_aulas.selection()

        if not seleccion:
            return

        valores = self.tabla_aulas.item(
            seleccion[0],
            "values"
        )

        aula = AulaService.buscar_aula(
            self.datos,
            valores[0]
        )

        if aula is None:
            return

        self.aula_codigo_actual = aula["codigo"]

        self.a_codigo.configure(state="normal")

        for entrada, clave in [
            (self.a_codigo, "codigo"),
            (self.a_nombre, "nombre"),
            (self.a_capacidad, "capacidad")
        ]:

            entrada.delete(0, "end")
            entrada.insert(0, aula[clave])

        self.a_codigo.configure(state="readonly")

        self.a_tipo.set(aula["tipo"])

    def _limpiar_aula(self):

        self.aula_codigo_actual = None

        self.a_codigo.configure(state="normal")

        for entrada in (
            self.a_codigo,
            self.a_nombre,
            self.a_capacidad
        ):

            entrada.delete(0, "end")

        self.a_tipo.current(0)

        seleccion = self.tabla_aulas.selection()

        if seleccion:
            self.tabla_aulas.selection_remove(*seleccion)

    def _editar_aula(self):

        if not self._tiene_permiso("gestionar_aulas"):
            return

        if self.aula_codigo_actual is None:

            messagebox.showwarning(
                "Selección",
                "Selecciona un aula."
            )

            return

        try:

            nuevos = AulaService.editar_aula(
                self.datos,
                self.aula_codigo_actual,
                self.a_nombre.get(),
                self.a_capacidad.get(),
                self.a_tipo.get()
            )

            if self._guardar_nuevos_datos(nuevos):

                self._limpiar_aula()

                messagebox.showinfo(
                    "Actualización",
                    "Aula actualizada."
                )

        except ValueError as error:

            messagebox.showerror(
                "Error",
                str(error)
            )

    def _eliminar_aula(self):

        if not self._tiene_permiso("gestionar_aulas"):
            return

        if self.aula_codigo_actual is None:

            messagebox.showwarning(
                "Selección",
                "Selecciona un aula."
            )

            return

        if not messagebox.askyesno(
            "Confirmar",
            "¿Eliminar el aula?"
        ):

            return

        try:

            nuevos = AulaService.eliminar_aula(
                self.datos,
                self.aula_codigo_actual
            )

            if self._guardar_nuevos_datos(nuevos):

                self._limpiar_aula()

                messagebox.showinfo(
                    "Eliminación",
                    "Aula eliminada."
                )

        except ValueError as error:

            messagebox.showerror(
                "Error",
                str(error)
            )
