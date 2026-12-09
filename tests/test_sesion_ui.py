import unittest
from copy import deepcopy
from types import SimpleNamespace

from services.sesion_ui_service import sesion_valida
from services.autenticacion_service import AutenticacionService
from ui import App


class TestSesionUI(unittest.TestCase):

    def setUp(self):
        self.admin = {
            "id": "U01",
            "usuario": "admin_prueba",
            "rol": "administrador",
            "activo": True
        }

        self.docente = {
            "id": "U02",
            "usuario": "docente_prueba",
            "rol": "docente",
            "docente_id": "DOC-001",
            "activo": True
        }

        self.datos = {
            "usuarios": [
                deepcopy(self.admin),
                deepcopy(self.docente)
            ],
            "docentes": [{"id": "DOC-001"}]
        }

    def test_administrador_activo(self):
        self.assertTrue(sesion_valida(self.admin, self.datos))

    def test_docente_activo(self):
        self.assertTrue(sesion_valida(self.docente, self.datos))

    def test_usuario_inactivo(self):
        self.datos["usuarios"][0]["activo"] = False
        self.assertFalse(sesion_valida(self.admin, self.datos))

    def test_rol_desconocido(self):
        self.admin["rol"] = "invitado"
        self.assertFalse(sesion_valida(self.admin, self.datos))

    def test_docente_sin_vinculo(self):
        self.datos["docentes"] = []
        self.assertFalse(sesion_valida(self.docente, self.datos))

    def test_docente_vinculo_ajeno(self):
        self.docente["docente_id"] = "DOC-002"
        self.datos["docentes"].append({"id": "DOC-002"})
        self.assertFalse(sesion_valida(self.docente, self.datos))

    def test_docente_sin_permiso_administrativo(self):
        self.assertFalse(
            AutenticacionService.tiene_permiso(
                self.docente, "gestionar_usuarios"
            )
        )

    def test_docente_consulta_horario(self):
        self.assertTrue(
            AutenticacionService.tiene_permiso(
                self.docente, "consultar_horario"
            )
        )

    def test_bloquear_registro_directo(self):
        app = SimpleNamespace(_tiene_permiso=lambda p: False)
        self.assertIsNone(App._registrar_docente(app))

    def test_bloquear_guardado_directo(self):
        app = SimpleNamespace(_tiene_permiso=lambda p: False)
        self.assertFalse(App._guardar_nuevos_datos(app, {}))


if __name__ == "__main__":
    unittest.main()
