import re
from modelos import Aula


class ConflictoService:
    """Valida horarios sin modificar datos ni acceder a archivos."""

    DIAS_VALIDOS = {'lunes', 'martes', 'miércoles', 'jueves',
                   'viernes', 'sábado', 'domingo'}
    CAMPOS = ('id', 'docente_id', 'materia_codigo', 'curso_codigo',
              'aula_codigo', 'dia', 'hora_inicio', 'hora_fin')

    @staticmethod
    def convertir_hora(hora):
        if not isinstance(hora, str) or not re.fullmatch(r'[0-9]{2}:[0-9]{2}', hora):
            raise ValueError('Usa el formato HH:MM.')
        h, m = map(int, hora.split(':'))
        if h > 23 or m > 59:
            raise ValueError('Hora fuera de rango.')
        return h * 60 + m

    @classmethod
    def validar_intervalo(cls, hora_inicio, hora_fin):
        if cls.convertir_hora(hora_inicio) >= cls.convertir_hora(hora_fin):
            raise ValueError('El inicio debe ser anterior al fin.')
        return True

    @classmethod
    def existe_superposicion(cls, inicio_1, fin_1, inicio_2, fin_2):
        cls.validar_intervalo(inicio_1, fin_1)
        cls.validar_intervalo(inicio_2, fin_2)
        a, b, c, d = map(cls.convertir_hora, (inicio_1, fin_1, inicio_2, fin_2))
        return a < d and c < b

    @classmethod
    def validar_horario(cls, horario):
        if not isinstance(horario, dict):
            raise ValueError('El horario debe ser un diccionario.')
        for campo in cls.CAMPOS:
            valor = horario.get(campo)
            if not isinstance(valor, str) or not valor.strip():
                raise ValueError(f'El campo {campo} es obligatorio.')
        if horario['dia'].strip().lower() not in cls.DIAS_VALIDOS:
            raise ValueError('Día inválido.')
        return cls.validar_intervalo(horario['hora_inicio'], horario['hora_fin'])

    @classmethod
    def detectar_conflictos(cls, nuevo_horario, horarios_existentes,
                            horario_id_excluido=None):
        cls.validar_horario(nuevo_horario)
        conflictos = []
        for horario in horarios_existentes:
            cls.validar_horario(horario)
            if horario['id'] == horario_id_excluido:
                continue
            if horario['dia'].strip().lower() != nuevo_horario['dia'].strip().lower():
                continue
            if not cls.existe_superposicion(nuevo_horario['hora_inicio'],
                    nuevo_horario['hora_fin'], horario['hora_inicio'], horario['hora_fin']):
                continue
            for tipo, campo in [('docente', 'docente_id'), ('aula', 'aula_codigo'),
                                ('curso', 'curso_codigo')]:
                if nuevo_horario[campo].strip() == horario[campo].strip():
                    conflictos.append({'tipo': tipo, 'horario_id': horario['id'],
                        'mensaje': f'Conflicto de {tipo}: {horario[campo]} ya tiene una clase.'})
        return conflictos

    @staticmethod
    def validar_capacidad(aula, cantidad_estudiantes):
        capacidad = aula.get('capacidad')
        if type(capacidad) is not int or capacidad <= 0:
            raise ValueError('Capacidad inválida.')
        if type(cantidad_estudiantes) is not int or cantidad_estudiantes <= 0:
            raise ValueError('Cantidad de estudiantes inválida.')
        objeto = Aula(aula.get("codigo", ""), aula.get("nombre", ""), capacidad, aula.get("tipo", "Normal"))
        if not objeto.admite(cantidad_estudiantes):
            return [{'tipo': 'capacidad', 'mensaje':
                     f'Capacidad {capacidad}; estudiantes {cantidad_estudiantes}.'}]
        return []

    @classmethod
    def validar_disponibilidad(cls, horario, configuracion):
        cls.validar_horario(horario)
        # Contrato independiente, compatible con los campos del paso 9.
        dia = horario['dia'].strip().lower()
        conflictos = []
        if dia not in {d.strip().lower() for d in configuracion['dias']}:
            conflictos.append({'tipo': 'dia', 'mensaje': 'Día no habilitado.'})
        cls.validar_intervalo(configuracion['inicio'], configuracion['fin'])
        inicio, fin = map(cls.convertir_hora, (horario['hora_inicio'], horario['hora_fin']))
        a, b = map(cls.convertir_hora, (configuracion['inicio'], configuracion['fin']))
        if inicio < a or fin > b:
            conflictos.append({'tipo': 'disponibilidad', 'mensaje': 'Clase fuera de la jornada.'})
        for receso in configuracion.get('recesos', []):
            if cls.existe_superposicion(horario['hora_inicio'], horario['hora_fin'],
                                       receso['inicio'], receso['fin']):
                conflictos.append({'tipo': 'descanso', 'mensaje': 'Clase coincide con un receso.'})
        return conflictos

    @classmethod
    def validar_planificacion(cls, nuevo_horario, horarios_existentes,
                              configuracion=None, aula=None, cantidad_estudiantes=None,
                              horario_id_excluido=None):
        conflictos = cls.detectar_conflictos(nuevo_horario, horarios_existentes,
                                            horario_id_excluido)
        if configuracion is not None:
            conflictos.extend(cls.validar_disponibilidad(nuevo_horario, configuracion))
        if aula is not None and cantidad_estudiantes is not None:
            conflictos.extend(cls.validar_capacidad(aula, cantidad_estudiantes))
        return conflictos
