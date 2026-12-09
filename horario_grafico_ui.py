import tkinter as tk
from tkinter import ttk, messagebox

from services.horario_grafico_service import (
    HorarioGraficoService as Servicio
)
from services.configuracion_service import ConfiguracionService


class HorarioGraficoUI(tk.Toplevel):

    def __init__(self, padre, repo):
        super().__init__(padre)

        self.repo = repo
        self.title("GATO - Horario semanal")
        from tema_ui import ajustar_ventana
        ajustar_ventana(self, 1150, 720, (750, 450))

        principal = ttk.Frame(self, padding=12)
        principal.pack(fill="both", expand=True)

        ttk.Label(
            principal,
            text="Calendario semanal de horarios",
            font=("Segoe UI", 17, "bold")
        ).pack(pady=(0, 12))

        filtros = ttk.LabelFrame(
            principal, text="Filtros", padding=8
        )
        filtros.pack(fill="x", pady=(0, 8))

        self.filtros = {}
        self.mapas = {}

        for i, (titulo, clave) in enumerate([
            ("Docente", "docente"),
            ("Curso", "curso"),
            ("Aula", "aula")
        ]):
            ttk.Label(filtros, text=titulo).grid(
                row=0, column=i, sticky="w", padx=4
            )

            combo = ttk.Combobox(
                filtros, state="readonly", width=22
            )
            combo.grid(
                row=1, column=i, sticky="ew", padx=4
            )

            combo.bind(
                "<<ComboboxSelected>>",
                lambda evento: self.dibujar()
            )

            filtros.columnconfigure(i, weight=1)
            self.filtros[clave] = combo

        ttk.Button(
            filtros, text="Actualizar",
            command=self.refrescar
        ).grid(row=1, column=3, padx=4)

        ttk.Button(
            filtros, text="Mostrar todos",
            command=self.limpiar
        ).grid(row=1, column=4, padx=4)

        self.estado = ttk.Label(principal, text="")
        self.estado.pack(anchor="w", pady=4)

        contenedor = ttk.Frame(principal)
        contenedor.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(
            contenedor,
            background="#FFFFFF",
            highlightthickness=0
        )

        vertical = ttk.Scrollbar(
            contenedor,
            orient="vertical",
            command=self.canvas.yview
        )

        horizontal = ttk.Scrollbar(
            contenedor,
            orient="horizontal",
            command=self.canvas.xview
        )

        self.canvas.configure(
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set
        )

        self.canvas.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")

        contenedor.rowconfigure(0, weight=1)
        contenedor.columnconfigure(0, weight=1)

        ttk.Label(
            principal,
            text="Haz clic sobre una clase para ver sus detalles."
        ).pack(anchor="w", pady=6)

        self.canvas.bind(
            "<MouseWheel>",
            lambda e: self.canvas.yview_scroll(
                -int(e.delta / 120), "units"
            )
        )

        self.refrescar()

    def refrescar(self):
        try:
            self.datos = self.repo.cargar()

            for clave, entidad, campo in [
                ("docente", "docentes", "id"),
                ("curso", "cursos", "codigo"),
                ("aula", "aulas", "codigo")
            ]:
                combo = self.filtros[clave]
                anterior = combo.get()

                mapa = {"Todos": ""}

                for registro in self.datos.get(entidad, []):
                    codigo = registro[campo]
                    nombre = registro.get("nombre", "")

                    etiqueta = (
                        f"{codigo} - {nombre}"
                        if nombre else codigo
                    )

                    mapa[etiqueta] = codigo

                self.mapas[clave] = mapa
                combo["values"] = list(mapa)
                combo.set(
                    anterior if anterior in mapa else "Todos"
                )

            self.dibujar()

        except (ValueError, RuntimeError, OSError) as error:
            messagebox.showerror(
                "Error de horarios", str(error), parent=self
            )

    def limpiar(self):
        for combo in self.filtros.values():
            combo.set("Todos")

        self.dibujar()

    def dibujar(self):
        self.canvas.delete("all")

        filtros = {
            clave: self.mapas[clave].get(combo.get(), "")
            for clave, combo in self.filtros.items()
        }

        horarios = Servicio.filtrar(self.datos, **filtros)

        config = ConfiguracionService.obtener_configuracion(
            self.datos
        )

        dias = list(config.get("dias", []))

        for horario in horarios:
            if horario["dia"] not in dias:
                dias.append(horario["dia"])

        if not dias:
            dias = [
                "Lunes", "Martes", "Miercoles",
                "Jueves", "Viernes"
            ]

        inicio, fin = Servicio.limites(
            horarios,
            config.get("inicio", "07:00"),
            config.get("fin", "18:00")
        )

        bloques = Servicio.distribuir(horarios)

        margen = 75
        cabecera = 42
        escala = 1.2

        simultaneas = max(
            (h["columnas"] for h in bloques), default=1
        )

        ancho_dia = max(190, simultaneas * 145)

        ancho = margen + ancho_dia * len(dias)
        alto = cabecera + (fin - inicio) * escala

        self.canvas.configure(
            scrollregion=(0, 0, ancho, alto + 25)
        )

        self.canvas.create_rectangle(
            0, 0, ancho, cabecera,
            fill="#1E293B", outline=""
        )

        self.canvas.create_text(
            margen / 2, cabecera / 2,
            text="Hora", fill="white",
            font=("Segoe UI", 10, "bold")
        )

        for i, dia in enumerate(dias):
            x = margen + i * ancho_dia

            self.canvas.create_text(
                x + ancho_dia / 2,
                cabecera / 2,
                text=dia,
                fill="white",
                font=("Segoe UI", 11, "bold")
            )

            self.canvas.create_line(
                x, cabecera, x, alto,
                fill="#CBD5E1"
            )

        for minuto in range(inicio, fin + 1, 30):
            y = cabecera + (minuto - inicio) * escala

            self.canvas.create_line(
                margen, y, ancho, y,
                fill="#E2E8F0"
            )

            self.canvas.create_text(
                margen / 2, y + 9,
                text=Servicio.hora(minuto),
                fill="#475569",
                font=("Segoe UI", 9)
            )

        materias = {
            m["codigo"]: m["nombre"]
            for m in self.datos.get("materias", [])
        }

        docentes = {
            d["id"]: d["nombre"]
            for d in self.datos.get("docentes", [])
        }

        aulas = {
            a["codigo"]: a["nombre"]
            for a in self.datos.get("aulas", [])
        }

        for h in bloques:
            indice = dias.index(h["dia"])
            ancho_bloque = ancho_dia / h["columnas"]

            x1 = (
                margen + indice * ancho_dia
                + h["columna"] * ancho_bloque + 3
            )

            x2 = x1 + ancho_bloque - 6

            y1 = (
                cabecera
                + (h["inicio_min"] - inicio) * escala
            )

            y2 = (
                cabecera
                + (h["fin_min"] - inicio) * escala
            )

            materia = materias.get(
                h["materia_codigo"], h["materia_codigo"]
            )

            docente = docentes.get(
                h["docente_id"], h["docente_id"]
            )

            aula = aulas.get(
                h["aula_codigo"], h["aula_codigo"]
            )

            etiqueta = "clase_" + str(h["id"])

            self.canvas.create_rectangle(
                x1, y1, x2, y2,
                fill=Servicio.color(h["materia_codigo"]),
                outline="",
                tags=(etiqueta,)
            )

            lineas = [
                f'{h["hora_inicio"]} - {h["hora_fin"]}',
                materia,
                f'Curso: {h["curso_codigo"]}',
                f'Aula: {h["aula_codigo"]}',
                docente
            ]

            cantidad = max(0, int((y2 - y1 - 6) / 15))
            texto = "\n".join(lineas[:cantidad])

            if texto:
                self.canvas.create_text(
                    (x1 + x2) / 2,
                    y1 + 3,
                    anchor="n",
                    text=texto,
                    fill="white",
                    font=("Segoe UI", 9),
                    tags=(etiqueta,)
                )

            detalle = (
                f"Materia: {materia}\n"
                f"Docente: {docente}\n"
                f'Curso: {h["curso_codigo"]}\n'
                f'Aula: {aula}\n'
                f'Dia: {h["dia"]}\n'
                f'Hora: {h["hora_inicio"]} - {h["hora_fin"]}'
            )

            self.canvas.tag_bind(
                etiqueta,
                "<Button-1>",
                lambda evento, d=detalle: messagebox.showinfo(
                    "Detalles de la clase", d, parent=self
                )
            )

        self.estado.configure(
            text=f"Clases encontradas: {len(horarios)}"
        )

        if not horarios:
            self.canvas.create_text(
                ancho / 2, cabecera + 80,
                text="No hay horarios para mostrar.",
                fill="#64748B",
                font=("Segoe UI", 13)
            )
