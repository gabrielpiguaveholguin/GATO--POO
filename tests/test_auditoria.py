import tempfile
import unittest
from pathlib import Path
from services.auditoria_service import AuditoriaService


class TestAuditoria(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.s = AuditoriaService(self.tmp.name)
        self.admin = {'rol': 'administrador'}

    def test_persistencia_filtro(self):
        self.s.registrar('admin', 'Aulas', 'Registro', 'AULA-001')
        self.s.registrar('otro', 'Cursos', 'Registro', 'C-1')
        otra = AuditoriaService(self.tmp.name)
        self.assertEqual(len(otra.consultar(self.admin, modulo='aulas')), 1)

    def test_permisos(self):
        with self.assertRaises(PermissionError):
            self.s.consultar({'rol': 'docente'})
        with self.assertRaises(PermissionError):
            self.s.exportar({'rol': 'docente'}, Path(self.tmp.name)/'x.csv')

    def test_cambios(self):
        self.s.registrar_cambios('admin', {'aulas': [{'codigo':'A', 'nombre':'Antes'}]},
                                 {'aulas': [{'codigo':'A', 'nombre':'Después'}, {'codigo':'B'}]})
        self.assertEqual({r['accion'] for r in self.s.consultar(self.admin)}, {'Registro', 'Modificación'})

    def test_csv(self):
        self.s.registrar('admin', 'Aulas', 'Registro', '=1+1')
        ruta = Path(self.tmp.name)/'x.csv'
        self.s.exportar(self.admin, ruta)
        self.assertIn("'=1+1", ruta.read_text(encoding='utf-8-sig'))

    def test_dano(self):
        self.s.ruta.write_text('{}', encoding='utf-8')
        with self.assertRaises(ValueError):
            self.s.registrar('admin', 'Aulas', 'Registro')
        self.assertEqual(self.s.ruta.read_text(), '{}')
