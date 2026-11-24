from abc import ABC, abstractmethod
import hashlib


# Interfaz Guardable
class Guardable(ABC):
    @abstractmethod
    def guardar(self, datos): ...
    @abstractmethod
    def cargar(self): ...


# Interfaz Autenticable
class Autenticable(ABC):
    @abstractmethod
    def validar(self, usuario, clave): ...


class Archivo(Guardable):
    def __init__(self, ruta):
        self.ruta = Path(ruta)

    def guardar(self, datos):
        temporal = self.ruta.with_suffix(self.ruta.suffix + '.tmp')

        try:
            self.ruta.parent.mkdir(parents=True, exist_ok=True)

            with temporal.open('w', encoding='utf-8') as f:
                json.dump(datos, f, ensure_ascii=False, indent=2)

            temporal.replace(self.ruta)
        except OSError as error:

            if temporal.exists():
                temporal.unlink()

                raise RuntimeError(f"No se pudo guardar el archivo: {error}") from error

    def cargar(self):
        if not self.ruta.exists():
            return {}

        try:
            with self.ruta.open(encoding='utf-8') as f:
                datos = json.load(f)

            if not isinstance(datos, dict):
                raise RuntimeError("El archivo JSON tiene un formto incorrecto")
            return datos
        
        except json.JSONDecodeError as error:
            raise RuntimeError(f"El archivo está dañado: {error}") from error

        except OSError as error:
            raise RuntimeError(f"No se pudieron cargar los datos: {error}") from error


class ArchivoMemoria(Guardable):
    def __init__(self):
        self._memoria = {}

    # Método de instancia
    def guardar(self, datos):
        self._memoria = dict(datos)

    # Método de instancia
    def cargar(self):
        return dict(self._memoria)


class Login(Autenticable):
    def __init__(self, usuario='admin', clave='admin123'):
        self.usuario = usuario
        self.clave = clave

    # Método de instancia
    def validar(self, usuario, clave):
        return usuario.strip() == self.usuario and clave == self.clave


class LoginHash(Autenticable):
    def __init__(self, usuario='admin', clave='admin123'):
        self.usuario = usuario
        self.hash_clave = hashlib.sha256(clave.encode()).hexdigest()

    # Método de instancia
    def validar(self, usuario, clave):
        return (usuario.strip() == self.usuario
                and hashlib.sha256(clave.encode()).hexdigest() == self.hash_clave)


class Persona(ABC):
    contador = 0

    def __init__(self, nombre, identificacion):
        self.nombre = nombre
        self.identificacion = identificacion
        Persona.contador += 1
        self.id = f"p{Persona.contador}"

    # Método estático
    @staticmethod
    def ident_valida(ident):
        return len(ident) >= 3

    # Método abstracto
    @abstractmethod
    def describir(self): ...

    # Método de instancia
    def tipo(self):
        return type(self).__name__


# Herencia
class Estudiante(Persona):
    def __init__(self, nombre, identificacion, carrera):
        super().__init__(nombre, identificacion)
        self.carrera = carrera

    # Polimorfismo con clases abstractas
    def describir(self):
        return f"Estudiante {self.nombre} — {self.carrera}"


# Herencia
class Docente(Persona):
    def __init__(self, nombre, identificacion, materia):
        super().__init__(nombre, identificacion)
        self.materia = materia

    # Polimorfismo con clases abstractas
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