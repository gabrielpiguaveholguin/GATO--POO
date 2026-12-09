import unittest

from modelos import Persona
from services.docente_service import DocenteService


class TestCedula(unittest.TestCase):

    def test_cedula_valida(self):
        self.assertTrue(Persona.ident_valida("1300000005"))

    def test_codigo_provincial_30(self):
        self.assertTrue(Persona.ident_valida("3000000004"))

    def test_cedula_corta(self):
        self.assertFalse(Persona.ident_valida("123456"))

    def test_cedula_larga(self):
        self.assertFalse(Persona.ident_valida("12345678901"))

    def test_cedula_con_letras(self):
        self.assertFalse(Persona.ident_valida("130000000A"))

    def test_provincia_invalida(self):
        self.assertFalse(Persona.ident_valida("9900000000"))

    def test_provincia_cero(self):
        self.assertFalse(Persona.ident_valida("0000000000"))

    def test_tercer_digito_invalido(self):
        self.assertFalse(Persona.ident_valida("1360000000"))

    def test_verificador_incorrecto(self):
        self.assertFalse(Persona.ident_valida("1300000004"))

    def test_cedula_vacia(self):
        self.assertFalse(Persona.ident_valida(""))

    def test_valor_nulo(self):
        self.assertFalse(Persona.ident_valida(None))

    def test_valor_numerico(self):
        self.assertFalse(Persona.ident_valida(1300000005))

    def test_digitos_no_ascii(self):
        self.assertFalse(Persona.ident_valida("１３０００００００４"))

    def test_espacios_exteriores(self):
        self.assertTrue(Persona.ident_valida(" 1300000005 "))

    def test_servicio_rechaza_cedula_invalida(self):
        with self.assertRaises(ValueError):
            DocenteService.registrar_docente(
                {},
                "Docente de prueba",
                "123456",
                ["MAT01"]
            )


if __name__ == "__main__":
    unittest.main()
