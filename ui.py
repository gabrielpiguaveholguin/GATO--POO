import tkinter as tk
from tkinter import ttk, messagebox
from modelos import (
    Archivo, Login, Estudiante, Docente, Curso, Persona,
)


class VentanaLogin:
    # Inyección de dependencias: recibe auth y al_entrar desde fuera
    def __init__(self, root, auth, al_entrar):
        self.root = root
        self.auth = auth
        self.al_entrar = al_entrar

        root.title('GATO — Iniciar sesión')
        root.geometry('360x300')
        root.resizable(False, False)

        f = ttk.Frame(root, padding=20)
        f.pack(fill='both', expand=True)

        ttk.Label(f, text='GATO',
                  font=('Segoe UI', 22, 'bold')).pack(pady=(0, 2))
        ttk.Label(f, text='Gestión Académica de Tiempos y Organización',
                  foreground='gray').pack(pady=(0, 16))

        ttk.Label(f, text='Usuario:').pack(anchor='w')
        self.u = ttk.Entry(f)
        self.u.pack(fill='x', pady=(0, 8))

        ttk.Label(f, text='Contraseña:').pack(anchor='w')
        self.c = ttk.Entry(f, show='*')
        self.c.pack(fill='x', pady=(0, 12))

        ttk.Button(f, text='Entrar', command=self._entrar).pack(fill='x')

        self.u.bind('<Return>', lambda e: self._entrar())
        self.c.bind('<Return>', lambda e: self._entrar())
        self.u.focus_set()

    # Método de instancia
    def _entrar(self):
        # Polimorfismo con interfaces: aquí NO sabemos si auth es Login o LoginHash
        # Solo sabemos que cumple el contrato Autenticable y tiene .validar()
        if self.auth.validar(self.u.get(), self.c.get()):
            self.root.destroy()
            self.al_entrar()
        else:
            messagebox.showerror('Error', 'Usuario o clave incorrectos.')
            self.c.delete(0, 'end')
            self.c.focus_set()


class App:
    # Inyección de dependencias: recibe repo desde fuera
    def __init__(self, root, repo):
        self.root = root
        self.repo = repo
        # Polimorfismo con interfaces: NO sabemos si repo es Archivo o ArchivoMemoria
        self.datos = repo.cargar() or {'estudiantes': [], 'docentes': [], 'cursos': []}

        root.title('GATO — Gestión Académica de Tiempos y Organización')
        root.geometry('760x540')

        ttk.Label(root, text='GATO',
                  font=('Segoe UI', 16, 'bold')).pack(anchor='w', padx=14, pady=(10, 0))
        ttk.Label(root, text='Gestión Académica de Tiempos y Organización',
                  foreground='gray').pack(anchor='w', padx=14, pady=(0, 6))

        self.tabs = ttk.Notebook(root)
        self.tabs.pack(fill='both', expand=True, padx=10, pady=(0, 10))

        self._tab_personas('Estudiante')
        self._tab_personas('Docente')
        self._tab_cursos()
        self._tab_listado()

    # Método de instancia
    def _tab_personas(self, tipo):
        f = ttk.Frame(self.tabs, padding=10)
        self.tabs.add(f, text=f'{tipo}s')

        ttk.Label(f, text='Nombre:').grid(row=0, column=0, sticky='w', pady=4)
        nombre = ttk.Entry(f, width=30)
        nombre.grid(row=0, column=1, sticky='ew', pady=4)

        ttk.Label(f, text='Identificación:').grid(row=1, column=0, sticky='w', pady=4)
        ident = ttk.Entry(f, width=30)
        ident.grid(row=1, column=1, sticky='ew', pady=4)

        etiqueta = 'Carrera' if tipo == 'Estudiante' else 'Materia'
        ttk.Label(f, text=f'{etiqueta}:').grid(row=2, column=0, sticky='w', pady=4)
        extra = ttk.Entry(f, width=30)
        extra.grid(row=2, column=1, sticky='ew', pady=4)

        ttk.Button(f, text=f'Registrar {tipo.lower()}',
                   command=lambda: self._registrar_persona(
                       tipo, nombre, ident, extra)).grid(
            row=3, column=0, columnspan=2, sticky='ew', pady=8)

        f.columnconfigure(1, weight=1)

    # Método de instancia
    def _registrar_persona(self, tipo, e_nombre, e_ident, e_extra):
        n = e_nombre.get().strip()
        i = e_ident.get().strip()
        x = e_extra.get().strip()

        # Método estático: se invoca desde la CLASE, no desde una instancia
        if not n or not x or not Persona.ident_valida(i):
            messagebox.showwarning('Datos', 'Completa todos los campos (identificación ≥ 3).')
            return

        if tipo == 'Estudiante':
            self.datos['estudiantes'].append(
                {'nombre': n, 'identificacion': i, 'carrera': x})
        else:
            self.datos['docentes'].append(
                {'nombre': n, 'identificacion': i, 'materia': x})

        for e in (e_nombre, e_ident, e_extra):
            e.delete(0, 'end')
        self._guardar()

    # Método de instancia
    def _tab_cursos(self):
        f = ttk.Frame(self.tabs, padding=10)
        self.tabs.add(f, text='Cursos')

        ttk.Label(f, text='Código del curso\n(opcional):',
                  justify='left').grid(row=0, column=0, sticky='nw', pady=4)
        self.c_codigo = ttk.Entry(f, width=30)
        self.c_codigo.grid(row=0, column=1, sticky='ew', pady=4)

        ttk.Label(f, text='Nivel:').grid(row=1, column=0, sticky='w', pady=4)
        self.c_nivel = ttk.Combobox(f, values=['1er nivel', '2do nivel', '3er nivel'])
        self.c_nivel.current(0)
        self.c_nivel.grid(row=1, column=1, sticky='ew', pady=4)

        ttk.Label(f, text='Paralelo:').grid(row=2, column=0, sticky='w', pady=4)
        self.c_par = ttk.Combobox(f, values=['A', 'B', 'C'])
        self.c_par.current(0)
        self.c_par.grid(row=2, column=1, sticky='ew', pady=4)

        ttk.Label(f,
                  text='Si dejas el código vacío, se generará como "1A", "2B", etc.',
                  foreground='gray').grid(row=3, column=0, columnspan=2,
                                          sticky='w', pady=(0, 6))

        ttk.Button(f, text='Registrar curso',
                   command=self._registrar_curso).grid(
            row=4, column=0, columnspan=2, sticky='ew', pady=8)

        f.columnconfigure(1, weight=1)

    # Método de instancia
    def _registrar_curso(self):
        codigo = self.c_codigo.get().strip()
        nivel = self.c_nivel.get()
        paralelo = self.c_par.get()

        curso = Curso(codigo, nivel, paralelo)
        self.datos['cursos'].append({
            'codigo': curso.codigo,
            'nivel': nivel,
            'paralelo': paralelo,
        })
        self.c_codigo.delete(0, 'end')
        self._guardar()

    # Método de instancia
    def _tab_listado(self):
        f = ttk.Frame(self.tabs, padding=10)
        self.tabs.add(f, text='Listado')

        self.lista = tk.Listbox(f, height=18)
        self.lista.pack(fill='both', expand=True)

        ttk.Button(f, text='Eliminar seleccionado',
                   command=self._eliminar).pack(fill='x', pady=(8, 0))
        self._refrescar()

    # Método de instancia
    def _refrescar(self):
        self.lista.delete(0, 'end')

        # -----------------------------------------------------
        # POLIMORFISMO CON CLASES ABSTRACTAS
        # Reconstruimos cada Persona según su tipo real
        # y las metemos en una MISMA lista de tipo Persona.
        # Al iterar y llamar .describir(), cada objeto responde
        # según SU clase concreta (Estudiante o Docente),
        # aunque el bucle solo "ve" Persona.
        # -----------------------------------------------------
        personas = []
        for e in self.datos['estudiantes']:
            personas.append(Estudiante(e['nombre'], e['identificacion'], e['carrera']))
        for d in self.datos['docentes']:
            personas.append(Docente(d['nombre'], d['identificacion'], d['materia']))

        # Aquí está el polimorfismo: 'p' se declara como Persona,
        # pero .describir() ejecuta la versión de Estudiante o Docente.
        for p in personas:
            self.lista.insert('end', p.describir())

        for c in self.datos['cursos']:
            self.lista.insert('end',
                Curso(c['codigo'], c['nivel'], c['paralelo']).describir())

    # Método de instancia
    def _eliminar(self):
        sel = self.lista.curselection()
        if not sel:
            return
        idx = sel[0]
        ne = len(self.datos['estudiantes'])
        nd = len(self.datos['docentes'])
        if idx < ne:
            self.datos['estudiantes'].pop(idx)
        elif idx < ne + nd:
            self.datos['docentes'].pop(idx - ne)
        else:
            self.datos['cursos'].pop(idx - ne - nd)
        self._guardar()

    # Método de instancia
    def _guardar(self):
        # Polimorfismo con interfaces: repo puede ser Archivo o ArchivoMemoria,
        # App no lo sabe ni le importa; solo llama al contrato .guardar()
        self.repo.guardar(self.datos)
        self._refrescar()