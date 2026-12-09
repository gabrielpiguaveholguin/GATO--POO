import unittest

from services.catalogo_academico_service import (
    CatalogoAcademicoService as S
)


class TestCatalogoAcademico(unittest.TestCase):

    def setUp(self):
        self.base = {
            "configuracion": {},
            "materias": []
        }

        self.datos = S.registrar_facultad(
            self.base, "Informatica"
        )

        self.datos = S.registrar_carrera(
            self.datos, "Informatica", "Software"
        )

    def materia(self):
        return S.registrar_materia(
            self.datos, "SW01", "Programacion",
            "Informatica", "Software"
        )

    def test_registrar_facultad(self):
        self.assertEqual(
            S.facultades(self.datos)[0]["nombre"],
            "Informatica"
        )

    def test_facultad_duplicada(self):
        with self.assertRaises(ValueError):
            S.registrar_facultad(self.datos, "informatica")

    def test_facultad_vacia(self):
        with self.assertRaises(ValueError):
            S.registrar_facultad(self.datos, " ")

    def test_registrar_carrera(self):
        self.assertEqual(
            S.carreras(self.datos, "Informatica"),
            ["Software"]
        )

    def test_carrera_duplicada(self):
        with self.assertRaises(ValueError):
            S.registrar_carrera(
                self.datos, "Informatica", "software"
            )

    def test_facultad_inexistente(self):
        with self.assertRaises(ValueError):
            S.registrar_carrera(
                self.datos, "Otra", "Software"
            )

    def test_registrar_materia(self):
        datos = self.materia()
        self.assertEqual(
            datos["materias"][0]["carrera"], "Software"
        )

    def test_materia_duplicada(self):
        with self.assertRaises(ValueError):
            S.registrar_materia(
                self.materia(), "sw01", "Otra",
                "Informatica", "Software"
            )

    def test_carrera_incorrecta(self):
        with self.assertRaises(ValueError):
            S.registrar_materia(
                self.datos, "SW01", "Programacion",
                "Informatica", "Derecho"
            )

    def test_filtrar_facultad(self):
        self.assertEqual(
            len(S.filtrar_materias(
                self.materia(), "Informatica"
            )), 1
        )

    def test_filtrar_carrera(self):
        self.assertEqual(
            S.filtrar_materias(
                self.materia(), carrera="Derecho"
            ), []
        )

    def test_compatibilidad_materia_antigua(self):
        self.base["materias"].append({
            "codigo": "M01", "nombre": "Matematicas"
        })
        self.assertTrue(S.validar(self.base))

    def test_clasificar_materia_antigua(self):
        self.datos["materias"].append({
            "codigo": "M01", "nombre": "Matematicas"
        })

        datos = S.clasificar_materia(
            self.datos, "M01", "Informatica", "Software"
        )

        self.assertEqual(
            datos["materias"][0]["carrera"], "Software"
        )
        self.assertEqual(
            datos["materias"][0]["codigo"], "M01"
        )

    def test_validacion_correcta(self):
        self.assertTrue(S.validar(self.materia()))

    def test_validacion_relacion_incorrecta(self):
        datos = self.materia()
        datos["materias"][0]["carrera"] = "Inexistente"

        with self.assertRaises(ValueError):
            S.validar(datos)

    def test_no_modificar_original(self):
        self.materia()
        self.assertEqual(self.datos["materias"], [])
        self.assertEqual(self.base["configuracion"], {})


    def test_eliminar_materia(self):
        datos = self.materia()
        nuevos = S.eliminar_materia(datos, "SW01")
        self.assertEqual(nuevos["materias"], [])
        self.assertEqual(len(datos["materias"]), 1)

    def test_eliminar_materia_inexistente(self):
        with self.assertRaises(ValueError):
            S.eliminar_materia(self.materia(), "NOEXISTE")

    def test_eliminar_materia_asignada(self):
        datos = self.materia()
        datos["asignaciones"] = [{"materia_codigo": "SW01"}]
        with self.assertRaises(ValueError):
            S.eliminar_materia(datos, "SW01")

    def test_eliminar_materia_con_horario(self):
        datos = self.materia()
        datos["horarios"] = [{"materia_codigo": "SW01"}]
        with self.assertRaises(ValueError):
            S.eliminar_materia(datos, "SW01")

    def test_reclasificar_sin_duplicar(self):
        datos = S.registrar_carrera(
            self.materia(), "Informatica", "Redes"
        )
        nuevos = S.clasificar_materia(
            datos, "SW01", "Informatica", "Redes"
        )
        self.assertEqual(len(nuevos["materias"]), 1)
        self.assertEqual(nuevos["materias"][0]["codigo"], "SW01")
        self.assertEqual(nuevos["materias"][0]["nombre"], "Programacion")
        self.assertEqual(nuevos["materias"][0]["carrera"], "Redes")
        self.assertEqual(datos["materias"][0]["carrera"], "Software")


if __name__ == "__main__":
    unittest.main()
