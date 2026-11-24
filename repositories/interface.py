from abc import ABC, abstractmethod


class RepositorioAcademico(ABC):

    @abstractmethod
    def cargar(self):
        pass

    @abstractmethod
    def guardar(self, datos):
        pass