import json
import tempfile
import unittest
import warnings
import zipfile

from pathlib import Path
from unittest.mock import patch

from repositories.json_repository import RepositorioJSON
from services.respaldo_service import RespaldoService
from services.usuario_service import UsuarioService
from services.auditoria_service import AuditoriaService


class TestRespaldoService(unittest.TestCase):

    def setUp(self):
        self.temporal = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporal.cleanup)

        self.base = Path(self.temporal.name)
        self.data = self.base / "data"
        self.destino = self.base / "respaldos"

        self.repositorio = RepositorioJSON(
            directorio=self.data,
            archivo_antiguo=self.base / "inexistente.json"
        )

        self.datos = {
            "docentes": [
                {
                    "id": "p1",
                    "nombre": "Docente de prueba",
                    "identificacion": "123456",
                    "materias": ["MAT01"]
                }
            ],
            "cursos": [
                {
                    "codigo": "C01",
                    "nivel": "Primero",
                    "paralelo": "A"
                }
            ],
            "materias": [
                {
                    "codigo": "MAT01",
                    "nombre": "Matemáticas"
                }
            ],
            "asignaciones": [
                {
                    "docente_id": "p1",
                    "materia_codigo": "MAT01"
                }
            ],
            "configuracion": {
                "institucion": "Institución de prueba",
                "contador_docentes": 10
            },
            "usuarios": [],
            "aulas": [
                {
                    "codigo": "A01",
                    "nombre": "Aula de prueba",
                    "capacidad": 30,
                    "tipo": "Normal"
                }
            ],
            "horarios": []
        }

        self.repositorio.guardar(self.datos)

        usuarios = UsuarioService(self.repositorio)

        self.admin = usuarios.registrar_usuario(
            "admin_prueba",
            "Prueba123",
            "administrador"
        )

        self.docente = usuarios.registrar_usuario(
            "docente_prueba",
            "Prueba456",
            "docente",
            "p1"
        )

        self.auditoria = AuditoriaService(self.data)

        self.auditoria.registrar(
            "admin_prueba",
            "aulas",
            "Registro",
            "Aula de prueba"
        )

        self.servicio = RespaldoService(
            self.repositorio,
            self.destino
        )

    def _modificar_datos(self):
        datos = self.repositorio.cargar()
        datos["aulas"][0]["nombre"] = "Aula modificada"
        self.repositorio.guardar(datos)

    def _crear_zip_modificado(self, modificar):
        original = self.servicio.crear_respaldo(self.admin)

        with zipfile.ZipFile(original, "r") as archivo:
            contenido = {
                nombre: archivo.read(nombre)
                for nombre in archivo.namelist()
            }

        modificar(contenido)

        ruta = self.base / "modificado.zip"

        with zipfile.ZipFile(ruta, "w") as archivo:
            for nombre, datos in contenido.items():
                archivo.writestr(nombre, datos)

        return ruta

    def test_crear_respaldo(self):
        ruta = self.servicio.crear_respaldo(self.admin)

        self.assertTrue(ruta.exists())
        self.assertEqual(ruta.suffix, ".zip")

        manifiesto = self.servicio.validar_respaldo(ruta)

        esperados = set(
            self.repositorio.ARCHIVOS.values()
        ) | {"auditoria.json"}

        self.assertEqual(
            set(manifiesto["archivos"]),
            esperados
        )

    def test_restaurar_datos_originales(self):
        ruta = self.servicio.crear_respaldo(self.admin)

        self._modificar_datos()

        self.servicio.restaurar(ruta, self.admin)

        datos = self.repositorio.cargar()

        self.assertEqual(
            datos["aulas"][0]["nombre"],
            "Aula de prueba"
        )

    def test_conservar_configuracion_y_contador(self):
        original = self.repositorio.cargar()["configuracion"]

        ruta = self.servicio.crear_respaldo(self.admin)

        datos = self.repositorio.cargar()
        datos["configuracion"]["contador_docentes"] = 99
        self.repositorio.guardar(datos)

        self.servicio.restaurar(ruta, self.admin)

        configuracion = self.repositorio.cargar()[
            "configuracion"
        ]

        self.assertEqual(configuracion, original)
        self.assertEqual(
            configuracion["contador_docentes"], 10
        )

    def test_conservar_auditoria(self):
        anteriores = self.auditoria._leer()

        ruta = self.servicio.crear_respaldo(self.admin)

        self.servicio.restaurar(ruta, self.admin)

        registros = self.auditoria._leer()

        self.assertEqual(
            registros[:len(anteriores)],
            anteriores
        )

        self.assertEqual(
            registros[-1]["accion"],
            "Restauración"
        )

    def test_rechazar_zip_corrupto(self):
        ruta = self.base / "corrupto.zip"
        ruta.write_bytes(b"Archivo no valido")

        with self.assertRaises(ValueError):
            self.servicio.validar_respaldo(ruta)

    def test_rechazar_json_invalido(self):
        def modificar(contenido):
            contenido["docentes.json"] = b"{incorrecto"

        ruta = self._crear_zip_modificado(modificar)

        with self.assertRaises(ValueError):
            self.servicio.validar_respaldo(ruta)

    def test_rechazar_archivo_faltante(self):
        def modificar(contenido):
            del contenido["horarios.json"]

            manifiesto = json.loads(
                contenido["manifest.json"]
            )

            manifiesto["archivos"].remove("horarios.json")

            contenido["manifest.json"] = json.dumps(
                manifiesto
            ).encode("utf-8")

        ruta = self._crear_zip_modificado(modificar)

        with self.assertRaises(ValueError):
            self.servicio.validar_respaldo(ruta)

    def test_rechazar_archivo_duplicado(self):
        ruta = self.servicio.crear_respaldo(self.admin)

        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)

            with zipfile.ZipFile(ruta, "a") as archivo:
                archivo.writestr("docentes.json", "[]")

        with self.assertRaises(ValueError):
            self.servicio.validar_respaldo(ruta)

    def test_rechazar_ruta_peligrosa(self):
        def modificar(contenido):
            contenido["../externo.json"] = b"[]"

        ruta = self._crear_zip_modificado(modificar)

        with self.assertRaises(ValueError):
            self.servicio.validar_respaldo(ruta)

    def test_rechazar_archivo_no_permitido(self):
        def modificar(contenido):
            contenido["programa.py"] = b"print('prueba')"

        ruta = self._crear_zip_modificado(modificar)

        with self.assertRaises(ValueError):
            self.servicio.validar_respaldo(ruta)

    def test_rechazar_sin_administrador_activo(self):
        def modificar(contenido):
            usuarios = json.loads(
                contenido["usuarios.json"]
            )

            for usuario in usuarios:
                if usuario["rol"] == "administrador":
                    usuario["activo"] = False

            contenido["usuarios.json"] = json.dumps(
                usuarios
            ).encode("utf-8")

        ruta = self._crear_zip_modificado(modificar)

        with self.assertRaises(ValueError):
            self.servicio.validar_respaldo(ruta)

    def test_docente_no_puede_crear_respaldo(self):
        with self.assertRaises(PermissionError):
            self.servicio.crear_respaldo(self.docente)

    def test_docente_no_puede_restaurar(self):
        ruta = self.servicio.crear_respaldo(self.admin)

        with self.assertRaises(PermissionError):
            self.servicio.restaurar(ruta, self.docente)

    def test_respaldo_preventivo(self):
        ruta = self.servicio.crear_respaldo(self.admin)

        self._modificar_datos()

        preventivo = self.servicio.restaurar(
            ruta, self.admin
        )

        self.assertTrue(preventivo.exists())
        self.assertNotEqual(ruta, preventivo)

        with zipfile.ZipFile(preventivo, "r") as archivo:
            aulas = json.loads(
                archivo.read("aulas.json")
            )

        self.assertEqual(
            aulas[0]["nombre"],
            "Aula modificada"
        )

    def test_recuperar_datos_ante_fallo(self):
        ruta = self.servicio.crear_respaldo(self.admin)

        self._modificar_datos()

        antes = {
            archivo.name: archivo.read_bytes()
            for archivo in self.data.iterdir()
            if archivo.is_file()
        }

        reemplazar = self.servicio._reemplazar_directorio

        def simular_fallo(origen, destino):
            if origen.name == "nuevo":
                raise OSError("Fallo simulado")

            reemplazar(origen, destino)

        with patch.object(
            self.servicio,
            "_reemplazar_directorio",
            side_effect=simular_fallo
        ):
            with self.assertRaises(RuntimeError):
                self.servicio.restaurar(ruta, self.admin)

        despues = {
            archivo.name: archivo.read_bytes()
            for archivo in self.data.iterdir()
            if archivo.is_file()
        }

        self.assertEqual(antes, despues)

    def test_restauracion_invalida_no_modifica_datos(self):
        ruta = self.base / "invalido.zip"
        ruta.write_bytes(b"Respaldo incorrecto")

        antes = self.repositorio.cargar()

        with self.assertRaises(ValueError):
            self.servicio.restaurar(ruta, self.admin)

        self.assertEqual(
            antes,
            self.repositorio.cargar()
        )


if __name__ == "__main__":
    unittest.main()