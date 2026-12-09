import tkinter as tk
from tkinter import ttk, messagebox
from services.planificacion_facade import PlanificacionFacade


def abrir_planificacion(parent, repo, usuario, guardar):
    servicio = PlanificacionFacade(repo, usuario, guardar)
    datos = servicio.consultar()
    ventana = tk.Toplevel(parent)
    ventana.title('Planificación automática')
    from tema_ui import ajustar_ventana
    ajustar_ventana(ventana, 850, 600)
    ventana.transient(parent.winfo_toplevel())
    ventana.grab_set()
    solicitudes = []
    propuesta = None
    formulario = ttk.Frame(ventana, padding=10)
    formulario.pack(fill='x')
    asignaciones = {f"{a['docente_id']} | {a['materia_codigo']}": a for a in datos['asignaciones']}
    campos = {}
    for i, (nombre, valores) in enumerate([
        ('Docente | materia', list(asignaciones)),
        ('Curso', [c['codigo'] for c in datos['cursos']]),
        ('Sesiones adicionales', None), ('Minutos por sesión', None)]):
        ttk.Label(formulario, text=nombre).grid(row=i, column=0, sticky='w')
        campo = ttk.Combobox(formulario, values=valores, state='readonly', width=45) if valores is not None else ttk.Entry(formulario)
        campo.grid(row=i, column=1, sticky='ew', pady=3)
        campos[nombre] = campo
    campos['Sesiones adicionales'].insert(0, '2')
    campos['Minutos por sesión'].insert(0, '60')
    ttk.Label(formulario, text='Estrategia').grid(row=4, column=0, sticky='w')
    estrategia = ttk.Combobox(formulario, values=list(servicio.ESTRATEGIAS), state='readonly')
    estrategia.grid(row=4, column=1, sticky='ew')
    estrategia.current(0)
    lista = tk.Listbox(ventana, height=5)
    lista.pack(fill='x', padx=10)
    salida = tk.Text(ventana, height=12, wrap='word', state='disabled')
    salida.pack(fill='both', expand=True, padx=10, pady=5)
    def mostrar(texto):
        salida.configure(state='normal'); salida.delete('1.0', 'end'); salida.insert('end', texto); salida.configure(state='disabled')
    def invalidar():
        nonlocal propuesta
        propuesta = None
        boton_guardar.configure(state='disabled')
        mostrar('Genera una nueva vista previa.')
    estrategia.bind("<<ComboboxSelected>>", lambda evento: invalidar())
    def agregar():
        try:
            a = asignaciones[campos['Docente | materia'].get()]
            curso = campos['Curso'].get()
            n = int(campos['Sesiones adicionales'].get()); m = int(campos['Minutos por sesión'].get())
            if not curso or not 1 <= n <= 100 or not 1 <= m <= 1440:
                raise ValueError
            solicitudes.append(dict(a, curso_codigo=curso, sesiones=n, duracion=m))
            lista.insert('end', f"{curso} | {a['docente_id']} | {a['materia_codigo']} | {n} x {m} min")
            invalidar()
        except (KeyError, ValueError):
            messagebox.showerror('Solicitud inválida', 'Selecciona docente, materia y curso; ingresa sesiones y minutos válidos.', parent=ventana)
    def quitar():
        for i in reversed(lista.curselection()):
            solicitudes.pop(i); lista.delete(i)
        invalidar()
    def generar():
        nonlocal propuesta
        invalidar()
        try:
            propuesta = servicio.generar(solicitudes, estrategia.get())
            _, _, nuevos, faltantes = propuesta
            lineas = [f'Generados: {len(nuevos)} | Sin asignar: {len(faltantes)}']
            lineas += [f"{h['dia']} {h['hora_inicio']}-{h['hora_fin']} | {h['curso_codigo']} | {h['materia_codigo']} | {h['docente_id']} | {h['aula_codigo']}" for h in nuevos]
            lineas += ['SIN ASIGNAR: ' + f for f in faltantes]
            mostrar('\n'.join(lineas))
            if nuevos and not faltantes:
                boton_guardar.configure(state='normal')
        except (ValueError, RuntimeError, OSError, KeyError, TypeError) as e:
            messagebox.showerror('Error de planificación', str(e), parent=ventana)
    def confirmar():
        if propuesta is None or propuesta[3]:
            return
        if not messagebox.askyesno('Confirmar', '¿Guardar todas las sesiones propuestas?', parent=ventana):
            return
        try:
            if servicio.confirmar(propuesta):
                ventana.destroy()
        except (ValueError, RuntimeError, OSError) as e:
            messagebox.showerror('Error', str(e), parent=ventana)
            invalidar()
    botones = ttk.Frame(ventana); botones.pack(fill='x', padx=10, pady=5)
    for texto, accion in [('Agregar solicitud', agregar), ('Quitar solicitud', quitar), ('Generar vista previa', generar)]:
        ttk.Button(botones, text=texto, command=accion).pack(side='left', padx=3)
    boton_guardar = ttk.Button(botones, text='Guardar propuesta', command=confirmar, state='disabled')
    boton_guardar.pack(side='left', padx=3)
