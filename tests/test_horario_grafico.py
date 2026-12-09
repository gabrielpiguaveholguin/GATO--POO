import unittest

from services.horario_grafico_service import (
    HorarioGraficoService as S
)


class TestHorarioGrafico(unittest.TestCase):

    def setUp(self):
        self.h1 = {
            "id": "H1",
            "docente_id": "DOC-001",
            "materia_codigo": "SW101",
            "curso_codigo": "C1",
            "aula_codigo": "A1",
            "dia": "Lunes",
            "hora_inicio": "08:00",
            "hora_fin": "10:00"
        }

        self.h2 = {
            **self.h1,
            "id": "H2",
            "docente_id": "DOC-002",
            "materia_codigo": "SW102",
            "curso_codigo": "C2",
            "aula_codigo": "A2",
            "hora_inicio": "09:00",
            "hora_fin": "11:00"
        }

        self.datos = {"horarios": [self.h1, self.h2]}

    def test_conversion_minutos(self):
        self.assertEqual(S.minutos("08:30"), 510)

    def test_conversion_hora(self):
        self.assertEqual(S.hora(510), "08:30")

    def test_hora_incorrecta(self):
        with self.assertRaises(ValueError):
            S.minutos("25:00")

    def test_filtrar_todos(self):
        self.assertEqual(len(S.filtrar(self.datos)), 2)

    def test_filtrar_docente(self):
        self.assertEqual(
            S.filtrar(self.datos, docente="DOC-001"),
            [self.h1]
        )

    def test_filtrar_curso(self):
        self.assertEqual(
            S.filtrar(self.datos, curso="C2"),
            [self.h2]
        )

    def test_filtrar_aula(self):
        self.assertEqual(
            S.filtrar(self.datos, aula="A1"),
            [self.h1]
        )

    def test_filtros_combinados(self):
        self.assertEqual(
            S.filtrar(self.datos, curso="C1", aula="A2"),
            []
        )

    def test_sin_horarios(self):
        self.assertEqual(S.filtrar({}), [])
        self.assertEqual(S.distribuir([]), [])

    def test_color_estable(self):
        self.assertEqual(
            S.color("SW101"), S.color("SW101")
        )

    def test_color_valido(self):
        self.assertIn(S.color("SW101"), S.COLORES)

    def test_limites(self):
        self.assertEqual(
            S.limites([self.h1], "09:00", "09:30"),
            (480, 600)
        )

    def test_horarios_simultaneos(self):
        bloques = S.distribuir([self.h1, self.h2])

        self.assertNotEqual(
            bloques[0]["columna"],
            bloques[1]["columna"]
        )

        self.assertEqual(bloques[0]["columnas"], 2)

    def test_horarios_consecutivos(self):
        h2 = {
            **self.h2,
            "hora_inicio": "10:00",
            "hora_fin": "11:00"
        }

        bloques = S.distribuir([self.h1, h2])

        self.assertEqual(bloques[0]["columna"], 0)
        self.assertEqual(bloques[1]["columna"], 0)

    def test_dias_distintos(self):
        h2 = {**self.h2, "dia": "Martes"}

        bloques = S.distribuir([self.h1, h2])

        self.assertTrue(
            all(h["columnas"] == 1 for h in bloques)
        )

    def test_no_modificar_original(self):
        S.distribuir([self.h1, self.h2])

        self.assertNotIn("columna", self.h1)
        self.assertNotIn("inicio_min", self.h2)

    def test_intervalo_incorrecto(self):
        horario = {
            **self.h1,
            "hora_inicio": "10:00",
            "hora_fin": "08:00"
        }

        with self.assertRaises(ValueError):
            S.distribuir([horario])


if __name__ == "__main__":
    unittest.main()
