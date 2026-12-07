import unittest
import test_horario_service as fixture_module
from services.planificacion_automatica_service import PlanificacionAutomaticaService
from services.conflicto_service import ConflictoService


class TestAutomatica(unittest.TestCase):
    def setUp(self):
        fixture = fixture_module.TestHorarioService('test_registrar_horario')
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.repo = fixture.repo
        self.servicio = PlanificacionAutomaticaService(self.repo)
        self.solicitud = dict(docente_id='DOC-001', materia_codigo='POO-003', curso_codigo='CD', sesiones=3, duracion=60)

    def test_generar_sin_guardar(self):
        base, datos, nuevos, faltantes = self.servicio.generar([self.solicitud])
        self.assertEqual(len(nuevos), 3)
        self.assertFalse(faltantes)
        self.assertEqual(self.repo.cargar(), base)
        for i, h in enumerate(nuevos):
            self.assertFalse(ConflictoService.validar_planificacion(h, nuevos[:i], base['configuracion'], base['aulas'][0], 35))
        self.repo.guardar(self.servicio.confirmar(base, datos))
        self.assertEqual(len(self.repo.cargar()['horarios']), 3)

    def test_sin_capacidad(self):
        datos = self.repo.cargar(); datos['aulas'][0]['capacidad'] = 10; self.repo.guardar(datos)
        _, _, nuevos, faltantes = self.servicio.generar([self.solicitud])
        self.assertFalse(nuevos); self.assertEqual(len(faltantes), 3)

    def test_cambio_posterior(self):
        base, datos, _, _ = self.servicio.generar([self.solicitud])
        cambio = self.repo.cargar(); cambio['aulas'][0]['capacidad'] = 45; self.repo.guardar(cambio)
        with self.assertRaises(ValueError):
            self.servicio.confirmar(base, datos)

    def test_configuracion_incompleta(self):
        datos = self.repo.cargar(); datos['configuracion'] = {}; self.repo.guardar(datos)
        with self.assertRaises(ValueError):
            self.servicio.generar([self.solicitud])

    def test_respeta_existentes(self):
        base, datos, _, _ = self.servicio.generar([self.solicitud]); self.repo.guardar(datos)
        _, _, nuevos, faltantes = self.servicio.generar([self.solicitud])
        self.assertFalse(faltantes)
        for h in nuevos:
            self.assertFalse(ConflictoService.detectar_conflictos(h, datos['horarios']))

# Evitar que unittest vuelva a descubrir la clase importada.
