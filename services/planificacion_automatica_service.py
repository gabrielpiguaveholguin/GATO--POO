from copy import deepcopy
from services.configuracion_service import ConfiguracionService
from repositories.interfaces import RepositorioAcademico
from services.estrategias_planificacion import PrimeraDisponibilidad
from services.conflicto_service import ConflictoService as C
from services.horario_service import HorarioService
from services.validacion_service import ValidacionService


class PlanificacionAutomaticaService:
    """Propone sesiones adicionales sin escribir en el repositorio."""

    def __init__(self, repo: RepositorioAcademico, estrategia=None):
        self.repo = repo
        self.estrategia = estrategia if estrategia is not None else PrimeraDisponibilidad()
        self.horarios = HorarioService(repo)

    def generar(self, solicitudes, paso=30):
        base = self.repo.cargar()
        datos = deepcopy(base)
        config = ConfiguracionService.obtener_configuracion(datos)
        if not {'dias', 'inicio', 'fin'} <= config.keys():
            raise ValueError('La configuración institucional está incompleta.')
        C.validar_intervalo(config['inicio'], config['fin'])
        dias = config['dias']
        if not isinstance(dias, list) or not dias or any(not isinstance(d, str) or d.strip().lower() not in C.DIAS_VALIDOS for d in dias):
            raise ValueError('Configura días válidos.')
        if type(paso) is not int or paso <= 0:
            raise ValueError('Paso inválido.')
        if not solicitudes:
            raise ValueError('Agrega al menos una solicitud.')
        inicio, fin = map(C.convertir_hora, (config['inicio'], config['fin']))
        cursos = {c['codigo']: c for c in datos['cursos']}
        asignaciones = {(a['docente_id'], a['materia_codigo']) for a in datos['asignaciones']}
        pendientes = []
        for s in solicitudes:
            docente, materia, curso = (s[k] for k in ('docente_id', 'materia_codigo', 'curso_codigo'))
            cantidad, duracion = s['sesiones'], s['duracion']
            if type(cantidad) is not int or not 1 <= cantidad <= 100 or type(duracion) is not int or not 1 <= duracion <= 1440:
                raise ValueError('Sesiones (1-100) y duración en minutos deben ser enteros positivos.')
            if (docente, materia) not in asignaciones or curso not in cursos:
                raise ValueError('Curso o asignación docente-materia inválida.')
            alumnos = cursos[curso].get('cantidad_estudiantes')
            if alumnos is None:
                raise ValueError(f'Curso {curso}: cantidad de estudiantes sin registrar.')
            aulas = sorted((a for a in datos['aulas'] if not C.validar_capacidad(a, alumnos)), key=lambda a: (a['capacidad'], a['codigo']))
            for _ in range(cantidad):
                pendientes.append((docente, materia, curso, duracion, alumnos, aulas))
        if len(pendientes) > 200:
            raise ValueError('Máximo 200 sesiones por generación.')
        pendientes.sort(key=lambda p: (len(p[5]), -p[3]))
        nuevos, sin_asignar = [], []
        def hora(m):
            return f'{m // 60:02d}:{m % 60:02d}'
        for docente, materia, curso, duracion, alumnos, aulas in pendientes:
            elegido = None
            for dia in self.estrategia.ordenar_dias(dias, datos['horarios'], curso):
                for minuto in range(inicio, fin - duracion + 1, paso):
                    for aula in aulas:
                        h = self.horarios.preparar_horario(docente, materia, curso, aula['codigo'], dia, hora(minuto), hora(minuto + duracion))
                        if not C.validar_planificacion(h, datos['horarios'], config, aula, alumnos):
                            elegido = h
                            break
                    if elegido:
                        break
                if elegido:
                    break
            if elegido:
                datos['horarios'].append(elegido)
                nuevos.append(elegido)
            else:
                sin_asignar.append(f'{curso} / {materia} / {docente}: {duracion} min')
        ValidacionService.validar_datos(datos)
        return base, datos, nuevos, sin_asignar

    def confirmar(self, base, datos):
        if self.repo.cargar() != base:
            raise ValueError('Los datos cambiaron. Genera nuevamente la propuesta.')
        ValidacionService.validar_datos(datos)
        return deepcopy(datos)
