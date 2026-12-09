from horario_grafico_ui import HorarioGraficoUI
import tkinter as tk
from tkinter import ttk, messagebox


from services.configuracion_service import ConfiguracionService
from planificacion_automatica_ui import abrir_planificacion
from services.horario_service import HorarioService
from services.autenticacion_service import AutenticacionService


class HorariosUI:

    def __init__(self, tabs, repo, usuario_actual,guardar_datos):

        self.repo = repo
        self.usuario_actual = usuario_actual
        self.servicio = HorarioService(repo)
        self.guardar_datos = guardar_datos

        self.horario_actual = None

        if not AutenticacionService.tiene_permiso(
            usuario_actual, "gestionar_horarios"
        ):
            raise PermissionError("No tienes permisos para gestionar horarios.")

        self.frame = ttk.Frame(tabs, padding=10)

        tabs.add(self.frame, text="Horarios")

        self._crear_interfaz()
        self.refrescar()

        self.frame.bind("<Visibility>", self._al_mostrar)

    def _crear_interfaz(self):

        ttk.Label(
            self.frame,
            text="Planificación manual de horarios",
            font=("Segoe UI", 14, "bold")
        ).pack(pady=(0, 10))

        formulario = ttk.LabelFrame(
            self.frame,
            text="Datos del horario",
            padding=10
        )

        formulario.pack(fill="x")

        campos = [
            ("Docente:", "docente"),
            ("Materia:", "materia"),
            ("Curso:", "curso"),
            ("Aula:", "aula"),
            ("Día:", "dia"),
            ("Hora inicio:", "hora_inicio"),
            ("Hora fin:", "hora_fin")
        ]

        self.campos = {}

        for indice, (texto, clave) in enumerate(campos):

            fila = indice // 2
            columna = (indice % 2) * 2

            ttk.Label(
                formulario,
                text=texto
            ).grid(
                row=fila,
                column=columna,
                sticky="w",
                padx=5,
                pady=5
            )

            if clave in ("hora_inicio", "hora_fin"):

                entrada = ttk.Entry(
                    formulario,
                    width=22
                )

            else:

                entrada = ttk.Combobox(
                    formulario,
                    state="readonly",
                    width=22
                )

            entrada.grid(
                row=fila,
                column=columna + 1,
                sticky="ew",
                padx=5,
                pady=5
            )

            self.campos[clave] = entrada

        formulario.columnconfigure(1, weight=1)
        formulario.columnconfigure(3, weight=1)

        self.campos["docente"].bind(
            "<<ComboboxSelected>>",
            self._actualizar_materias
        )

        ttk.Label(
            formulario,
            text="Formato de hora: HH:MM",
            foreground="gray"
        ).grid(
            row=3,
            column=2,
            columnspan=2,
            sticky="w"
        )

        botones = ttk.Frame(self.frame)
        botones.pack(pady=10)

        self.botones = {}

        acciones = {
            "Registrar": self._registrar,
            "Editar": self._editar,
            "Eliminar": self._eliminar
        }

        for texto, accion in acciones.items():

            boton = ttk.Button(
                botones,
                text=texto,
                command=accion
            )

            boton.pack(side="left", padx=4)

            self.botones[texto] = boton

        ttk.Button(
            botones,
            text="Limpiar",
            command=self._limpiar
        ).pack(side="left", padx=4)

        ttk.Button(
            botones,
            text="Actualizar",
            command=self.refrescar
        ).pack(side="left", padx=4)

        ttk.Button(botones, text="Generar automáticamente", command=self._abrir_automatica).pack(side="left", padx=4)

        ttk.Button(
            botones,
            text="Vista semanal",
            command=self._abrir_vista_semanal
        ).pack(side="left", padx=4)

        contenedor = ttk.Frame(self.frame)
        contenedor.pack(fill="both", expand=True)

        columnas = (
            "docente",
            "materia",
            "curso",
            "aula",
            "dia",
            "inicio",
            "fin"
        )

        self.tabla = ttk.Treeview(
            contenedor,
            columns=columnas,
            show="headings",
            selectmode="browse",
            height=7
        )

        titulos = (
            "Docente",
            "Materia",
            "Curso",
            "Aula",
            "Día",
            "Inicio",
            "Fin"
        )

        anchos = (100, 100, 85, 85, 85, 65, 65)

        for columna, titulo, ancho in zip(
            columnas, titulos, anchos
        ):

            self.tabla.heading(columna, text=titulo)

            self.tabla.column(
                columna,
                width=ancho,
                minwidth=50,
                anchor="center"
            )

        barra = ttk.Scrollbar(
            contenedor,
            orient="vertical",
            command=self.tabla.yview
        )

        self.tabla.configure(
            yscrollcommand=barra.set
        )

        barra.pack(side="right", fill="y")

        self.tabla.pack(
            side="left",
            fill="both",
            expand=True
        )

        self.tabla.bind(
            "<<TreeviewSelect>>",
            self._seleccionar
        )

    def refrescar(self):

        try:

            self.datos = self.repo.cargar()

            self.campos["docente"]["values"] = [
                docente["id"]
                for docente in self.datos["docentes"]
            ]

            self.campos["curso"]["values"] = [
                curso["codigo"]
                for curso in self.datos["cursos"]
            ]

            self.campos["aula"]["values"] = [
                aula["codigo"]
                for aula in self.datos["aulas"]
            ]

            configuracion = (
                ConfiguracionService.obtener_configuracion(
                    self.datos
                )
            )

            self.campos["dia"]["values"] = (
                configuracion.get("dias", [])
            )

            self._limpiar()

            for elemento in self.tabla.get_children():
                self.tabla.delete(elemento)

            for horario in self.datos.get("horarios", []):

                self.tabla.insert(
                    "",
                    "end",
                    iid=horario["id"],
                    values=(
                        horario["docente_id"],
                        horario["materia_codigo"],
                        horario["curso_codigo"],
                        horario["aula_codigo"],
                        horario["dia"],
                        horario["hora_inicio"],
                        horario["hora_fin"]
                    )
                )

            ventana = getattr(self, "ventana_semanal", None)

            if ventana is not None and ventana.winfo_exists():
                ventana.refrescar()

        except (ValueError, RuntimeError, OSError) as error:

            messagebox.showerror(
                "Error de horarios",
                str(error),
                parent=self.frame
            )

    def _actualizar_materias(self, evento=None):

        docente_id = self.campos["docente"].get()

        materias = [
            asignacion["materia_codigo"]
            for asignacion in self.datos["asignaciones"]
            if asignacion["docente_id"] == docente_id
        ]

        self.campos["materia"]["values"] = materias

        self.campos["materia"].set("")

    def _seleccionar(self, evento=None):

        seleccion = self.tabla.selection()

        if not seleccion:
            return

        self.horario_actual = seleccion[0]

        valores = self.tabla.item(
            self.horario_actual,
            "values"
        )

        self.campos["docente"].set(valores[0])

        self._actualizar_materias()

        self.campos["materia"].set(valores[1])
        self.campos["curso"].set(valores[2])
        self.campos["aula"].set(valores[3])
        self.campos["dia"].set(valores[4])

        for clave, valor in [
            ("hora_inicio", valores[5]),
            ("hora_fin", valores[6])
        ]:

            self.campos[clave].delete(0, "end")
            self.campos[clave].insert(0, valor)

    def _limpiar(self):

        self.horario_actual = None

        for clave, entrada in self.campos.items():

            if clave in ("hora_inicio", "hora_fin"):
                entrada.delete(0, "end")
            else:
                entrada.set("")

        self.campos["materia"]["values"] = []

        seleccion = self.tabla.selection()

        if seleccion:
            self.tabla.selection_remove(*seleccion)

    def _al_mostrar(self, evento=None):

        self.refrescar()


    def _verificar_permiso(self):

        if not AutenticacionService.tiene_permiso(
            self.usuario_actual,
            "gestionar_horarios"
        ):
            raise PermissionError(
                "No tienes permisos para gestionar horarios."
            )

    def _obtener_campos(self):

        valores = (
            self.campos["docente"].get().strip(),
            self.campos["materia"].get().strip(),
            self.campos["curso"].get().strip(),
            self.campos["aula"].get().strip(),
            self.campos["dia"].get().strip(),
            self.campos["hora_inicio"].get().strip(),
            self.campos["hora_fin"].get().strip()
        )

        if not all(valores):
            raise ValueError(
                "Debes completar todos los campos del horario."
            )

        return valores

    def _registrar(self):

        try:

            self._verificar_permiso()

            valores = self._obtener_campos()

            nuevos_datos = self.servicio.registrar_horario(
                *valores
            )

            if self.guardar_datos(nuevos_datos):

                self._limpiar()

                messagebox.showinfo(
                    "Registro exitoso",
                    "Horario registrado correctamente.",
                    parent=self.frame
                )

        except (
            ValueError,
            PermissionError,
            RuntimeError,
            OSError
        ) as error:

            messagebox.showerror(
                "Error de registro",
                str(error),
                parent=self.frame
            )

    def _editar(self):

        try:

            self._verificar_permiso()

            if self.horario_actual is None:
                raise ValueError(
                    "Selecciona un horario para editar."
                )

            valores = self._obtener_campos()

            nuevos_datos = self.servicio.editar_horario(
                self.horario_actual,
                *valores
            )

            if self.guardar_datos(nuevos_datos):

                self._limpiar()

                messagebox.showinfo(
                    "Actualización exitosa",
                    "Horario actualizado correctamente.",
                    parent=self.frame
                )

        except (
            ValueError,
            PermissionError,
            RuntimeError,
            OSError
        ) as error:

            messagebox.showerror(
                "Error de actualización",
                str(error),
                parent=self.frame
            )

    def _eliminar(self):

        try:

            self._verificar_permiso()

            if self.horario_actual is None:
                raise ValueError(
                    "Selecciona un horario para eliminar."
                )

            confirmar = messagebox.askyesno(
                "Confirmar eliminación",
                "¿Estás seguro de eliminar este horario?",
                parent=self.frame
            )

            if not confirmar:
                return

            nuevos_datos = self.servicio.eliminar_horario(
                self.horario_actual
            )

            if self.guardar_datos(nuevos_datos):

                self._limpiar()

                messagebox.showinfo(
                    "Eliminación exitosa",
                    "Horario eliminado correctamente.",
                    parent=self.frame
                )

        except (
            ValueError,
            PermissionError,
            RuntimeError,
            OSError
        ) as error:

            messagebox.showerror(
                "Error de eliminación",
                str(error),
                parent=self.frame
            )   


            
    def _abrir_automatica(self):
        try:
            self._verificar_permiso()
            abrir_planificacion(self.frame, self.repo, self.usuario_actual, self.guardar_datos)
        except (ValueError, PermissionError, RuntimeError, OSError) as error:
            messagebox.showerror("Planificación automática", str(error), parent=self.frame)

    def _abrir_vista_semanal(self):
        try:
            self._verificar_permiso()

            ventana = getattr(self, "ventana_semanal", None)

            if ventana is not None and ventana.winfo_exists():
                ventana.refrescar()
                ventana.lift()
                ventana.focus_set()
                return

            self.ventana_semanal = HorarioGraficoUI(
                self.frame, self.repo
            )

        except (ValueError, PermissionError, RuntimeError, OSError) as error:
            messagebox.showerror(
                "Vista semanal", str(error), parent=self.frame
            )

