import unittest
from modelos import Aula, Curso, Horario, Persona, Docente, ArchivoMemoria
from services.horario_factory import CreadorHorario, CreadorHorarioAcademico
from services.horario_service import HorarioService
from services.planificacion_facade import PlanificacionFacade
from services.estrategias_planificacion import DistribucionEquilibrada
from services.planificacion_automatica_service import PlanificacionAutomaticaService
import test_horario_service as fixtures


class TestRubrica(unittest.TestCase):
    def setUp(self):
        f = fixtures.TestHorarioService('test_registrar_horario')
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.repo = f.repo
        self.solicitud = dict(docente_id='DOC-001', materia_codigo='POO-003', curso_codigo='CD', sesiones=3, duracion=60)

    def test_propiedades(self):
        aula = Aula('A', 'Aula', 40, 'Normal')
        curso = Curso('CD', '1er nivel', 'A', 35)
        for valor in (0, -1, True, '40', 2.5):
            with self.assertRaises(ValueError):
                aula.capacidad = valor
            with self.assertRaises(ValueError):
                curso.cantidad_estudiantes = valor
        self.assertEqual(aula.capacidad, 40)
        self.assertEqual(curso.cantidad_estudiantes, 35)

    def test_sobrecarga(self):
        aula = Aula('A', 'Aula', 40, 'Normal')
        self.assertTrue(aula.admite(40))
        self.assertFalse(aula.admite(Curso('CD', '1er nivel', 'A', 41)))
        with self.assertRaises(ValueError):
            aula.admite(True)
        with self.assertRaises(ValueError):
            aula.admite(Curso('CD', '1er nivel', 'A'))

    def test_factory_inyectada(self):
        class CreadorPrueba(CreadorHorarioAcademico):
            def crear(self, **campos):
                self.invocado = True
                return super().crear(**campos)
        creador = CreadorPrueba()
        h = HorarioService(self.repo, creador).preparar_horario('DOC-001', 'POO-003', 'CD', 'A-101', 'Lunes', '08:00', '09:00')
        self.assertTrue(creador.invocado)
        self.assertEqual(h['curso_codigo'], 'CD')
        with self.assertRaises(TypeError):
            CreadorHorario()

    def test_strategy(self):
        _, _, nuevos, faltantes = PlanificacionAutomaticaService(self.repo, DistribucionEquilibrada()).generar([self.solicitud])
        self.assertFalse(faltantes)
        self.assertEqual(len({h['dia'] for h in nuevos}), 3)

    def test_facade_guardado(self):
        def guardar(datos):
            self.repo.guardar(datos)
            return True
        fachada = PlanificacionFacade(self.repo, {'rol': 'administrador'}, guardar)
        propuesta = fachada.generar([self.solicitud], 'Distribución equilibrada')
        self.assertEqual(fachada.consultar()['horarios'], [])
        self.assertTrue(fachada.confirmar(propuesta))
        self.assertEqual(len(self.repo.cargar()['horarios']), 3)

    def test_facade_permisos(self):
        fachada = PlanificacionFacade(self.repo, {'rol': 'docente'}, self.fail)
        with self.assertRaises(PermissionError):
            fachada.consultar()
        with self.assertRaises(PermissionError):
            fachada.generar([self.solicitud], 'Primera disponibilidad')

    def test_facade_incompleta(self):
        datos = self.repo.cargar()
        datos['aulas'][0]['capacidad'] = 10
        self.repo.guardar(datos)
        fachada = PlanificacionFacade(self.repo, {'rol': 'administrador'}, self.fail)
        propuesta = fachada.generar([self.solicitud], 'Primera disponibilidad')
        with self.assertRaises(ValueError):
            fachada.confirmar(propuesta)

    def test_abstraccion(self):
        with self.assertRaises(TypeError):
            Persona('Prueba', '123')
        persona = Docente('Prueba', '123', ['POO'])
        self.assertIsInstance(persona, Persona)
        self.assertIn('POO', persona.describir())
        memoria = ArchivoMemoria()
        memoria.guardar({'prueba': 1})
        self.assertEqual(memoria.cargar(), {'prueba': 1})
