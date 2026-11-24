import json
from pathlib import Path

from repositories.interfaces import RepositorioAcademico


class RepositorioJSON(RepositorioAcademico):

    def __init__(self, ruta):
        self.ruta = Path(ruta)

    def guardar(self, datos):

        temporal = self.ruta.with_suffix(
            self.ruta.suffix + '.tmp'
        )

        try:

            self.ruta.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            with temporal.open('w', encoding='utf-8') as archivo:

                json.dump(
                    datos,
                    archivo,
                    ensure_ascii=False,
                    indent=2
                )

            temporal.replace(self.ruta)

        except OSError as error:

            if temporal.exists():
                temporal.unlink()

            raise RuntimeError(
                f'Error al guardar los datos: {error}'
            ) from error

    def cargar(self):

        if not self.ruta.exists():
            return {}

        try:

            with self.ruta.open(
                'r',
                encoding='utf-8'
            ) as archivo:

                datos = json.load(archivo)

            if not isinstance(datos, dict):

                raise RuntimeError(
                    'El archivo JSON tiene un formato incorrecto.'
                )

            return datos

        except json.JSONDecodeError as error:

            raise RuntimeError(
                f'El archivo JSON está dañado: {error}'
            ) from error

        except OSError as error:

            raise RuntimeError(
                f'Error al cargar los datos: {error}'
            ) from error