from tkinter import ttk, messagebox, simpledialog

from services.catalogo_academico_service import (
    CatalogoAcademicoService as Servicio
)


class CatalogoAcademicoUI(ttk.Frame):

    def __init__(self, padre, app):
        super().__init__(padre, padding=10)
        self.app = app

        ttk.Label(
            self,
            text="Gestion de materias por facultad y carrera",
            font=("Segoe UI", 14, "bold")
        ).grid(row=0, column=0, columnspan=3, pady=10)

        ttk.Label(self, text="Facultad:").grid(
            row=1, column=0, sticky="w"
        )

        self.facultad = ttk.Combobox(self, state="readonly")
        self.facultad.grid(row=1, column=1, sticky="ew", pady=4)

        self.facultad.bind(
            "<<ComboboxSelected>>", self.actualizar_carreras
        )

        ttk.Button(
            self, text="Nueva facultad",
            command=self.nueva_facultad
        ).grid(row=1, column=2, padx=5)

        ttk.Label(self, text="Carrera:").grid(
            row=2, column=0, sticky="w"
        )

        self.carrera = ttk.Combobox(self, state="readonly")
        self.carrera.grid(row=2, column=1, sticky="ew", pady=4)

        ttk.Button(
            self, text="Nueva carrera",
            command=self.nueva_carrera
        ).grid(row=2, column=2, padx=5)

        ttk.Label(self, text="Codigo:").grid(
            row=3, column=0, sticky="w"
        )

        self.codigo = ttk.Entry(self)
        self.codigo.grid(row=3, column=1, sticky="ew", pady=4)

        ttk.Label(self, text="Materia:").grid(
            row=4, column=0, sticky="w"
        )

        self.nombre = ttk.Entry(self)
        self.nombre.grid(row=4, column=1, sticky="ew", pady=4)

        botones = ttk.Frame(self)
        botones.grid(row=5, column=0, columnspan=3, pady=10)

        for texto, accion in [
            ("Registrar materia", self.registrar),
            ("Clasificar seleccionada", self.clasificar),
            ("Filtrar", self.filtrar),
            ("Mostrar todas", self.refrescar)
        ]:
            ttk.Button(
                botones, text=texto, command=accion
            ).pack(side="left", padx=3)

        ttk.Button(
            botones,
            text="Eliminar",
            style="Peligro.TButton",
            command=self.eliminar
        ).pack(side="left", padx=3)

        columnas = ("codigo", "nombre", "facultad", "carrera")

        self.tabla = ttk.Treeview(
            self,
            columns=columnas,
            show="headings",
            selectmode="browse",
            height=10
        )

        for columna, titulo, ancho in zip(
            columnas,
            ("Codigo", "Materia", "Facultad", "Carrera"),
            (90, 180, 180, 150)
        ):
            self.tabla.heading(columna, text=titulo)
            self.tabla.column(columna, width=ancho)

        self.tabla.grid(
            row=6, column=0, columnspan=3, sticky="nsew"
        )

        scroll = ttk.Scrollbar(
            self, orient="vertical", command=self.tabla.yview
        )
        scroll.grid(row=6, column=3, sticky="ns")
        self.tabla.configure(yscrollcommand=scroll.set)

        self.columnconfigure(1, weight=1)
        self.rowconfigure(6, weight=1)

        self.refrescar()

    def permitido(self):
        if self.app._tiene_permiso("gestionar_materias"):
            return True

        messagebox.showerror(
            "Acceso denegado",
            "No tienes permisos para gestionar materias."
        )
        return False

    def guardar(self, operacion, *argumentos):
        if not self.permitido():
            return False

        try:
            datos = operacion(self.app.datos, *argumentos)

            if self.app._guardar_nuevos_datos(datos):
                self.refrescar()
                return True

        except (ValueError, RuntimeError, OSError) as error:
            messagebox.showerror("Error", str(error))

        return False

    def actualizar_carreras(self, evento=None):
        carreras = Servicio.carreras(
            self.app.datos, self.facultad.get()
        )

        self.carrera["values"] = carreras

        if self.carrera.get() not in carreras:
            self.carrera.set("")

    def nueva_facultad(self):
        if not self.permitido():
            return

        nombre = simpledialog.askstring(
            "Nueva facultad",
            "Nombre de la facultad:",
            parent=self
        )

        if nombre is not None:
            if self.guardar(Servicio.registrar_facultad, nombre):
                self.facultad.set(nombre.strip())
                self.actualizar_carreras()

    def nueva_carrera(self):
        if not self.permitido():
            return

        facultad = self.facultad.get()

        if not facultad:
            messagebox.showwarning(
                "Facultad", "Selecciona una facultad."
            )
            return

        carrera = simpledialog.askstring(
            "Nueva carrera",
            "Nombre de la carrera:",
            parent=self
        )

        if carrera is not None:
            if self.guardar(
                Servicio.registrar_carrera, facultad, carrera
            ):
                self.carrera.set(carrera.strip())

    def registrar(self):
        if self.guardar(
            Servicio.registrar_materia,
            self.codigo.get(),
            self.nombre.get(),
            self.facultad.get(),
            self.carrera.get()
        ):
            self.codigo.delete(0, "end")
            self.nombre.delete(0, "end")

            messagebox.showinfo(
                "Registro exitoso",
                "Materia registrada correctamente."
            )

    def clasificar(self):
        if not self.permitido():
            return

        seleccion = self.tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Seleccion", "Selecciona una materia de la tabla.",
                parent=self
            )
            return

        codigo = seleccion[0]
        facultad = self.facultad.get()
        carrera = self.carrera.get()

        if not facultad or not carrera:
            messagebox.showwarning(
                "Clasificacion",
                "Selecciona la facultad y la carrera de destino.",
                parent=self
            )
            return

        if carrera not in Servicio.carreras(self.app.datos, facultad):
            messagebox.showwarning(
                "Clasificacion",
                "La carrera no pertenece a la facultad.",
                parent=self
            )
            return

        materia = next(
            (m for m in self.app.datos["materias"]
             if m["codigo"] == codigo),
            None
        )

        if materia is None:
            messagebox.showwarning(
                "Clasificacion", "La materia ya no existe.",
                parent=self
            )
            self.refrescar()
            return

        if (materia.get("facultad"), materia.get("carrera")) == (facultad, carrera):
            messagebox.showinfo(
                "Sin cambios", "La materia ya tiene esa clasificacion.",
                parent=self
            )
            return

        if not messagebox.askyesno(
            "Confirmar clasificacion",
            f"Materia: {materia['nombre']}\n"
            f"Facultad: {facultad}\nCarrera: {carrera}\n\n"
            "Deseas guardar esta clasificacion?",
            parent=self
        ):
            return

        if self.guardar(
            Servicio.clasificar_materia, codigo, facultad, carrera
        ):
            messagebox.showinfo(
                "Clasificacion",
                "Materia clasificada correctamente.",
                parent=self
            )

    def eliminar(self):
        if not self.permitido():
            return

        seleccion = self.tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Seleccion", "Selecciona una materia de la tabla.",
                parent=self
            )
            return

        codigo = seleccion[0]
        valores = self.tabla.item(codigo, "values")

        if not messagebox.askyesno(
            "Confirmar eliminacion",
            f"Deseas eliminar {codigo} - {valores[1]}?",
            parent=self
        ):
            return

        if self.guardar(Servicio.eliminar_materia, codigo):
            messagebox.showinfo(
                "Eliminacion", "Materia eliminada correctamente.",
                parent=self
            )

    def mostrar(self, materias):
        seleccion = self.tabla.selection()
        self.tabla.delete(*self.tabla.get_children())

        for materia in materias:
            self.tabla.insert(
                "", "end",
                iid=str(materia["codigo"]),
                values=(
                    materia["codigo"],
                    materia["nombre"],
                    materia.get("facultad", "Sin clasificar"),
                    materia.get("carrera", "Sin clasificar")
                )
            )

        if seleccion and self.tabla.exists(seleccion[0]):
            self.tabla.selection_set(seleccion[0])
            self.tabla.focus(seleccion[0])

    def filtrar(self):
        self.mostrar(
            Servicio.filtrar_materias(
                self.app.datos,
                self.facultad.get(),
                self.carrera.get()
            )
        )

    def refrescar(self):
        facultades = [
            f["nombre"]
            for f in Servicio.facultades(self.app.datos)
        ]

        self.facultad["values"] = facultades

        if self.facultad.get() not in facultades:
            self.facultad.set("")

        self.actualizar_carreras()
        self.mostrar(self.app.datos["materias"])
