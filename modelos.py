from abc import ABC, abstractmethod
import hashlib
import json
from pathlib import Path


# =========================================================
# INTERFACES (contratos que otras clases deben cumplir)
# =========================================================

# Interfaz Guardable: cualquier forma de guardar/cargar datos
class Guardable(ABC):
    @abstractmethod
    def guardar(self, datos): ...
    @abstractmethod
    def cargar(self): ...


# Interfaz Autenticable: cualquier forma de validar credenciales
class Autenticable(ABC):
    @abstractmethod
    def validar(self, usuario, clave): ...


# =========================================================
# IMPLEMENTACIÓN 1 DE Guardable: guarda en archivo JSON
# =========================================================
class Archivo(Guardable):
    def __init__(self, ruta):
        self.ruta = Path(ruta)

    # Método de instancia
    def guardar(self, datos):
        with self.ruta.open('w', encoding='utf-8') as f:
            json.dump(datos, f, ensure_ascii=False, indent=2)

    # Método de instancia
    def cargar(self):
        if not self.ruta.exists():
            return {}
        with self.ruta.open(encoding='utf-8') as f:
            return json.load(f)


# =========================================================
# IMPLEMENTACIÓN 2 DE Guardable: guarda solo en memoria (se pierde al cerrar)
# =========================================================
class ArchivoMemoria(Guardable):
    def __init__(self):
        self._memoria = {}

    # Método de instancia
    def guardar(self, datos):
        self._memoria = dict(datos)

    # Método de instancia
    def cargar(self):
        return dict(self._memoria)


# =========================================================
# IMPLEMENTACIÓN 1 DE Autenticable: usuario/clave en texto plano
# =========================================================
class Login(Autenticable):
    def __init__(self, usuario='admin', clave='admin123'):
        self.usuario = usuario
        self.clave = clave

    # Método de instancia
    def validar(self, usuario, clave):
        return usuario.strip() == self.usuario and clave == self.clave


# =========================================================
# IMPLEMENTACIÓN 2 DE Autenticable: guarda la clave con hash SHA-256
# =========================================================
class LoginHash(Autenticable):
    def __init__(self, usuario='admin', clave='admin123'):
        self.usuario = usuario
        self.hash_clave = hashlib.sha256(clave.encode()).hexdigest()

    # Método de instancia
    def validar(self, usuario, clave):
        return (usuario.strip() == self.usuario
                and hashlib.sha256(clave.encode()).hexdigest() == self.hash_clave)


# =========================================================
# CLASE ABSTRACTA: Persona (no se puede instanciar sola)
# =========================================================
class Persona(ABC):
    contador = 0

    def __init__(self, nombre, identificacion):
        self.nombre = nombre
        self.identificacion = identificacion
        Persona.contador += 1
        self.id = f"p{Persona.contador}"

    # Método estático: valida un texto, no necesita instancia
    @staticmethod
    def ident_valida(ident):
        return len(ident) >= 3

    # Método abstracto: cada subclase DEBE implementar describir
    @abstractmethod
    def describir(self): ...

    # Método de instancia
    def tipo(self):
        return type(self).__name__


# Herencia: Estudiante hereda de Persona
class Estudiante(Persona):
    def __init__(self, nombre, identificacion, carrera):
        super().__init__(nombre, identificacion)
        self.carrera = carrera

    # Polimorfismo con clases abstractas: misma firma, comportamiento distinto
    def describir(self):
        return f"Estudiante {self.nombre} — {self.carrera}"


# Herencia: Docente hereda de Persona
class Docente(Persona):
    def __init__(self, nombre, identificacion, materia):
        super().__init__(nombre, identificacion)
        self.materia = materia

    # Polimorfismo con clases abstractas: misma firma, comportamiento distinto
    def describir(self):
        return f"Docente {self.nombre} — {self.materia}"


class Curso:
    def __init__(self, codigo, nivel, paralelo):
        self.codigo = codigo or f"{nivel.split()[0]}{paralelo}"
        self.nivel = nivel
        self.paralelo = paralelo

    # Método de instancia
    def describir(self):
        return f"Curso {self.codigo} — {self.nivel} — {self.paralelo}"

    # Método de instancia
    def tipo(self):
        return "Curso"