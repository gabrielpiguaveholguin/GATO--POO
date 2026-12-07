import unittest
from tempfile import TemporaryDirectory

from repositories.json_repository import RepositorioJSON
from services.horario_service import HorarioService


class TestHorarioService(unittest.TestCase):

    def setUp(self):

        self.temporal = TemporaryDirectory()
        self.addCleanup(self.temporal.cleanup)

        self.repo = RepositorioJSON(
            self.temporal.name
        )

        self.servicio = HorarioService(self.repo)

        self.datos = {
            "docentes": [
                {
                    "id": "DOC-001",
                    "nombre": "Docente de prueba",
                    "identificacion": "1234567890"
                }
            ],
            "materias": [
                {
                    "codigo": "POO-003",
                    "nombre": "Programación Orientada a Objetos"
                },
                {
                    "codigo": "BD-001",
                    "nombre": "Base de Datos"
                }
            ],
            "cursos": [
                {
                    "codigo": "CD",
                    "nivel": "1er nivel",
                    "paralelo": "A",
                    "cantidad_estudiantes": 35
                }
            ],
            "aulas": [
                {
                    "codigo": "A-101",
                    "nombre": "Aula de prueba",
                    "capacidad": 40,
                    "tipo": "Normal"
                }
            ],
            "asignaciones": [
                {
                    "docente_id": "DOC-001",
                    "materia_codigo": "POO-003"
                }
            ],
            "configuracion": {
                "dias": [
                    "Lunes",
                    "Martes",
                    "Miércoles",
                    "Jueves",
                    "Viernes"
                ],
                "inicio": "07:00",
                "fin": "18:00",
                "recesos": [
                    {
                        "inicio": "12:00",
                        "fin": "13:00"
                    }
                ]
            },
            "usuarios": [],
            "horarios": []
        }

        self.repo.guardar(self.datos)

    def registrar_ejemplo(self):

        datos = self.servicio.registrar_horario(
            "DOC-001",
            "POO-003",
            "CD",
            "A-101",
            "Lunes",
            "08:00",
            "10:00"
        )

        self.repo.guardar(datos)

        return datos["horarios"][0]

    def test_registrar_horario(self):

        horario = self.registrar_ejemplo()

        self.assertEqual(
            horario["docente_id"],
            "DOC-001"
        )

        self.assertEqual(
            len(self.servicio.listar_horarios()),
            1
        )

    def test_buscar_horario(self):

        horario = self.registrar_ejemplo()

        encontrado = self.servicio.buscar_horario(
            horario["id"]
        )

        self.assertEqual(encontrado, horario)

    def test_editar_horario(self):

        horario = self.registrar_ejemplo()

        datos = self.servicio.editar_horario(
            horario["id"],
            "DOC-001",
            "POO-003",
            "CD",
            "A-101",
            "Martes",
            "10:00",
            "12:00"
        )

        self.repo.guardar(datos)

        actualizado = self.servicio.buscar_horario(
            horario["id"]
        )

        self.assertEqual(
            actualizado["dia"],
            "Martes"
        )

        self.assertEqual(
            actualizado["hora_inicio"],
            "10:00"
        )

        self.assertEqual(
            actualizado["id"],
            horario["id"]
        )

    def test_eliminar_horario(self):

        horario = self.registrar_ejemplo()

        datos = self.servicio.eliminar_horario(
            horario["id"]
        )

        self.repo.guardar(datos)

        self.assertEqual(
            self.servicio.listar_horarios(),
            []
        )

    def test_conflicto_horario(self):

        self.registrar_ejemplo()

        with self.assertRaises(ValueError):

            self.servicio.registrar_horario(
                "DOC-001",
                "POO-003",
                "CD",
                "A-101",
                "Lunes",
                "09:00",
                "11:00"
            )

        self.assertEqual(
            len(self.servicio.listar_horarios()),
            1
        )

    def test_docente_inexistente(self):

        with self.assertRaises(ValueError):

            self.servicio.registrar_horario(
                "DOC-999",
                "POO-003",
                "CD",
                "A-101",
                "Lunes",
                "08:00",
                "10:00"
            )

    def test_materia_no_asignada(self):

        with self.assertRaises(ValueError):

            self.servicio.registrar_horario(
                "DOC-001",
                "BD-001",
                "CD",
                "A-101",
                "Lunes",
                "08:00",
                "10:00"
            )

    def test_curso_inexistente(self):

        with self.assertRaises(ValueError):

            self.servicio.registrar_horario(
                "DOC-001",
                "POO-003",
                "CURSO-999",
                "A-101",
                "Lunes",
                "08:00",
                "10:00"
            )

    def test_aula_inexistente(self):

        with self.assertRaises(ValueError):

            self.servicio.registrar_horario(
                "DOC-001",
                "POO-003",
                "CD",
                "A-999",
                "Lunes",
                "08:00",
                "10:00"
            )

    def test_fuera_de_jornada(self):

        with self.assertRaises(ValueError):

            self.servicio.registrar_horario(
                "DOC-001",
                "POO-003",
                "CD",
                "A-101",
                "Lunes",
                "19:00",
                "20:00"
            )

    def test_conflicto_receso(self):

        with self.assertRaises(ValueError):

            self.servicio.registrar_horario(
                "DOC-001",
                "POO-003",
                "CD",
                "A-101",
                "Lunes",
                "12:00",
                "13:00"
            )

    def test_eliminar_inexistente(self):

        with self.assertRaises(ValueError):

            self.servicio.eliminar_horario(
                "HOR-999"
            )

    def test_consultar_por_docente(self):

        self.registrar_ejemplo()

        horarios = self.servicio.consultar_por_docente(
            "DOC-001"
        )

        self.assertEqual(len(horarios), 1)


    def test_capacidad_suficiente(self):

        horario = self.registrar_ejemplo()

        self.assertEqual(
            horario["aula_codigo"],
            "A-101"
        )

        self.assertEqual(
            len(self.servicio.listar_horarios()),
            1
        )

    def test_capacidad_exacta(self):

        self.datos["cursos"][0]["cantidad_estudiantes"] = 40

        self.repo.guardar(self.datos)

        self.registrar_ejemplo()

        self.assertEqual(
            len(self.servicio.listar_horarios()),
            1
        )

    def test_capacidad_insuficiente(self):

        self.datos["cursos"][0]["cantidad_estudiantes"] = 45

        self.repo.guardar(self.datos)

        with self.assertRaisesRegex(ValueError, "Capacidad"):

            self.registrar_ejemplo()

        self.assertEqual(
            self.servicio.listar_horarios(),
            []
        )

    def test_curso_sin_cantidad(self):

        self.datos["cursos"][0].pop("cantidad_estudiantes")

        self.repo.guardar(self.datos)

        with self.assertRaisesRegex(
            ValueError,
            "cantidad de estudiantes"
        ):

            self.registrar_ejemplo()

    def test_cantidad_invalida(self):

        for cantidad in [0, -5, "35", 2.5, True]:

            with self.subTest(cantidad=cantidad):

                self.datos["cursos"][0][
                    "cantidad_estudiantes"
                ] = cantidad

                with self.assertRaisesRegex(
                    ValueError,
                    "cantidad de estudiantes"
                ):

                    self.repo.guardar(self.datos)

    def test_editar_horario_capacidad_insuficiente(self):

        horario = self.registrar_ejemplo()

        datos = self.repo.cargar()

        datos["aulas"].append({
            "codigo": "A-102",
            "nombre": "Aula pequeña",
            "capacidad": 20,
            "tipo": "Normal"
        })

        self.repo.guardar(datos)

        with self.assertRaisesRegex(ValueError, "Capacidad"):

            self.servicio.editar_horario(
                horario["id"],
                "DOC-001",
                "POO-003",
                "CD",
                "A-102",
                "Martes",
                "10:00",
                "12:00"
            )

        actualizado = self.servicio.buscar_horario(
            horario["id"]
        )

        self.assertEqual(actualizado, horario)


    def test_reducir_capacidad_aula_ocupada(self):

        self.registrar_ejemplo()

        datos = self.repo.cargar()

        datos["aulas"][0]["capacidad"] = 20

        with self.assertRaisesRegex(ValueError, "capacidad"):

            self.repo.guardar(datos)

        datos_guardados = self.repo.cargar()

        self.assertEqual(
            datos_guardados["aulas"][0]["capacidad"],
            40
        )

    def test_aumentar_estudiantes_curso_planificado(self):

        self.registrar_ejemplo()

        datos = self.repo.cargar()

        datos["cursos"][0]["cantidad_estudiantes"] = 50

        with self.assertRaisesRegex(ValueError, "capacidad"):

            self.repo.guardar(datos)

        datos_guardados = self.repo.cargar()

        self.assertEqual(
            datos_guardados["cursos"][0]["cantidad_estudiantes"],
            35
        )


if __name__ == "__main__":
    unittest.main()
