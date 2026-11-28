import tkinter as tk
from tkinter import ttk, messagebox
from copy import deepcopy

from modelos import Docente, Curso, Materia, Persona
from services.validacion_service import ValidacionService
from services.autenticacion_service import AutenticacionService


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
            self._tab_listado()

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
            text='Materia:'
        ).grid(row=2, column=0, sticky='w', pady=4)

        self.d_materia = ttk.Entry(f, width=30)

        self.d_materia.grid(
            row=2,
            column=1,
            sticky='ew',
            pady=4
        )

        ttk.Button(
            f,
            text='Registrar docente',
            command=self._registrar_docente
        ).grid(
            row=3,
            column=0,
            columnspan=2,
            sticky='ew',
            pady=8
        )

        f.columnconfigure(1, weight=1)

    def _registrar_docente(self):

        nombre = self.d_nombre.get().strip()
        identificacion = self.d_ident.get().strip()
        materia = self.d_materia.get().strip()

        if not nombre or not identificacion or not materia:

            messagebox.showwarning(
                'Datos incompletos',
                'Debes completar todos los campos.'
            )

            return

        if not Persona.ident_valida(identificacion):

            messagebox.showwarning(
                'Identificación inválida',
                'La identificación debe tener al menos 3 caracteres.'
            )

            return

        nuevos_datos = deepcopy(self.datos)

        nuevos_datos['docentes'].append({
            'nombre': nombre,
            'identificacion': identificacion,
            'materia': materia
        })

        if self._guardar_nuevos_datos(nuevos_datos):

            self.d_nombre.delete(0, 'end')
            self.d_ident.delete(0, 'end')
            self.d_materia.delete(0, 'end')

            messagebox.showinfo(
                'Registro exitoso',
                'Docente registrado correctamente.'
            )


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

    def _eliminar(self):

        seleccion = self.lista.curselection()

        if not seleccion:

            messagebox.showwarning(
                'Selección',
                'Selecciona un registro para eliminar.'
            )

            return

        confirmar = messagebox.askyesno(
            'Confirmar eliminación',
            '¿Estás seguro de que deseas eliminar este registro?'
        )

        if not confirmar:
            return

        posicion = seleccion[0]

        entidad, indice = self.registros[posicion]

        nuevos_datos = deepcopy(self.datos)

        nuevos_datos[entidad].pop(indice)

        if self._guardar_nuevos_datos(nuevos_datos):

            messagebox.showinfo(
                'Eliminación exitosa',
                'El registro fue eliminado correctamente.'
            )


    def _guardar_nuevos_datos(self, nuevos_datos):

        try:

            ValidacionService.validar_datos(nuevos_datos)

            self.repo.guardar(nuevos_datos)

            self.datos = nuevos_datos

            self._refrescar()

            return True

        except (ValueError, RuntimeError, OSError) as error:

            messagebox.showerror(
                'Error al guardar',
                str(error)
            )

            return False