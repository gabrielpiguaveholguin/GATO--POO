"""Facade: entrada única para consultar, proponer y confirmar desde la UI."""
from services.autenticacion_service import AutenticacionService
from services.planificacion_automatica_service import PlanificacionAutomaticaService
from services.estrategias_planificacion import PrimeraDisponibilidad, DistribucionEquilibrada


class PlanificacionFacade:
    ESTRATEGIAS = {
        'Primera disponibilidad': PrimeraDisponibilidad,
        'Distribución equilibrada': DistribucionEquilibrada,
    }

    def __init__(self, repo, usuario, guardar):
        self.repo = repo
        self.usuario = usuario
        self.guardar = guardar

    def _autorizar(self):
        if not AutenticacionService.tiene_permiso(self.usuario, 'gestionar_horarios'):
            raise PermissionError('No tienes permisos.')

    def consultar(self):
        self._autorizar()
        return self.repo.cargar()

    def generar(self, solicitudes, estrategia):
        self._autorizar()
        if estrategia not in self.ESTRATEGIAS:
            raise ValueError('Estrategia desconocida.')
        return PlanificacionAutomaticaService(self.repo, self.ESTRATEGIAS[estrategia]()).generar(solicitudes)

    def confirmar(self, propuesta):
        self._autorizar()
        base, datos, nuevos, faltantes = propuesta
        if faltantes or not nuevos:
            raise ValueError('La propuesta está incompleta.')
        return self.guardar(PlanificacionAutomaticaService(self.repo).confirmar(base, datos))
