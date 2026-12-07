import os
import tkinter as tk

from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from datetime import datetime


class RespaldoFrame(ttk.Frame):

    def __init__(self, parent, servicio, usuario_actual):
        super().__init__(parent, padding=20)

        self.servicio = servicio
        self.usuario_actual = usuario_actual
        self.ruta_zip = None

        self._crear_interfaz()

    def _crear_interfaz(self):

        ttk.Label(
            self,
            text="Respaldo y restauración",
            font=("Arial", 18, "bold")
        ).pack(pady=(0, 10))

        ttk.Label(
            self,
            text="Administre las copias de seguridad de GATO."
        ).pack(pady=5)

        marco = ttk.LabelFrame(
            self,
            text="Crear respaldo",
            padding=15
        )
        marco.pack(fill="x", pady=10)

        self.destino_texto = tk.StringVar(
            value=f"Destino: {self.servicio.destino}"
        )

        ttk.Label(
            marco,
            textvariable=self.destino_texto,
            wraplength=550
        ).pack(pady=5)

        acciones = ttk.Frame(marco)
        acciones.pack(pady=5)

        ttk.Button(
            acciones,
            text="Cambiar destino",
            command=self._cambiar_destino
        ).pack(side="left", padx=5)

        ttk.Button(
            acciones,
            text="Abrir carpeta",
            command=self._abrir_carpeta
        ).pack(side="left", padx=5)

        ttk.Button(
            acciones,
            text="Crear respaldo",
            command=self._crear_respaldo
        ).pack(side="left", padx=5)

        restauracion = ttk.LabelFrame(
            self,
            text="Restaurar respaldo",
            padding=15
        )
        restauracion.pack(fill="x", pady=10)

        self.archivo = tk.StringVar(
            value="Ningún archivo seleccionado"
        )

        ttk.Label(
            restauracion,
            textvariable=self.archivo,
            wraplength=550
        ).pack(pady=5)

        botones = ttk.Frame(restauracion)
        botones.pack(pady=5)

        ttk.Button(
            botones,
            text="Seleccionar ZIP",
            command=self._seleccionar_zip
        ).pack(side="left", padx=5)

        ttk.Button(
            botones,
            text="Validar",
            command=self._validar_respaldo
        ).pack(side="left", padx=5)

        self.boton_restaurar = ttk.Button(
            botones,
            text="Restaurar",
            command=self._restaurar,
            state="disabled"
        )
        self.boton_restaurar.pack(side="left", padx=5)

        ttk.Label(
            self,
            text=(
                "Importante: los respaldos contienen datos "
                "confidenciales. Guárdelos en un lugar seguro."
            ),
            wraplength=550
        ).pack(side="bottom", pady=(10, 0))

        ttk.Label(
            self,
            text="Información del respaldo:",
            font=("Arial", 11, "bold")
        ).pack(anchor="w", pady=5)

        marco_informacion = ttk.Frame(self)
        marco_informacion.pack(fill="both", expand=True)

        desplazamiento = ttk.Scrollbar(
            marco_informacion,
            orient="vertical"
        )
        desplazamiento.pack(side="right", fill="y")

        self.informacion = tk.Text(
            marco_informacion,
            height=7,
            width=65,
            wrap="word",
            state="disabled",
            yscrollcommand=desplazamiento.set
        )
        self.informacion.pack(
            side="left",
            fill="both",
            expand=True
        )

        desplazamiento.config(
            command=self.informacion.yview
        )

    def _mostrar_informacion(self, texto):
        self.informacion.config(state="normal")
        self.informacion.delete("1.0", tk.END)
        self.informacion.insert(tk.END, texto)
        self.informacion.config(state="disabled")

    def _formatear_fecha(self, fecha):
        return datetime.fromisoformat(fecha).strftime(
            "%d/%m/%Y %H:%M:%S"
        )

    def _cambiar_destino(self):
        destino_actual = self.servicio.destino

        ruta = filedialog.askdirectory(
            parent=self,
            title="Seleccionar carpeta de respaldos",
            initialdir=str(
                destino_actual
                if destino_actual.exists()
                else Path.home()
            )
        )

        if not ruta:
            return

        try:
            destino = Path(ruta).resolve()
            proyecto = Path(__file__).resolve().parent

            if (
                destino == proyecto
                or proyecto in destino.parents
            ):
                raise ValueError(
                    "Seleccione una carpeta fuera del proyecto."
                )

            servicio = type(self.servicio)(
                self.servicio.repositorio,
                destino
            )

            self.servicio = servicio

            self.destino_texto.set(
                f"Destino: {self.servicio.destino}"
            )

            self._mostrar_informacion(
                "Destino actualizado correctamente.\n\n"
                f"Nueva ubicación:\n{destino}"
            )

        except Exception as error:
            messagebox.showerror(
                "Destino inválido",
                str(error),
                parent=self
            )

    def _abrir_carpeta(self):
        try:
            self.servicio.destino.mkdir(
                parents=True,
                exist_ok=True
            )

            os.startfile(str(self.servicio.destino))

        except Exception as error:
            messagebox.showerror(
                "Error",
                str(error),
                parent=self
            )

    def _crear_respaldo(self):
        try:
            ruta = self.servicio.crear_respaldo(
                self.usuario_actual
            )

            manifiesto = self.servicio.validar_respaldo(ruta)

            fecha = self._formatear_fecha(
                manifiesto["fecha"]
            )

            self._mostrar_informacion(
                "Respaldo creado correctamente.\n\n"
                f"Archivo: {ruta.name}\n"
                f"Ubicación: {ruta.parent}\n"
                f"Fecha: {fecha}\n\n"
                "Archivos incluidos:\n"
                + "\n".join(manifiesto["archivos"])
            )

            messagebox.showinfo(
                "Respaldo",
                "Copia de seguridad creada correctamente.\n\n"
                "Puede localizarla con el botón Abrir carpeta.",
                parent=self
            )

        except Exception as error:
            messagebox.showerror(
                "Error",
                str(error),
                parent=self
            )

    def _seleccionar_zip(self):
        destino = self.servicio.destino

        ruta = filedialog.askopenfilename(
            parent=self,
            title="Seleccionar respaldo",
            initialdir=str(
                destino if destino.exists() else Path.home()
            ),
            filetypes=[("Archivos ZIP", "*.zip")]
        )

        if ruta:
            self.ruta_zip = Path(ruta)

            self.archivo.set(self.ruta_zip.name)

            self.boton_restaurar.config(state="disabled")

            self._mostrar_informacion(
                "Archivo seleccionado. Valide el respaldo."
            )

    def _validar_respaldo(self):
        self.boton_restaurar.config(state="disabled")

        if self.ruta_zip is None:
            messagebox.showwarning(
                "Advertencia",
                "Seleccione un archivo ZIP.",
                parent=self
            )
            return

        try:
            manifiesto = self.servicio.validar_respaldo(
                self.ruta_zip
            )

            fecha = self._formatear_fecha(
                manifiesto["fecha"]
            )

            self._mostrar_informacion(
                "Respaldo válido.\n\n"
                f"Archivo: {self.ruta_zip.name}\n"
                f"Fecha: {fecha}\n"
                f"Versión: {manifiesto['version']}\n\n"
                "Archivos incluidos:\n"
                + "\n".join(manifiesto["archivos"])
            )

            self.boton_restaurar.config(state="normal")

        except Exception as error:
            self._mostrar_informacion("Respaldo inválido.")

            messagebox.showerror(
                "Error de validación",
                str(error),
                parent=self
            )

    def _restaurar(self):
        if self.ruta_zip is None:
            return

        confirmar = messagebox.askyesno(
            "Confirmar restauración",
            "Se reemplazarán los datos actuales.\n\n"
            "Se creará un respaldo preventivo.\n"
            "Asegúrese de que no existan otros procesos "
            "utilizando los datos.\n\n"
            "¿Desea continuar?",
            parent=self
        )

        if not confirmar:
            return

        try:
            preventivo = self.servicio.restaurar(
                self.ruta_zip,
                self.usuario_actual
            )

        except Exception as error:
            self.boton_restaurar.config(state="disabled")

            messagebox.showerror(
                "Error de restauración",
                str(error),
                parent=self
            )
            return

        self._mostrar_informacion(
            "Restauración completada.\n\n"
            f"Respaldo preventivo:\n{preventivo.name}\n\n"
            f"Ubicación:\n{preventivo.parent}\n\n"
            "Debe reiniciar el sistema."
        )

        messagebox.showinfo(
            "Restauración completada",
            "Los datos fueron restaurados correctamente.\n"
            "La aplicación se cerrará para evitar "
            "sobrescribir los datos restaurados.",
            parent=self
        )

        self.winfo_toplevel().destroy()