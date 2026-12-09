from abc import ABC, abstractmethod
from functools import singledispatchmethod
import hashlib
import json

from pathlib import Path



class Guardable(ABC):

    @abstractmethod
    def guardar(self, datos):
        pass

    @abstractmethod
    def cargar(self):
        pass



class Autenticable(ABC):

    @abstractmethod
    def validar(self, usuario, clave):
        pass



class Archivo(Guardable):

    def __init__(self, ruta):
        self.ruta = Path(ruta)

    def guardar(self, datos):

        temporal = self.ruta.with_suffix(
            self.ruta.suffix + ".tmp"
        )

        try:
            self.ruta.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            with temporal.open(
                "w",
                encoding="utf-8"
            ) as archivo:

                json.dump(
                    datos,
                    archivo,
                    ensure_ascii=False,
                    indent=4
                )

            temporal.replace(self.ruta)

        except OSError as error:

            if temporal.exists():
                temporal.unlink()

            raise RuntimeError(
                f"No se pudo guardar el archivo: {error}"
            ) from error

    def cargar(self):

        if not self.ruta.exists():
            return {}

        try:
            with self.ruta.open(
                "r",
                encoding="utf-8"
            ) as archivo:

                datos = json.load(archivo)

            if not isinstance(datos, dict):
                raise RuntimeError(
                    "El archivo JSON tiene un formato incorrecto."
                )

            return datos

        except json.JSONDecodeError as error:

            raise RuntimeError(
                f"El archivo está dañado: {error}"
            ) from error

        except OSError as error:

            raise RuntimeError(
                f"No se pudieron cargar los datos: {error}"
            ) from error



class ArchivoMemoria(Guardable):

    def __init__(self):
        self._memoria = {}

    def guardar(self, datos):
        self._memoria = dict(datos)

    def cargar(self):
        return dict(self._memoria)



class Login(Autenticable):

    def __init__(
        self,
        usuario="admin",
        clave="admin123"
    ):
        self.usuario = usuario
        self.clave = clave

    def validar(self, usuario, clave):

        return (
            usuario.strip() == self.usuario
            and clave == self.clave
        )



class LoginHash(Autenticable):

    def __init__(
        self,
        usuario="admin",
        clave="admin123"
    ):

        self.usuario = usuario

        self.hash_clave = hashlib.sha256(
            clave.encode("utf-8")
        ).hexdigest()

    def validar(self, usuario, clave):

        hash_ingresado = hashlib.sha256(
            clave.encode("utf-8")
        ).hexdigest()

        return (
            usuario.strip() == self.usuario
            and hash_ingresado == self.hash_clave
        )



class Persona(ABC):

    contador = 0

    def __init__(self, nombre, identificacion):

        self.nombre = nombre
        self.identificacion = identificacion

        Persona.contador += 1

        self.id = f"p{Persona.contador}"

    @staticmethod
    def ident_valida(ident):

        if not isinstance(ident, str):
            return False

        ident = ident.strip()

        if len(ident) != 10:
            return False

        if not ident.isascii() or not ident.isdigit():
            return False

        provincia = int(ident[:2])

        if provincia not in range(1, 25) and provincia != 30:
            return False

        if int(ident[2]) > 5:
            return False

        suma = 0

        for indice in range(9):
            numero = int(ident[indice])

            if indice % 2 == 0:
                numero *= 2

                if numero > 9:
                    numero -= 9

            suma += numero

        verificador = (10 - suma % 10) % 10

        return verificador == int(ident[9])

    @abstractmethod
    def describir(self):
        pass

    def tipo(self):

        return type(self).__name__


class Docente(Persona):

    def __init__(
        self,
        nombre,
        identificacion,
        materias
    ):

        super().__init__(
            nombre,
            identificacion
        )

        if isinstance(materias, str):
            self.materias = [materias]

        elif materias is None:
            self.materias = []

        else:
            self.materias = list(materias)

    def describir(self):

        materias_texto = ", ".join(self.materias)

        if not materias_texto:
            materias_texto = "Sin materias asignadas"

        return f"Docente {self.nombre} - {materias_texto}"


class Curso:

    def __init__(
        self,
        codigo,
        nivel,
        paralelo,
        cantidad_estudiantes=None
    ):

        self.codigo = codigo or (
            f"{nivel.split()[0]}{paralelo}"
        )

        self.nivel = nivel
        self.paralelo = paralelo
        self.cantidad_estudiantes = cantidad_estudiantes

    @property
    def cantidad_estudiantes(self):
        return self._cantidad_estudiantes

    @cantidad_estudiantes.setter
    def cantidad_estudiantes(self, valor):
        if valor is not None and (type(valor) is not int or valor <= 0):
            raise ValueError("La cantidad de estudiantes debe ser un entero mayor que cero.")
        self._cantidad_estudiantes = valor

    def describir(self):

        cantidad = (
            self.cantidad_estudiantes
            if self.cantidad_estudiantes is not None
            else "Sin registrar"
        )

        return (
            f"Curso {self.codigo} - "
            f"{self.nivel} - "
            f"{self.paralelo} | "
            f"Estudiantes: {cantidad}"
        )

    def tipo(self):

        return "Curso"

    def a_diccionario(self):

        return {
            "codigo": self.codigo,
            "nivel": self.nivel,
            "paralelo": self.paralelo,
            "cantidad_estudiantes": self.cantidad_estudiantes
        }

class Materia:

    def __init__(self, codigo, nombre):
        self.codigo = codigo
        self.nombre = nombre

    def describir(self):
        return f"{self.codigo} - {self.nombre}"

    def tipo(self):
        return "Materia"
    
class Aula:
    def __init__(self, codigo, nombre, capacidad, tipo):
        self.codigo = codigo
        self.nombre = nombre
        self.capacidad = capacidad
        self.tipo_aula = tipo

    @property
    def capacidad(self):
        return self._capacidad

    @capacidad.setter
    def capacidad(self, valor):
        if type(valor) is not int or valor <= 0:
            raise ValueError("Capacidad inválida.")
        self._capacidad = valor

    @singledispatchmethod
    def admite(self, cantidad):
        raise ValueError("Cantidad de estudiantes inválida.")

    @admite.register(int)
    def _(self, cantidad):
        if type(cantidad) is not int or cantidad <= 0:
            raise ValueError("Cantidad de estudiantes inválida.")
        return cantidad <= self.capacidad

    @admite.register(Curso)
    def _(self, curso):
        return self.admite(curso.cantidad_estudiantes)

    def describir(self):
        return (f"Aula {self.codigo} - {self.nombre} | "
                f"Capacidad: {self.capacidad} | "
                f"Tipo: {self.tipo_aula}")

    def tipo(self):
        return "Aula"

    def a_diccionario(self):
        return {"codigo": self.codigo,
                "nombre": self.nombre,
                "capacidad": self.capacidad,
                "tipo": self.tipo_aula}


class Horario:

    def __init__(
        self,
        id,
        docente_id,
        materia_codigo,
        curso_codigo,
        aula_codigo,
        dia,
        hora_inicio,
        hora_fin
    ):
        self.id = id
        self.docente_id = docente_id
        self.materia_codigo = materia_codigo
        self.curso_codigo = curso_codigo
        self.aula_codigo = aula_codigo
        self.dia = dia
        self.hora_inicio = hora_inicio
        self.hora_fin = hora_fin

    def describir(self):
        return (
            f"Horario {self.id} | "
            f"Docente: {self.docente_id} | "
            f"Materia: {self.materia_codigo} | "
            f"Curso: {self.curso_codigo} | "
            f"Aula: {self.aula_codigo} | "
            f"{self.dia}: "
            f"{self.hora_inicio} - {self.hora_fin}"
        )

    def tipo(self):
        return "Horario"

    def a_diccionario(self):
        return {
            "id": self.id,
            "docente_id": self.docente_id,
            "materia_codigo": self.materia_codigo,
            "curso_codigo": self.curso_codigo,
            "aula_codigo": self.aula_codigo,
            "dia": self.dia,
            "hora_inicio": self.hora_inicio,
            "hora_fin": self.hora_fin
        }