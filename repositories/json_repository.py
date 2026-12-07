import json
from pathlib import Path

from repositories.interfaces import RepositorioAcademico
from services.validacion_service import ValidacionService


class RepositorioJSON(RepositorioAcademico):

    ARCHIVOS = {
        "docentes": "docentes.json",
        "cursos": "cursos.json",
        "materias": "materias.json",
        "asignaciones": "asignaciones.json",
        "configuracion": "configuracion.json",
        "usuarios": "usuarios.json",
        "aulas": "aulas.json",
        "horarios": "horarios.json",
    }

    def __init__(self, directorio="data", archivo_antiguo="datos.json"):
        self.directorio = Path(directorio)
        self.archivo_antiguo = Path(archivo_antiguo)

    def _guardar_archivo(self, ruta, datos):
        temporal = ruta.with_suffix(ruta.suffix + ".tmp")

        try:
            ruta.parent.mkdir(parents=True, exist_ok=True)

            with temporal.open("w", encoding="utf-8") as archivo:
                json.dump(
                    datos,
                    archivo,
                    ensure_ascii=False,
                    indent=4
                )

            temporal.replace(ruta)

        except OSError as error:
            if temporal.exists():
                temporal.unlink()

            raise RuntimeError(
                f"No se pudo guardar {ruta.name}: {error}"
            ) from error

    def _cargar_archivo(self, ruta, valor_inicial):
        if not ruta.exists():
            return valor_inicial

        try:
            with ruta.open("r", encoding="utf-8") as archivo:
                return json.load(archivo)

        except json.JSONDecodeError as error:
            raise RuntimeError(
                f"El archivo {ruta.name} está dañado."
            ) from error

        except OSError as error:
            raise RuntimeError(
                f"No se pudo leer {ruta.name}: {error}"
            ) from error

    def _migrar_datos_antiguos(self):
        if not self.archivo_antiguo.exists():
            return None

        try:
            with self.archivo_antiguo.open(
                "r",
                encoding="utf-8"
            ) as archivo:
                datos = json.load(archivo)

            if not isinstance(datos, dict):
                raise RuntimeError(
                    "El archivo antiguo tiene un formato incorrecto."
                )

            return datos

        except json.JSONDecodeError as error:
            raise RuntimeError(
                "No se pudieron recuperar los datos antiguos."
            ) from error

        except OSError as error:
            raise RuntimeError(
                f"No se pudo leer el archivo antiguo: {error}"
            ) from error

    def _preparar_datos(self, datos):
        if not isinstance(datos, dict):
            raise ValueError(
                "Los datos deben tener formato de diccionario."
            )

        return {
            "docentes": datos.get("docentes", []),
            "cursos": datos.get("cursos", []),
            "materias": datos.get("materias", []),
            "asignaciones": datos.get("asignaciones", []),
            "configuracion": datos.get("configuracion", {}),
            "usuarios": datos.get("usuarios", []),
            "aulas": datos.get("aulas", []),
            "horarios": datos.get("horarios", []),
        }

    def guardar(self, datos):
        datos = self._preparar_datos(datos)

        ValidacionService.validar_datos(datos)

        self.directorio.mkdir(parents=True, exist_ok=True)

        for entidad, nombre_archivo in self.ARCHIVOS.items():
            valor = datos[entidad]

            ruta = self.directorio / nombre_archivo

            self._guardar_archivo(ruta, valor)

    def cargar(self):
        self.directorio.mkdir(parents=True, exist_ok=True)

        archivos_existentes = [
            self.directorio / nombre
            for nombre in self.ARCHIVOS.values()
        ]

        almacenamiento_nuevo = any(
            ruta.exists() for ruta in archivos_existentes
        )

        if not almacenamiento_nuevo:
            datos_antiguos = self._migrar_datos_antiguos()

            if datos_antiguos is not None:
                datos_preparados = self._preparar_datos(
                    datos_antiguos
                )

                self.guardar(datos_preparados)

        datos = {}

        for entidad, nombre_archivo in self.ARCHIVOS.items():
            ruta = self.directorio / nombre_archivo

            valor_inicial = (
                {} if entidad == "configuracion" else []
            )

            datos[entidad] = self._cargar_archivo(
                ruta,
                valor_inicial
            )

        ValidacionService.validar_datos(datos)

        return datos
    
    def cargar_usuarios(self):
        datos = self.cargar()
        return datos.get("usuarios", [])

    def guardar_usuarios(self, usuarios):
        datos = self.cargar()
        datos["usuarios"] = usuarios
        self.guardar(datos)