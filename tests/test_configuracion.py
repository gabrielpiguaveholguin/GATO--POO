import unittest
from copy import deepcopy
from tempfile import TemporaryDirectory
from pathlib import Path
from services.configuracion_service import ConfiguracionService as S
from repositories.json_repository import RepositorioJSON


class TestConfiguracion(unittest.TestCase):
    def setUp(self):
        self.c = {'periodo': '2026-2', 'dias': ['Lunes', 'Martes'],
                  'inicio': '07:00', 'fin': '11:30', 'duracion': 60,
                  'recesos': [{'inicio': '09:00', 'fin': '09:30'}]}

    def test_bloques(self):
        b = S.generar_bloques(self.c)
        self.assertEqual(len(b), 8)
        self.assertEqual(b[2]['inicio'], '09:30')
        self.assertEqual(b[-1]['fin'], '11:30')

    def test_invalidos(self):
        for clave, valor in [('dias', []), ('dias', ['Lunes', 'Lunes']),
                             ('inicio', '25:00'), ('fin', '06:00'),
                             ('duracion', 0), ('duracion', 500),
                             ('periodo', '2026-3'), ('recesos', [
                                 {'inicio': '08:00', 'fin': '10:00'},
                                 {'inicio': '09:00', 'fin': '11:00'}])]:
            with self.subTest(clave=clave, valor=valor):
                c = deepcopy(self.c)
                c[clave] = valor
                with self.assertRaises(ValueError):
                    S.validar(c)

    def test_persistencia(self):
        with TemporaryDirectory() as carpeta:
            r = RepositorioJSON(Path(carpeta)/'data', Path(carpeta)/'no.json')
            d = r.cargar()
            d['configuracion']['otra_opcion'] = True
            nuevos = S.actualizar(d, self.c)
            self.assertNotIn('horarios', d['configuracion'])
            r.guardar(nuevos)
            self.assertEqual(r.cargar(), nuevos)
            nuevos['configuracion']['horarios']['duracion'] = 0
            with self.assertRaises(ValueError):
                r.guardar(nuevos)


if __name__ == '__main__':
    unittest.main()
