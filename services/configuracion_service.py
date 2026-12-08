from copy import deepcopy
import re


class ConfiguracionService:
    DIAS = ('Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes')

    @staticmethod
    def minutos(hora):
        if not isinstance(hora, str) or not re.fullmatch(r'[0-9]{2}:[0-9]{2}', hora):
            raise ValueError('Usa el formato HH:MM.')
        h, m = map(int, hora.split(':'))
        if h > 23 or m > 59:
            raise ValueError('Hora fuera de rango.')
        return h * 60 + m

    @staticmethod
    def hora(minutos):
        return f'{minutos // 60:02d}:{minutos % 60:02d}'

    @classmethod
    def validar(cls, c):
        if not isinstance(c, dict):
            raise ValueError('Configuración horaria incorrecta.')
        dias = c.get('dias')
        if (not isinstance(dias, list) or not dias or
                any(d not in cls.DIAS for d in dias) or
                len(set(dias)) != len(dias)):
            raise ValueError('Selecciona días laborables sin repetir.')
        periodo = c.get('periodo')
        if not isinstance(periodo, str) or not re.fullmatch(r'[0-9]{4}-[12]', periodo):
            raise ValueError('Período inválido. Ejemplo: 2026-2.')
        inicio = cls.minutos(c.get('inicio'))
        fin = cls.minutos(c.get('fin'))
        duracion = c.get('duracion')
        if inicio >= fin or type(duracion) is not int or duracion <= 0:
            raise ValueError('Revisa la jornada y la duración positiva.')
        recesos = c.get('recesos')
        if not isinstance(recesos, list):
            raise ValueError('Los recesos deben ser una lista.')
        intervalos = []
        for r in recesos:
            if not isinstance(r, dict):
                raise ValueError('Receso incorrecto.')
            a, b = cls.minutos(r.get('inicio')), cls.minutos(r.get('fin'))
            if not inicio <= a < b <= fin:
                raise ValueError('Receso fuera de la jornada o invertido.')
            intervalos.append((a, b))
        intervalos.sort()
        anterior = inicio
        segmentos = []
        for a, b in intervalos:
            if a < anterior:
                raise ValueError('Los recesos se superponen.')
            segmentos.append((anterior, a))
            anterior = b
        segmentos.append((anterior, fin))
        if not any(b - a >= duracion for a, b in segmentos):
            raise ValueError('No cabe ninguna clase completa.')
        return segmentos

    @classmethod
    def generar_bloques(cls, c):
        segmentos = cls.validar(c)
        bloques = []
        for dia in cls.DIAS:
            if dia not in c['dias']:
                continue
            for a, b in segmentos:
                while a + c['duracion'] <= b:
                    fin = a + c['duracion']
                    bloques.append({'dia': dia, 'inicio': cls.hora(a),
                                    'fin': cls.hora(fin)})
                    a = fin
        return bloques

    @classmethod
    def actualizar(cls, datos, c):
        cls.validar(c)
        nuevos = deepcopy(datos)
        nuevos['configuracion']['horarios'] = deepcopy(c)
        return nuevos

    @staticmethod
    def obtener_configuracion(datos):
        configuracion = datos.get("configuracion", {})

        return configuracion.get(
            "horarios",
            configuracion
        )