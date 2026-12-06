import tkinter as tk
from tkinter import ttk, messagebox
from copy import deepcopy

from modelos import Docente, Curso, Materia, Persona
from services.validacion_service import ValidacionService
from services.autenticacion_service import AutenticacionService
from modelos import Aula  
from services.aula_service import AulaService
from services.docente_service import DocenteService
from services.usuario_service import UsuarioService
from services.auditoria_service import AuditoriaService
from auditoria_ui import crear_pestana_auditoria

class VentanaLogin:

    def __init__(self, root, auth, al_entrar):
        self.root = root
        self.auth = auth
        self.al_entrar = al_entrar

        root.title('GATO - Iniciar sesión')
        root.geometry('360x300')
        root.resizable(False, False)

        f = ttk.Frame(root, padding=20)
        f.pack(fill='both', expand=True)

        ttk.Label(
            f,
            text='GATO',
            font=('Segoe UI', 22, 'bold')
        ).pack(pady=(0, 2))

        ttk.Label(
            f,
            text='Gestión Académica de Tiempos y Organización',
            foreground='gray'
        ).pack(pady=(0, 16))

        ttk.Label(f, text='Usuario:').pack(anchor='w')

        self.u = ttk.Entry(f)
        self.u.pack(fill='x', pady=(0, 8))

        ttk.Label(f, text='Contraseña:').pack(anchor='w')

        self.c = ttk.Entry(f, show='*')
        self.c.pack(fill='x', pady=(0, 12))

        ttk.Button(
            f,
            text='Entrar',
            command=self._entrar
        ).pack(fill='x')

        self.u.bind('<Return>', lambda e: self._entrar())
        self.c.bind('<Return>', lambda e: self._entrar())

        self.u.focus_set()

    def _entrar(self):

        if self.auth.validar(self.u.get(), self.c.get()):
            self.root.destroy()
            self.al_entrar()

        else:
            messagebox.showerror(
                'Error',
                'Usuario o contraseña incorrectos.'
            )

            self.c.delete(0, 'end')
            self.c.focus_set()


class App:

    def __init__(self, root, repo, usuario_actual):

        self.root = root
        self.repo = repo
        self.auditoria = AuditoriaService(repo.directorio)
        self.usuario_actual = usuario_actual

        self.datos = repo.cargar()
        self.registros = []

        root.title(
            'GATO - Gestión Académica de Tiempos y Organización'
        )

        root.geometry('760x540')

        ttk.Label(
            root,
            text='GATO',
            font=('Segoe UI', 16, 'bold')
        ).pack(anchor='w', padx=14, pady=(10, 0))

        ttk.Label(
            root,
            text='Gestión Académica de Tiempos y Organización',
            foreground='gray'
        ).pack(anchor='w', padx=14, pady=(0, 6))

        ttk.Label(
            root,
            text=(
                f"Usuario: {usuario_actual['usuario']} "
                f"| Rol: {usuario_actual['rol'].capitalize()}"
            ),
            font=('Segoe UI', 10, 'bold')
        ).pack(anchor='w', padx=14, pady=(0, 10))

        self.tabs = ttk.Notebook(root)

        self.tabs.pack(
            fill='both',
            expand=True,
            padx=10,
            pady=(0, 10)
        )

        if self._tiene_permiso('gestionar_docentes'):

            self._tab_docentes()
            self._tab_cursos()
            self._tab_materias()
            if self._tiene_permiso("gestionar_aulas"):
                self._tab_aulas()
            self._tab_listado()
            crear_pestana_auditoria(
                self.tabs, self.auditoria, self.usuario_actual
            )

        elif self._tiene_permiso('consultar_horario'):

            self._vista_docente()
            
        else:

            messagebox.showerror(
                'Acceso denegado',
                'Tu usuario no tiene permisos para acceder al sistema.',
                parent=root
            )

            root.destroy()

    def _tiene_permiso(self, permiso):

        return AutenticacionService.tiene_permiso(
            self.usuario_actual,
            permiso
        )

    def _vista_docente(self):

        pestaña = ttk.Frame(self.tabs, padding=25)

        self.tabs.add(
            pestaña,
            text='Mi espacio'
        )

        ttk.Label(
            pestaña,
            text='Bienvenido a GATO',
            font=('Segoe UI', 18, 'bold')
        ).pack(pady=(20, 10))

        ttk.Label(
            pestaña,
            text=(
                'Has iniciado sesión como docente.\\n\\n'
                'Desde este espacio podrás consultar tu horario '
                'personal y las materias que tienes asignadas.\\n\\n'
                'El módulo de horarios estará disponible '
                'cuando se implemente esa funcionalidad.'
            ),
            justify='center',
            font=('Segoe UI', 11),
            wraplength=550
        ).pack(pady=20)


    def _tab_docentes(self):

        f = ttk.Frame(self.tabs, padding=10)

        self.tabs.add(f, text='Docentes')

        ttk.Label(
            f,
            text='Nombre:'
        ).grid(row=0, column=0, sticky='w', pady=4)

        self.d_nombre = ttk.Entry(f, width=30)

        self.d_nombre.grid(
            row=0,
            column=1,
            sticky='ew',
            pady=4
        )

        ttk.Label(
            f,
            text='Identificación:'
        ).grid(row=1, column=0, sticky='w', pady=4)

        self.d_ident = ttk.Entry(f, width=30)

        self.d_ident.grid(
            row=1,
            column=1,
            sticky='ew',
            pady=4
        )

        ttk.Label(
            f,
            text='Materias disponibles:'
        ).grid(row=2, column=0, sticky='nw', pady=4)

        self.d_materias = tk.Listbox(
            f,
            selectmode=tk.MULTIPLE,
            exportselection=False,
            height=8
        )

        self.d_materias.grid(
            row=2,
            column=1,
            sticky='ew',
            pady=4
        )

        self.d_materias_codigos = []

        ttk.Label(
            f,
            text='Selecciona una o varias materias.'
        ).grid(
            row=3,
            column=1,
            sticky='w',
            pady=4
        )

        ttk.Button(
            f,
            text='Registrar docente',
            command=self._registrar_docente
        ).grid(
            row=4,
            column=0,
            columnspan=2,
            sticky='ew',
            pady=8
        )

        f.columnconfigure(1, weight=1)

        self._actualizar_materias_docente()

    def _registrar_docente(self):

        nombre = self.d_nombre.get().strip()

        identificacion = self.d_ident.get().strip()

        materias = [
            self.d_materias_codigos[indice]
            for indice in self.d_materias.curselection()
        ]

        if not nombre or not identificacion:

            messagebox.showwarning(
                'Datos incompletos',
                'Debes completar el nombre y la identificación.'
            )

            return

        if not Persona.ident_valida(identificacion):

            messagebox.showwarning(
                'Identificación inválida',
                'La identificación debe tener al menos 3 caracteres.'
            )

            return

        if not materias:

            messagebox.showwarning(
                'Materias',
                'Debes seleccionar al menos una materia.'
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

                self.d_nombre.delete(0, 'end')

                self.d_ident.delete(0, 'end')

                self.d_materias.selection_clear(0, 'end')

                messagebox.showinfo(
                    'Registro exitoso',
                    'Docente y materias registrados correctamente.'
                )

        except ValueError as error:

            messagebox.showerror(
                'Error de registro',
                str(error)
            )    

        if not self._tiene_permiso("gestionar_docentes"):
            return

    def _actualizar_materias_docente(self):

        if not hasattr(self, 'd_materias'):
            return

        seleccionadas = {
            self.d_materias_codigos[indice]
            for indice in self.d_materias.curselection()
        }

        self.d_materias.delete(0, 'end')

        self.d_materias_codigos = []

        for materia in self.datos.get('materias', []):

            codigo = materia['codigo']

            nombre = materia['nombre']

            self.d_materias_codigos.append(codigo)

            self.d_materias.insert(
                'end',
                f'{codigo} - {nombre}'
            )

            if codigo in seleccionadas:

                self.d_materias.selection_set('end')

    def _tab_cursos(self):

        f = ttk.Frame(self.tabs, padding=10)

        self.tabs.add(f, text='Cursos')

        ttk.Label(
            f,
            text='Código del curso\n(opcional):',
            justify='left'
        ).grid(row=0, column=0, sticky='nw', pady=4)

        self.c_codigo = ttk.Entry(f, width=30)

        self.c_codigo.grid(
            row=0,
            column=1,
            sticky='ew',
            pady=4
        )

        ttk.Label(
            f,
            text='Nivel:'
        ).grid(row=1, column=0, sticky='w', pady=4)

        self.c_nivel = ttk.Combobox(
            f,
            values=[
                '1er nivel',
                '2do nivel',
                '3er nivel'
            ],
            state='readonly'
        )

        self.c_nivel.current(0)

        self.c_nivel.grid(
            row=1,
            column=1,
            sticky='ew',
            pady=4
        )

        ttk.Label(
            f,
            text='Paralelo:'
        ).grid(row=2, column=0, sticky='w', pady=4)

        self.c_par = ttk.Combobox(
            f,
            values=['A', 'B', 'C'],
            state='readonly'
        )

        self.c_par.current(0)

        self.c_par.grid(
            row=2,
            column=1,
            sticky='ew',
            pady=4
        )

        ttk.Label(
            f,
            text='Si dejas el código vacío, se generará automáticamente.',
            foreground='gray'
        ).grid(
            row=3,
            column=0,
            columnspan=2,
            sticky='w',
            pady=(0, 6)
        )

        ttk.Button(
            f,
            text='Registrar curso',
            command=self._registrar_curso
        ).grid(
            row=4,
            column=0,
            columnspan=2,
            sticky='ew',
            pady=8
        )

        f.columnconfigure(1, weight=1)

    def _registrar_curso(self):

        codigo = self.c_codigo.get().strip()
        nivel = self.c_nivel.get()
        paralelo = self.c_par.get()

        if not nivel or not paralelo:

            messagebox.showwarning(
                'Datos incompletos',
                'Debes seleccionar el nivel y el paralelo.'
            )

            return

        curso = Curso(codigo, nivel, paralelo)

        nuevos_datos = deepcopy(self.datos)

        nuevos_datos['cursos'].append({
            'codigo': curso.codigo,
            'nivel': nivel,
            'paralelo': paralelo
        })

        if self._guardar_nuevos_datos(nuevos_datos):

            self.c_codigo.delete(0, 'end')

            messagebox.showinfo(
                'Registro exitoso',
                'Curso registrado correctamente.'
            )

        if not self._tiene_permiso("gestionar_cursos"):
            return

    def _tab_materias(self):

        f = ttk.Frame(self.tabs, padding=10)

        self.tabs.add(f, text='Materias')

        ttk.Label(
            f,
            text='Código de la materia:'
        ).grid(row=0, column=0, sticky='w', pady=4)

        self.m_codigo = ttk.Entry(f, width=30)

        self.m_codigo.grid(
            row=0,
            column=1,
            sticky='ew',
            pady=4
        )

        ttk.Label(
            f,
            text='Nombre de la materia:'
        ).grid(row=1, column=0, sticky='w', pady=4)

        self.m_nombre = ttk.Entry(f, width=30)

        self.m_nombre.grid(
            row=1,
            column=1,
            sticky='ew',
            pady=4
        )

        ttk.Button(
            f,
            text='Registrar materia',
            command=self._registrar_materia
        ).grid(
            row=2,
            column=0,
            columnspan=2,
            sticky='ew',
            pady=8
        )

        f.columnconfigure(1, weight=1)

    def _registrar_materia(self):

        codigo = self.m_codigo.get().strip()
        nombre = self.m_nombre.get().strip()

        if not codigo or not nombre:

            messagebox.showwarning(
                'Datos incompletos',
                'Debes completar el código y el nombre de la materia.'
            )

            return

        materia = Materia(codigo, nombre)

        nuevos_datos = deepcopy(self.datos)

        nuevos_datos['materias'].append({
            'codigo': materia.codigo,
            'nombre': materia.nombre
        })

        if self._guardar_nuevos_datos(nuevos_datos):

            self.m_codigo.delete(0, 'end')
            self.m_nombre.delete(0, 'end')

            messagebox.showinfo(
                'Registro exitoso',
                'Materia registrada correctamente.'
            )

        if not self._tiene_permiso("gestionar_materias"):
            return

    def _tab_aulas(self):
        f = ttk.Frame(self.tabs, padding=15)
        self.tabs.add(f, text="Aulas")
        self.aula_codigo_actual = None
        ttk.Label(f, text="Gestión de aulas",
                  font=("Segoe UI", 14, "bold")).grid(
                      row=0, column=0, columnspan=2, pady=10)
        campos = [("Código:", "a_codigo"),
                  ("Nombre:", "a_nombre"),
                  ("Capacidad:", "a_capacidad")]
        for fila, (texto, atributo) in enumerate(campos, 1):
            ttk.Label(f, text=texto).grid(
                row=fila, column=0, sticky="w", pady=5)
            entrada = ttk.Entry(f)
            entrada.grid(row=fila, column=1, sticky="ew")
            setattr(self, atributo, entrada)
        ttk.Label(f, text="Tipo:").grid(row=4, column=0, sticky="w")
        self.a_tipo = ttk.Combobox(f, state="readonly",
                                  values=["Normal", "Laboratorio"])
        self.a_tipo.grid(row=4, column=1, sticky="ew")
        self.a_tipo.current(0)
        botones = ttk.Frame(f)
        botones.grid(row=5, column=0, columnspan=2, pady=10)
        for texto, accion in [
            ("Registrar", self._registrar_aula),
            ("Actualizar", self._editar_aula),
            ("Eliminar", self._eliminar_aula),
            ("Limpiar", self._limpiar_aula)
        ]:
            ttk.Button(botones, text=texto, command=accion).pack(
                side="left", padx=5)
        columnas = ("codigo", "nombre", "capacidad", "tipo")
        self.tabla_aulas = ttk.Treeview(
            f, columns=columnas, show="headings",
            selectmode="browse", height=7)
        for col, titulo, ancho in zip(
            columnas, ("Código", "Nombre", "Capacidad", "Tipo"),
            (100, 220, 90, 120)
        ):
            self.tabla_aulas.heading(col, text=titulo)
            self.tabla_aulas.column(col, width=ancho)
        self.tabla_aulas.grid(row=6, column=0, columnspan=2,
                              sticky="nsew")
        self.tabla_aulas.bind("<<TreeviewSelect>>",
                              self._seleccionar_aula)
        f.columnconfigure(1, weight=1)
        f.rowconfigure(6, weight=1)
        self._refrescar_aulas()

    def _tab_listado(self):

        f = ttk.Frame(self.tabs, padding=10)

        self.tabs.add(f, text='Listado')

        self.lista = tk.Listbox(f, height=18)

        self.lista.pack(
            fill='both',
            expand=True
        )

        ttk.Button(
            f,
            text='Eliminar seleccionado',
            command=self._eliminar
        ).pack(
            fill='x',
            pady=(8, 0)
        )

        self._refrescar()

    def _refrescar(self):

        self.lista.delete(0, 'end')

        self.registros = []

        for indice, docente in enumerate(self.datos['docentes']):

            docente_id = docente.get('id')

            codigos_materias = [
                asignacion['materia_codigo']
                for asignacion in self.datos['asignaciones']
                if asignacion['docente_id'] == docente_id
            ]

            objeto = Docente(
                docente['nombre'],
                docente['identificacion'],
                codigos_materias
            )

            self.lista.insert(
                'end',
                objeto.describir()
            )

            self.registros.append(('docentes', indice))

        for indice, curso in enumerate(self.datos['cursos']):

            objeto = Curso(
                curso['codigo'],
                curso['nivel'],
                curso['paralelo']
            )

            self.lista.insert(
                'end',
                objeto.describir()
            )

            self.registros.append(('cursos', indice))

        for indice, materia in enumerate(self.datos['materias']):

            objeto = Materia(
                materia['codigo'],
                materia['nombre']
            )

            self.lista.insert(
                'end',
                objeto.describir()
            )

            self.registros.append(('materias', indice))
            
        if self._tiene_permiso("gestionar_aulas"):
            for indice, aula in enumerate(self.datos["aulas"]):
                objeto = Aula(aula["codigo"], aula["nombre"],
                              aula["capacidad"], aula["tipo"])
                self.lista.insert("end", objeto.describir())
                self.registros.append(("aulas", indice))

    def _eliminar(self):

        seleccion = self.lista.curselection()

        if not seleccion:

            messagebox.showwarning(
                'Selección',
                'Selecciona un registro para eliminar.'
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

            if entidad == 'docentes':

                docente_id = registro.get('id')

                if docente_id:

                    usuarios = UsuarioService(
                        self.repo
                    ).listar_usuarios()

                    for usuario in usuarios:

                        if usuario.get('docente_id') == docente_id:

                            raise ValueError(
                                'No puedes eliminar un docente '
                                'que tiene una cuenta de usuario asociada.'
                            )

                    nuevos_datos['asignaciones'] = [
                        asignacion
                        for asignacion in nuevos_datos['asignaciones']
                        if asignacion.get('docente_id') != docente_id
                    ]

            elif entidad == 'materias':

                codigo = registro['codigo']

                for asignacion in nuevos_datos['asignaciones']:

                    if asignacion.get('materia_codigo') == codigo:

                        raise ValueError(
                            'No puedes eliminar una materia '
                            'que está asignada a un docente.'
                        )

            confirmar = messagebox.askyesno(
                'Confirmar eliminación',
                '¿Estás seguro de que deseas eliminar este registro?'
            )

            if not confirmar:
                return

            nuevos_datos[entidad].pop(indice)

            if self._guardar_nuevos_datos(nuevos_datos):

                messagebox.showinfo(
                    'Eliminación exitosa',
                    'El registro fue eliminado correctamente.'
                )

        except (ValueError, RuntimeError, OSError) as error:

            messagebox.showerror(
                'Error de eliminación',
                str(error)
            )


    def _guardar_nuevos_datos(self, nuevos_datos):

        try:
            ValidacionService.validar_datos(nuevos_datos)

            antes = self.datos
            self.repo.guardar(nuevos_datos)
            self.datos = nuevos_datos

            try:
                self.auditoria.registrar_cambios(
                    self.usuario_actual['usuario'],
                    antes, nuevos_datos
                )
            except (ValueError, OSError) as error:
                messagebox.showwarning(
                    'Auditoría',
                    f'Datos guardados, pero historial incompleto: {error}'
                )

            self._actualizar_materias_docente()
            self._refrescar()

            if hasattr(self, "tabla_aulas"):
                self._refrescar_aulas()
                self._limpiar_aula()

            return True

        except (ValueError, RuntimeError, OSError) as error:
            messagebox.showerror(
                'Error al guardar',
                str(error)
            )
            return False
        
    def _registrar_aula(self):
        if not self._tiene_permiso("gestionar_aulas"):
            return
        try:
            nuevos = AulaService.registrar_aula(
                self.datos, self.a_codigo.get(), self.a_nombre.get(),
                self.a_capacidad.get(), self.a_tipo.get())
            if self._guardar_nuevos_datos(nuevos):
                self._limpiar_aula()
                messagebox.showinfo("Registro", "Aula registrada.")
        except ValueError as error:
            messagebox.showerror("Error", str(error))

    def _refrescar_aulas(self):
        for elemento in self.tabla_aulas.get_children():
            self.tabla_aulas.delete(elemento)
        for aula in AulaService.listar_aulas(self.datos):
            self.tabla_aulas.insert("", "end", values=(
                aula["codigo"], aula["nombre"],
                aula["capacidad"], aula["tipo"]))

    def _seleccionar_aula(self, evento=None):
        seleccion = self.tabla_aulas.selection()
        if not seleccion:
            return
        valores = self.tabla_aulas.item(seleccion[0], "values")
        aula = AulaService.buscar_aula(self.datos, valores[0])
        if aula is None:
            return
        self.aula_codigo_actual = aula["codigo"]
        self.a_codigo.configure(state="normal")
        for entrada, clave in [(self.a_codigo, "codigo"),
                               (self.a_nombre, "nombre"),
                               (self.a_capacidad, "capacidad")]:
            entrada.delete(0, "end")
            entrada.insert(0, aula[clave])
        self.a_codigo.configure(state="readonly")
        self.a_tipo.set(aula["tipo"])

    def _limpiar_aula(self):
        self.aula_codigo_actual = None
        self.a_codigo.configure(state="normal")
        for entrada in (self.a_codigo, self.a_nombre,
                        self.a_capacidad):
            entrada.delete(0, "end")
        self.a_tipo.current(0)
        seleccion = self.tabla_aulas.selection()
        if seleccion:
            self.tabla_aulas.selection_remove(*seleccion)

    def _editar_aula(self):
        if not self._tiene_permiso("gestionar_aulas"):
            return
        if self.aula_codigo_actual is None:
            messagebox.showwarning("Selección", "Selecciona un aula.")
            return
        try:
            nuevos = AulaService.editar_aula(
                self.datos, self.aula_codigo_actual,
                self.a_nombre.get(), self.a_capacidad.get(),
                self.a_tipo.get())
            if self._guardar_nuevos_datos(nuevos):
                self._limpiar_aula()
                messagebox.showinfo("Actualización", "Aula actualizada.")
        except ValueError as error:
            messagebox.showerror("Error", str(error))

    def _eliminar_aula(self):
        if not self._tiene_permiso("gestionar_aulas"):
            return
        if self.aula_codigo_actual is None:
            messagebox.showwarning("Selección", "Selecciona un aula.")
            return
        if not messagebox.askyesno("Confirmar", "¿Eliminar el aula?"):
            return
        try:
            nuevos = AulaService.eliminar_aula(
                self.datos, self.aula_codigo_actual)
            if self._guardar_nuevos_datos(nuevos):
                self._limpiar_aula()
                messagebox.showinfo("Eliminación", "Aula eliminada.")
        except ValueError as error:
            messagebox.showerror("Error", str(error))