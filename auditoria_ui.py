from tkinter import ttk, messagebox, filedialog


def crear_pestana_auditoria(tabs, servicio, usuario_actual):
    if usuario_actual.get('rol') != 'administrador':
        raise PermissionError('Acceso denegado')
    marco = ttk.Frame(tabs, padding=10)
    tabs.add(marco, text='Historial')
    campos = ('fecha', 'usuario', 'modulo', 'accion')
    entradas = {}
    for i, campo in enumerate(campos):
        ttk.Label(marco, text=campo.capitalize()).grid(row=0, column=i)
        entradas[campo] = ttk.Entry(marco, width=15)
        entradas[campo].grid(row=1, column=i, sticky='ew')
    columnas = campos + ('detalle',)
    tabla = ttk.Treeview(marco, columns=columnas, show='headings')
    for campo, ancho in zip(columnas, (185, 90, 95, 95, 180)):
        tabla.heading(campo, text=campo.capitalize())
        tabla.column(campo, width=ancho, minwidth=50)
    tabla.grid(row=3, column=0, columnspan=4, sticky='nsew')
    barra = ttk.Scrollbar(marco, orient='vertical', command=tabla.yview)
    barra.grid(row=3, column=4, sticky='ns')
    tabla.configure(yscrollcommand=barra.set)
    marco.rowconfigure(3, weight=1)
    for i in range(4):
        marco.columnconfigure(i, weight=1)

    def filtros():
        return {k: e.get() for k, e in entradas.items()}

    def actualizar():
        try:
            registros = servicio.consultar(usuario_actual, **filtros())
            tabla.delete(*tabla.get_children())
            for r in registros:
                tabla.insert('', 'end', values=[r[k] for k in columnas])
        except (ValueError, OSError, PermissionError) as error:
            messagebox.showerror('Historial', str(error), parent=marco)

    def exportar():
        ruta = filedialog.asksaveasfilename(parent=marco, defaultextension='.csv',
                                          filetypes=[('CSV', '*.csv')])
        if ruta:
            try:
                servicio.exportar(usuario_actual, ruta, **filtros())
            except (ValueError, OSError, PermissionError) as error:
                messagebox.showerror('Historial', str(error), parent=marco)

    ttk.Button(marco, text='Consultar / actualizar', command=actualizar).grid(row=2, column=0, columnspan=2)
    ttk.Button(marco, text='Exportar CSV', command=exportar).grid(row=2, column=2, columnspan=2)
    actualizar()
