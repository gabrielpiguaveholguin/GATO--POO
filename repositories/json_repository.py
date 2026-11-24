import json
from pathlib import Path

from repositories.interfaces import RepositorioAcademico


class RepositorioJSON(RepositorioAcademico):

    ARCHIVOS = {
        'estudiantes': 'estudiantes.json',
        'docentes': 'docentes.json',
        'cursos': 'cursos.json',
        'configuracion': 'configuracion.json'
    }


    def __init__(self, directorio='data', archivo_antiguo='datos.json'):

        self.directorio = Path(directorio)
        self.archivo_antiguo = Path(archivo_antiguo)

    def _guardar_archivo(self, ruta, datos):

        temporal = ruta.with_suffix(ruta.suffix + '.tmp')

        try:

            ruta.parent.mkdir(parents=True, exist_ok=True)

            with temporal.open('w', encoding='utf-8') as archivo:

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

            raise RuntimeError(f'No se pudo guardar {ruta.name}: {error}') from error

    def _cargar_archivo(self, ruta, valor_inicial):

        if not ruta.exists():
            return valor_inicial

        try:

            with ruta.open('r', encoding='utf-8') as archivo:
                return json.load(archivo)

        except json.JSONDecodeError as error:

            raise RuntimeError(f'El archivo {ruta.name} está dañado.') from error

        except OSError as error:

            raise RuntimeError(f'No se pudo leer {ruta.name}: {error}') from error

    def _migrar_datos_antiguos(self):

        if not self.archivo_antiguo.exists():
            return None

        try:

            with self.archivo_antiguo.open('r',encoding='utf-8') as archivo:

                datos = json.load(archivo)

            if not isinstance(datos, dict):
                raise RuntimeError('El archivo antiguo tiene un formato incorrecto.')
            
            return datos

        except json.JSONDecodeError as error:

            raise RuntimeError('No se pudieron recuperar los datos antiguos.') from error

    def guardar(self, datos):

        self.directorio.mkdir(parents=True, exist_ok=True)

        for entidad, nombre_archivo in self.ARCHIVOS.items():

            valor = datos.get(
                entidad,
                {} if entidad == 'configuracion' else [])

            ruta = self.directorio / nombre_archivo

            self._guardar_archivo(ruta, valor)

    def cargar(self):

        self.directorio.mkdir(parents=True, exist_ok=True)

        archivos_existentes = [
            self.directorio / nombre
            for nombre in self.ARCHIVOS.values()
        ]

        almacenamiento_nuevo = any(
            ruta.exists() for ruta in archivos_existentes)

        if not almacenamiento_nuevo:

            datos_antiguos = self._migrar_datos_antiguos()

            if datos_antiguos is not None:

                self.guardar(datos_antiguos)

        datos = {}

        for entidad, nombre_archivo in self.ARCHIVOS.items():

            ruta = self.directorio / nombre_archivo

            valor_inicial = ({} if entidad == 'configuracion' else [])

            datos[entidad] = self._cargar_archivo(ruta,valor_inicial)

        return datos