from copy import deepcopy
from modelos import Aula
from services.validacion_service import ValidacionService


class AulaService:
    @staticmethod
    def _crear_aula(codigo, nombre, capacidad, tipo):
        if type(capacidad) not in (str, int):
            raise ValueError("La capacidad debe ser un entero.")
        try:
            capacidad = int(capacidad)
        except ValueError:
            raise ValueError("La capacidad debe ser un entero.")
        return Aula(codigo.strip().upper(), nombre.strip(),
                    capacidad, tipo.strip())

    @staticmethod
    def registrar_aula(datos, codigo, nombre, capacidad, tipo):
        aula = AulaService._crear_aula(
            codigo, nombre, capacidad, tipo)
        nuevos = deepcopy(datos)
        nuevos["aulas"].append(aula.a_diccionario())
        ValidacionService.validar_datos(nuevos)
        return nuevos

    @staticmethod
    def listar_aulas(datos):
        return deepcopy(datos.get("aulas", []))

    @staticmethod
    def buscar_aula(datos, codigo):
        for aula in datos.get("aulas", []):
            if aula["codigo"].casefold() == codigo.strip().casefold():
                return deepcopy(aula)
        return None

    @staticmethod
    def editar_aula(datos, codigo, nombre, capacidad, tipo):
        nuevos = deepcopy(datos)
        for i, aula in enumerate(nuevos["aulas"]):
            if aula["codigo"].casefold() == codigo.strip().casefold():
                objeto = AulaService._crear_aula(
                    aula["codigo"], nombre, capacidad, tipo)
                nuevos["aulas"][i] = objeto.a_diccionario()
                ValidacionService.validar_datos(nuevos)
                return nuevos
        raise ValueError("El aula seleccionada no existe.")

    @staticmethod
    def eliminar_aula(datos, codigo):
        nuevos = deepcopy(datos)
        for i, aula in enumerate(nuevos["aulas"]):
            if aula["codigo"].casefold() == codigo.strip().casefold():
                nuevos["aulas"].pop(i)
                ValidacionService.validar_datos(nuevos)
                return nuevos
        raise ValueError("El aula seleccionada no existe.")