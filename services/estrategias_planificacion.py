"""Strategy: orden de exploración de días, sin cambiar las restricciones."""
from abc import ABC, abstractmethod


class EstrategiaPlanificacion(ABC):
    @abstractmethod
    def ordenar_dias(self, dias, horarios, curso):
        pass


class PrimeraDisponibilidad(EstrategiaPlanificacion):
    def ordenar_dias(self, dias, horarios, curso):
        return list(dias)


class DistribucionEquilibrada(EstrategiaPlanificacion):
    def ordenar_dias(self, dias, horarios, curso):
        def carga(dia):
            return sum(h['curso_codigo'] == curso and
                       h['dia'].strip().casefold() == dia.strip().casefold()
                       for h in horarios)
        return sorted(dias, key=carga)
