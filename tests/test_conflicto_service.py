import unittest
from services.conflicto_service import ConflictoService as C


class TestConflictoService(unittest.TestCase):
    def setUp(self):
        self.h = dict(id='HOR-001', docente_id='DOC-001', materia_codigo='POO-003',
                      curso_codigo='CD', aula_codigo='A-101', dia='lunes',
                      hora_inicio='08:00', hora_fin='10:00')
        self.c = dict(dias=['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes'],
                      inicio='07:00', fin='18:00', periodo='2026-2', duracion=60,
                      recesos=[dict(inicio='12:00', fin='13:00')])

    def nuevo(self, **cambios):
        return dict({**self.h, 'id': 'HOR-002', 'docente_id': 'DOC-002',
                     'curso_codigo': 'CS', 'aula_codigo': 'A-102'}, **cambios)

    def tipos(self, nuevo):
        return {x['tipo'] for x in C.detectar_conflictos(nuevo, [self.h])}

    def test_docente(self):
        self.assertEqual(self.tipos(self.nuevo(docente_id='DOC-001')), {'docente'})

    def test_aula(self):
        self.assertEqual(self.tipos(self.nuevo(aula_codigo='A-101')), {'aula'})

    def test_curso(self):
        self.assertEqual(self.tipos(self.nuevo(curso_codigo='CD')), {'curso'})

    def test_multiple(self):
        self.assertEqual(self.tipos(dict(self.h, id='HOR-002')), {'docente', 'aula', 'curso'})

    def test_sin_conflicto(self):
        self.assertEqual(self.tipos(self.nuevo()), set())

    def test_otro_dia(self):
        self.assertEqual(self.tipos(dict(self.h, dia='martes')), set())

    def test_parcial(self):
        self.assertTrue(C.existe_superposicion('08:00', '10:00', '09:00', '11:00'))

    def test_contenido(self):
        self.assertTrue(C.existe_superposicion('08:00', '12:00', '09:00', '10:00'))

    def test_consecutivo(self):
        self.assertFalse(C.existe_superposicion('08:00', '10:00', '10:00', '12:00'))

    def test_intervalo_invalido(self):
        with self.assertRaises(ValueError):
            C.validar_intervalo('12:00', '08:00')

    def test_hora_invalida(self):
        with self.assertRaises(ValueError):
            C.convertir_hora('25:00')

    def test_formato_invalido(self):
        with self.assertRaises(ValueError):
            C.convertir_hora('8:00')

    def test_capacidad_insuficiente(self):
        self.assertEqual(C.validar_capacidad({'capacidad': 30}, 40)[0]['tipo'], 'capacidad')

    def test_capacidad_suficiente(self):
        self.assertEqual(C.validar_capacidad({'capacidad': 40}, 40), [])

    def test_dia_no_permitido(self):
        self.assertEqual(C.validar_disponibilidad(self.nuevo(dia='sábado'), self.c)[0]['tipo'], 'dia')

    def test_fuera_jornada(self):
        h = self.nuevo(hora_inicio='18:00', hora_fin='20:00')
        self.assertEqual(C.validar_disponibilidad(h, self.c)[0]['tipo'], 'disponibilidad')

    def test_receso(self):
        h = self.nuevo(hora_inicio='11:00', hora_fin='13:00')
        self.assertEqual(C.validar_disponibilidad(h, self.c)[0]['tipo'], 'descanso')

    def test_disponibilidad_correcta(self):
        self.assertEqual(C.validar_disponibilidad(self.nuevo(), self.c), [])

    def test_edicion(self):
        self.assertEqual(C.detectar_conflictos(self.h, [self.h], 'HOR-001'), [])

    def test_completa(self):
        h = self.nuevo(docente_id='DOC-001')
        r = C.validar_planificacion(h, [self.h], self.c, {'capacidad': 20}, 30)
        self.assertEqual({x['tipo'] for x in r}, {'docente', 'capacidad'})


if __name__ == '__main__':
    unittest.main()
