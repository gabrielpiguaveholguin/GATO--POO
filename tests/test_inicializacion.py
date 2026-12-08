import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from repositories.json_repository import RepositorioJSON
from services.inicializacion_service import InicializacionService
from services.usuario_service import UsuarioService
from services.configuracion_service import ConfiguracionService
from services.autenticacion_service import AutenticacionService


class TestInicializacion(unittest.TestCase):

    def setUp(self):
        self.temporal = TemporaryDirectory()
        self.addCleanup(self.temporal.cleanup)

        ruta = Path(self.temporal.name)

        self.repo = RepositorioJSON(
            directorio=str(ruta / "data"),
            archivo_antiguo=str(ruta / "datos.json")
        )

        self.servicio = InicializacionService(self.repo)

    def test_crear_administrador(self):
        self.servicio.inicializar()

        usuarios = UsuarioService(self.repo)
        admin = usuarios.buscar_usuario("admin")

        self.assertIsNotNone(admin)
        self.assertEqual(admin["rol"], "administrador")
        self.assertTrue(admin["activo"])

    def test_configuracion_inicial(self):
        self.servicio.inicializar()

        datos = self.repo.cargar()

        configuracion = (
            ConfiguracionService.obtener_configuracion(datos)
        )

        self.assertEqual(
            configuracion["dias"],
            [
                "Lunes",
                "Martes",
                "Miércoles",
                "Jueves",
                "Viernes"
            ]
        )

        self.assertEqual(configuracion["inicio"], "07:00")
        self.assertEqual(configuracion["fin"], "18:00")
        self.assertEqual(configuracion["duracion"], 60)

    def test_no_duplicar_administrador(self):
        self.servicio.inicializar()
        self.servicio.inicializar()

        usuarios = UsuarioService(self.repo).obtener_usuarios()

        self.assertEqual(len(usuarios), 1)

    def test_conservar_usuario_existente(self):
        usuarios = UsuarioService(self.repo)

        usuarios.registrar_usuario(
            usuario="administrador_local",
            clave="Clave123",
            rol="administrador"
        )

        anteriores = usuarios.obtener_usuarios()

        self.servicio.inicializar()

        actuales = usuarios.obtener_usuarios()

        self.assertEqual(anteriores, actuales)
        self.assertIsNone(usuarios.buscar_usuario("admin"))

    def test_conservar_clave_modificada(self):
        self.servicio.inicializar()

        usuarios = UsuarioService(self.repo)

        usuarios.cambiar_clave("admin", "NuevaClave123")

        anterior = usuarios.buscar_usuario("admin")

        self.servicio.inicializar()

        actual = usuarios.buscar_usuario("admin")

        self.assertEqual(
            anterior["clave_hash"],
            actual["clave_hash"]
        )

    def test_conservar_configuracion(self):
        self.servicio.inicializar()

        datos = self.repo.cargar()

        datos["configuracion"]["horarios"]["inicio"] = "08:00"
        datos["configuracion"]["ultimo_id_docente"] = 15

        self.repo.guardar(datos)

        self.servicio.inicializar()

        actuales = self.repo.cargar()

        self.assertEqual(
            actuales["configuracion"]["horarios"]["inicio"],
            "08:00"
        )

        self.assertEqual(
            actuales["configuracion"]["ultimo_id_docente"],
            15
        )

    def test_instalacion_antigua_sin_usuarios(self):
        datos = self.repo.cargar()
        self.repo.guardar(datos)

        self.servicio.inicializar()

        usuarios = UsuarioService(self.repo).obtener_usuarios()

        self.assertEqual(usuarios, [])

    def test_compatibilidad_configuracion_anterior(self):
        datos = self.repo.cargar()

        datos["configuracion"] = {
            "dias": ["Lunes", "Martes"],
            "inicio": "08:00",
            "fin": "17:00"
        }

        self.repo.guardar(datos)

        self.servicio.inicializar()

        actuales = self.repo.cargar()

        configuracion = (
            ConfiguracionService.obtener_configuracion(actuales)
        )

        self.assertEqual(configuracion["inicio"], "08:00")
        self.assertEqual(configuracion["fin"], "17:00")
        self.assertEqual(
            configuracion["dias"],
            ["Lunes", "Martes"]
        )

    def test_contador_inicial(self):
        self.servicio.inicializar()

        datos = self.repo.cargar()

        self.assertEqual(
            datos["configuracion"]["ultimo_id_docente"],
            0
        )


    def test_recuperar_contador_docentes(self):
        datos = self.repo.cargar()

        datos["docentes"] = [
            {
                "id": "DOC-005",
                "nombre": "Juan Perez",
                "identificacion": "1234567890"
            }
        ]

        datos["materias"] = [
            {
                "codigo": "POO-001",
                "nombre": "Programación Orientada a Objetos"
            }
        ]

        datos["asignaciones"] = [
            {
                "docente_id": "DOC-005",
                "materia_codigo": "POO-001"
            }
        ]

        datos["configuracion"] = {}

        self.repo.guardar(datos)

        self.servicio.inicializar()

        actuales = self.repo.cargar()

        self.assertEqual(
            actuales["configuracion"]["ultimo_id_docente"],
            5
        )

        self.assertEqual(
            actuales["docentes"],
            datos["docentes"]
        )


if __name__ == "__main__":
    unittest.main()