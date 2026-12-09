from copy import deepcopy
from hashlib import sha256


class HorarioGraficoService:

    COLORES = (
        "#2563EB", "#15803D", "#9333EA",
        "#B45309", "#BE185D", "#0E7490",
        "#4338CA", "#B91C1C", "#475569"
    )

    @staticmethod
    def minutos(hora):
        h, m = map(int, hora.split(":"))

        if not (0 <= h <= 23 and 0 <= m <= 59):
            raise ValueError("Hora incorrecta.")

        return h * 60 + m

    @staticmethod
    def hora(minutos):
        return f"{minutos // 60:02d}:{minutos % 60:02d}"

    @classmethod
    def color(cls, materia):
        codigo = sha256(materia.encode("utf-8")).hexdigest()
        return cls.COLORES[int(codigo, 16) % len(cls.COLORES)]

    @staticmethod
    def filtrar(datos, docente="", curso="", aula=""):
        return deepcopy([
            h for h in datos.get("horarios", [])
            if (not docente or h["docente_id"] == docente)
            and (not curso or h["curso_codigo"] == curso)
            and (not aula or h["aula_codigo"] == aula)
        ])

    @classmethod
    def limites(cls, horarios, inicio="07:00", fin="18:00"):
        minimo = cls.minutos(inicio)
        maximo = cls.minutos(fin)

        for horario in horarios:
            minimo = min(
                minimo, cls.minutos(horario["hora_inicio"])
            )
            maximo = max(
                maximo, cls.minutos(horario["hora_fin"])
            )

        minimo = (minimo // 60) * 60
        maximo = ((maximo + 59) // 60) * 60

        return minimo, maximo

    @classmethod
    def distribuir(cls, horarios):
        dias = {}

        for horario in deepcopy(horarios):
            dias.setdefault(horario["dia"], []).append(horario)

        resultado = []

        for registros in dias.values():

            registros.sort(
                key=lambda h: (
                    cls.minutos(h["hora_inicio"]),
                    cls.minutos(h["hora_fin"])
                )
            )

            finales = []

            for horario in registros:
                inicio = cls.minutos(horario["hora_inicio"])
                fin = cls.minutos(horario["hora_fin"])

                if fin <= inicio:
                    raise ValueError("Intervalo de horario incorrecto.")

                columna = next(
                    (i for i, f in enumerate(finales) if f <= inicio),
                    len(finales)
                )

                if columna == len(finales):
                    finales.append(fin)
                else:
                    finales[columna] = fin

                horario["columna"] = columna
                horario["inicio_min"] = inicio
                horario["fin_min"] = fin

            for horario in registros:
                horario["columnas"] = len(finales)
                resultado.append(horario)

        return resultado
