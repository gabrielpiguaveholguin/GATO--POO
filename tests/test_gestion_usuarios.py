import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock

from repositories.json_repository import RepositorioJSON
from services.usuario_service import UsuarioService
from services.autenticacion_service import AutenticacionService
from services.gestion_usuarios_service import GestionUsuarios


class TestGestionUsuarios(unittest.TestCase):

    def setUp(self):
        self.temporal = TemporaryDirectory()
        self.addCleanup(self.temporal.cleanup)

        ruta = Path(self.temporal.name)

        self.repositorio = RepositorioJSON(
            directorio=str(ruta / "data"),
            archivo_antiguo=str(ruta / "inexistente.json")
        )

        datos = self.repositorio.cargar()

        datos["docentes"] = [
            {
                "id": "DOC-001",
                "nombre": "Docente de prueba",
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
                "docente_id": "DOC-001",
                "materia_codigo": "POO-001"
            }
        ]

        datos["usuarios"] = []

        self.repositorio.guardar(datos)

        self.servicio = UsuarioService(self.repositorio)

        self.admin = self.servicio.registrar_usuario(
            "admin_prueba",
            "Admin123",
            "administrador"
        )

        self.auditoria = Mock()

        self.gestion = GestionUsuarios(
            self.repositorio,
            self.admin,
            self.auditoria
        )

    def crear_docente(self):
        self.gestion.registrar_usuario(
            "profesor1",
            "Clave123",
            "docente",
            "DOC-001"
        )

        return self.servicio.buscar_usuario("profesor1")

    # 1. Registrar administrador
    def test_registrar_administrador(self):
        self.gestion.registrar_usuario(
            "admin2",
            "Clave123",
            "administrador"
        )

        usuario = self.servicio.buscar_usuario("admin2")

        self.assertIsNotNone(usuario)
        self.assertEqual(usuario["rol"], "administrador")

    # 2. Registrar docente
    def test_registrar_docente(self):
        usuario = self.crear_docente()

        self.assertIsNotNone(usuario)
        self.assertEqual(usuario["rol"], "docente")
        self.assertEqual(usuario["docente_id"], "DOC-001")

    # 3. Rechazar usuarios duplicados
    def test_usuario_duplicado(self):
        self.crear_docente()

        with self.assertRaises(ValueError):
            self.gestion.registrar_usuario(
                "PROFESOR1",
                "Clave123",
                "docente",
                "DOC-001"
            )

    # 4. Validar longitud de contraseña
    def test_clave_invalida(self):
        with self.assertRaises(ValueError):
            self.gestion.registrar_usuario(
                "usuario2",
                "123",
                "administrador"
            )

    # 5. Rechazar docente inexistente
    def test_docente_inexistente(self):
        with self.assertRaises(ValueError):
            self.gestion.registrar_usuario(
                "profesor2",
                "Clave123",
                "docente",
                "DOC-999"
            )

    # 6. Buscar usuario
    def test_buscar_usuario(self):
        self.crear_docente()

        usuario = self.gestion.buscar_usuario("profesor1")

        self.assertIsNotNone(usuario)
        self.assertEqual(usuario["usuario"], "profesor1")

    # 7. Listar usuarios sin mostrar contraseñas
    def test_listar_usuarios(self):
        self.crear_docente()

        usuarios = self.gestion.listar_usuarios()

        self.assertEqual(len(usuarios), 2)

        for usuario in usuarios:
            self.assertNotIn("clave_hash", usuario)

    # 8. Cambiar contraseña
    def test_cambiar_clave(self):
        anterior = self.crear_docente()["clave_hash"]
        self.gestion.cambiar_clave("profesor1", "NuevaClave123")
        usuario = self.servicio.buscar_usuario("profesor1")
        self.assertNotEqual(usuario["clave_hash"], anterior)
        self.assertTrue(AutenticacionService.verificar_clave(
            "NuevaClave123", usuario["clave_hash"]
        ))
        self.assertFalse(AutenticacionService.verificar_clave(
            "Clave123", usuario["clave_hash"]
        ))
        usuarios = self.repositorio.cargar_usuarios()
        self.assertIsNotNone(AutenticacionService.autenticar(
            "profesor1", "NuevaClave123", usuarios
        ))
        self.assertIsNone(AutenticacionService.autenticar(
            "profesor1", "Clave123", usuarios
        ))

    # 9. Desactivar usuario
    def test_desactivar_usuario(self):
        usuario = self.crear_docente()

        self.gestion.cambiar_estado(
            usuario["id"],
            False
        )

        actualizado = self.servicio.buscar_usuario("profesor1")

        self.assertFalse(actualizado["activo"])
        self.assertIsNone(AutenticacionService.autenticar(
            "profesor1", "Clave123", self.repositorio.cargar_usuarios()
        ))

    # 10. Activar usuario
    def test_activar_usuario(self):
        usuario = self.crear_docente()

        self.gestion.cambiar_estado(usuario["id"], False)
        self.gestion.cambiar_estado(usuario["id"], True)

        actualizado = self.servicio.buscar_usuario("profesor1")

        self.assertTrue(actualizado["activo"])
        self.assertIsNotNone(AutenticacionService.autenticar(
            "profesor1", "Clave123", self.repositorio.cargar_usuarios()
        ))

    # 11. Eliminar usuario
    def test_eliminar_usuario(self):
        usuario = self.crear_docente()

        self.gestion.eliminar_usuario(usuario["id"])

        self.assertIsNone(
            self.servicio.buscar_usuario("profesor1")
        )

    # 12. Impedir eliminar la cuenta propia
    def test_no_eliminar_cuenta_propia(self):
        with self.assertRaises((ValueError, PermissionError)):
            self.gestion.eliminar_usuario(
                self.admin["id"]
            )

        self.assertIsNotNone(
            self.servicio.buscar_usuario("admin_prueba")
        )

    # 13. Impedir desactivar la cuenta propia
    def test_no_desactivar_cuenta_propia(self):
        with self.assertRaises((ValueError, PermissionError)):
            self.gestion.cambiar_estado(
                self.admin["id"],
                False
            )

        usuario = self.servicio.buscar_usuario("admin_prueba")

        self.assertTrue(usuario["activo"])

    # 14. Denegar acceso a docentes
    def test_permisos_docente(self):
        docente = self.crear_docente()

        with self.assertRaises(PermissionError):
            gestion_docente = GestionUsuarios(
                self.repositorio,
                docente
            )

            gestion_docente.listar_usuarios()

    # 15. Verificar registro de auditoría
    def test_auditoria(self):
        self.crear_docente()

        self.auditoria.registrar.assert_called()

        registros = str(
            self.auditoria.registrar.call_args_list
        )

        usuario = self.servicio.buscar_usuario("profesor1")

        self.assertNotIn("Clave123", registros)
        self.assertNotIn(usuario["clave_hash"], registros)

    # 16. Proteger al último administrador activo
    def test_ultimo_administrador(self):
        with self.assertRaises((ValueError, PermissionError)):
            self.gestion.eliminar_usuario(self.admin["id"])

        with self.assertRaises((ValueError, PermissionError)):
            self.gestion.cambiar_estado(
                self.admin["id"],
                False
            )

        administradores = [
            usuario
            for usuario in self.servicio.listar_usuarios()
            if usuario["rol"] == "administrador"
            and usuario["activo"]
        ]

        self.assertEqual(len(administradores), 1)


if __name__ == "__main__":
    unittest.main()