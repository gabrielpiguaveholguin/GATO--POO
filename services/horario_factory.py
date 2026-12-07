"""Factory Method: el creador define el flujo y la subclase fabrica el producto."""
from abc import ABC, abstractmethod
from modelos import Horario


class CreadorHorario(ABC):
    def construir(self, **campos):
        return self.crear(**campos).a_diccionario()

    @abstractmethod
    def crear(self, **campos):
        pass


class CreadorHorarioAcademico(CreadorHorario):
    def crear(self, **campos):
        return Horario(**campos)
