import tkinter as tk
from tkinter import ttk, messagebox
from services.configuracion_service import ConfiguracionService


class ConfiguracionTab(ttk.Frame):
    def __init__(self, app):
        super().__init__(app.tabs, padding=10)
        self.app = app
        app.tabs.add(self, text='Configuración')
        c = app.datos['configuracion'].get('horarios', {})
        self.campos = {}
        valores = [('periodo', 'Período (AAAA-1/2)', '2026-2'),
                   ('inicio', 'Inicio (HH:MM)', '07:00'),
                   ('fin', 'Fin (HH:MM)', '20:00'),
                   ('duracion', 'Duración (minutos)', '60'),
                   ('recesos', 'Recesos (HH:MM-HH:MM; ...)', '')]
        for fila, (clave, etiqueta, ejemplo) in enumerate(valores):
            ttk.Label(self, text=etiqueta).grid(row=fila, column=0, sticky='w')
            valor = c.get(clave, ejemplo)
            if clave == 'recesos' and isinstance(valor, list):
                valor = '; '.join(r['inicio'] + '-' + r['fin'] for r in valor)
            variable = tk.StringVar(value=str(valor))
            self.campos[clave] = variable
            ttk.Entry(self, textvariable=variable, width=40).grid(
                row=fila, column=1, sticky='ew', pady=2)
        dias = ttk.Frame(self)
        dias.grid(row=5, column=0, columnspan=2, sticky='w')
        self.dias = {}
        for dia in ConfiguracionService.DIAS:
            v = tk.BooleanVar(value=dia in c.get('dias', ConfiguracionService.DIAS))
            self.dias[dia] = v
            ttk.Checkbutton(dias, text=dia, variable=v).pack(side='left')
        botones = ttk.Frame(self)
        botones.grid(row=6, column=0, columnspan=2, pady=5)
        ttk.Button(botones, text='Vista previa', command=self.previsualizar).pack(side='left')
        ttk.Button(botones, text='Guardar', command=self.guardar).pack(side='left', padx=8)
        self.lista = tk.Listbox(self, height=7)
        self.lista.grid(row=7, column=0, columnspan=2, sticky='nsew')
        self.columnconfigure(1, weight=1)
        self.rowconfigure(7, weight=1)
        if c:
            self.previsualizar()

    def leer(self):
        c = {k: v.get().strip() for k, v in self.campos.items()}
        c['duracion'] = int(c['duracion'])
        c['dias'] = [d for d, v in self.dias.items() if v.get()]
        texto = c['recesos']
        c['recesos'] = []
        if texto:
            for parte in texto.split(';'):
                extremos = parte.strip().split('-')
                if len(extremos) != 2:
                    raise ValueError('Formato de receso: 12:00-13:00.')
                c['recesos'].append({'inicio': extremos[0].strip(),
                                     'fin': extremos[1].strip()})
        return c

    def mostrar(self, bloques):
        self.lista.delete(0, 'end')
        for b in bloques:
            self.lista.insert('end', f"{b['dia']} | {b['inicio']} - {b['fin']}")

    def previsualizar(self):
        try:
            self.mostrar(ConfiguracionService.generar_bloques(self.leer()))
        except ValueError as error:
            self.lista.delete(0, 'end')
            messagebox.showerror('Configuración', str(error), parent=self)

    def guardar(self):
        if not self.app._tiene_permiso('gestionar_configuracion'):
            return
        try:
            c = self.leer()
            nuevos = ConfiguracionService.actualizar(self.app.datos, c)
            if self.app._guardar_nuevos_datos(nuevos):
                self.mostrar(ConfiguracionService.generar_bloques(c))
                messagebox.showinfo('Configuración', 'Cambios guardados.', parent=self)
        except ValueError as error:
            messagebox.showerror('Configuración', str(error), parent=self)
