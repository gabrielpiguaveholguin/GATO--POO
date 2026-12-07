import json
import shutil
import stat
import tempfile
import zipfile

from datetime import datetime
from pathlib import Path
from uuid import uuid4

from services.validacion_service import ValidacionService
from services.autenticacion_service import AutenticacionService
from services.usuario_service import UsuarioService
from services.auditoria_service import AuditoriaService


class RespaldoService:

    VERSION = 1
    MANIFIESTO = "manifest.json"
    AUDITORIA = "auditoria.json"
    LIMITE_ARCHIVO = 20 * 1024 * 1024
    LIMITE_TOTAL = 100 * 1024 * 1024

    def __init__(self, repositorio, destino):
        self.repositorio = repositorio
        self.directorio = Path(
            repositorio.directorio
        ).resolve()
        self.destino = Path(destino).resolve()

        proyecto = Path(__file__).resolve().parent.parent

        if (
            self.destino == proyecto
            or proyecto in self.destino.parents
        ):
            raise ValueError(
                "El respaldo debe guardarse fuera del proyecto."
            )

        if (
            self.destino == self.directorio
            or self.directorio in self.destino.parents
        ):
            raise ValueError(
                "El respaldo debe guardarse fuera de data."
            )

    def _comprobar_permisos(self, usuario_actual):
        if not isinstance(usuario_actual, dict):
            raise PermissionError("Usuario no autorizado.")

        usuario = UsuarioService(
            self.repositorio
        ).obtener_usuario(usuario_actual.get("id"))

        if (
            not usuario
            or not usuario.get("activo", True)
            or usuario.get("rol") != "administrador"
            or not AutenticacionService.validar_usuario(usuario)
            or not AutenticacionService.tiene_permiso(
                usuario, "gestionar_configuracion"
            )
        ):
            raise PermissionError(
                "Solo administradores activos pueden "
                "realizar esta operación."
            )

        return usuario

    def _archivos_obligatorios(self):
        return set(self.repositorio.ARCHIVOS.values())

    def _archivos_permitidos(self):
        return self._archivos_obligatorios() | {
            self.AUDITORIA
        }

    def _validar_usuarios(self, datos):
        usuarios = datos["usuarios"]

        if not isinstance(usuarios, list):
            raise ValueError("Lista de usuarios inválida.")

        ids = set()
        nombres = set()
        administrador_activo = False

        docentes = {
            docente["id"]
            for docente in datos["docentes"]
        }

        for usuario in usuarios:
            if not AutenticacionService.validar_usuario(usuario):
                raise ValueError("Registro de usuario inválido.")

            identificador = usuario.get("id")
            nombre = usuario.get("usuario")
            rol = usuario.get("rol")
            activo = usuario.get("activo", True)

            if (
                not isinstance(identificador, str)
                or not identificador.strip()
                or not isinstance(nombre, str)
                or not nombre.strip()
                or type(activo) is not bool
                or rol not in {"administrador", "docente"}
            ):
                raise ValueError("Datos de usuario inválidos.")

            nombre = nombre.strip().casefold()

            if identificador in ids or nombre in nombres:
                raise ValueError("Usuario duplicado.")

            ids.add(identificador)
            nombres.add(nombre)

            if rol == "docente":
                if usuario.get("docente_id") not in docentes:
                    raise ValueError(
                        "Usuario asociado a un docente inexistente."
                    )

            if rol == "administrador" and activo:
                administrador_activo = True

        if not administrador_activo:
            raise ValueError(
                "Debe existir al menos un administrador activo."
            )

    def _validar_auditoria(self, registros):
        campos = (
            "id", "fecha", "usuario",
            "modulo", "accion", "detalle"
        )

        if not isinstance(registros, list):
            raise ValueError("Historial de auditoría inválido.")

        for registro in registros:
            if not isinstance(registro, dict) or not all(
                isinstance(registro.get(campo), str)
                for campo in campos
            ):
                raise ValueError(
                    "Registro de auditoría inválido."
                )

    def _validar_contenido(self, contenido):
        nombres = set(contenido)

        if not self._archivos_obligatorios() <= nombres:
            raise ValueError(
                "Faltan archivos obligatorios del sistema."
            )

        if not nombres <= self._archivos_permitidos():
            raise ValueError("Existen archivos no permitidos.")

        datos = {}

        for entidad, nombre in self.repositorio.ARCHIVOS.items():
            datos[entidad] = json.loads(
                contenido[nombre].decode("utf-8")
            )

        ValidacionService.validar_datos(datos)
        self._validar_usuarios(datos)

        if self.AUDITORIA in contenido:
            self._validar_auditoria(
                json.loads(
                    contenido[self.AUDITORIA].decode("utf-8")
                )
            )

    def _leer_datos_actuales(self):
        contenido = {}
        total = 0

        for nombre in sorted(self._archivos_permitidos()):
            ruta = self.directorio / nombre

            if not ruta.exists():
                if nombre == self.AUDITORIA:
                    continue

                raise ValueError(
                    f"Falta {nombre}. Inicialice el sistema."
                )

            if ruta.is_symlink() or not ruta.is_file():
                raise ValueError("Archivo de datos inválido.")

            if ruta.stat().st_size > self.LIMITE_ARCHIVO:
                raise ValueError("Archivo demasiado grande.")

            contenido[nombre] = ruta.read_bytes()
            total += len(contenido[nombre])

            if total > self.LIMITE_TOTAL:
                raise ValueError("Respaldo demasiado grande.")

        self._validar_contenido(contenido)

        return contenido

    def crear_respaldo(self, usuario_actual):
        self._comprobar_permisos(usuario_actual)

        contenido = self._leer_datos_actuales()

        self.destino.mkdir(parents=True, exist_ok=True)

        fecha = datetime.now().strftime("%Y%m%d_%H%M%S")

        ruta = self.destino / (
            f"respaldo_{fecha}_{uuid4().hex[:8]}.zip"
        )

        temporal = ruta.with_suffix(".tmp")

        manifiesto = {
            "version": self.VERSION,
            "fecha": datetime.now().isoformat(),
            "archivos": sorted(contenido)
        }

        try:
            with zipfile.ZipFile(
                temporal, "x", zipfile.ZIP_DEFLATED
            ) as archivo:

                archivo.writestr(
                    self.MANIFIESTO,
                    json.dumps(
                        manifiesto,
                        ensure_ascii=False,
                        indent=4
                    )
                )

                for nombre, datos in contenido.items():
                    archivo.writestr(nombre, datos)

            self.validar_respaldo(temporal)

            temporal.replace(ruta)

        finally:
            if temporal.exists():
                temporal.unlink()

        return ruta

    def _leer_respaldo(self, ruta_zip):
        try:
            with zipfile.ZipFile(ruta_zip, "r") as archivo:
                elementos = archivo.infolist()
                nombres = [e.filename for e in elementos]

                permitidos = self._archivos_permitidos() | {
                    self.MANIFIESTO
                }

                if len(nombres) != len(set(nombres)):
                    raise ValueError("Archivos duplicados en ZIP.")

                if not set(nombres) <= permitidos:
                    raise ValueError(
                        "El ZIP contiene rutas o archivos no permitidos."
                    )

                if self.MANIFIESTO not in nombres:
                    raise ValueError("Falta el manifiesto.")

                total = 0

                for elemento in elementos:
                    modo = elemento.external_attr >> 16

                    if (
                        elemento.is_dir()
                        or stat.S_ISLNK(modo)
                        or elemento.flag_bits & 1
                    ):
                        raise ValueError(
                            "Elemento ZIP no permitido."
                        )

                    if elemento.file_size > self.LIMITE_ARCHIVO:
                        raise ValueError("Archivo demasiado grande.")

                    total += elemento.file_size

                if total > self.LIMITE_TOTAL:
                    raise ValueError("ZIP demasiado grande.")

                manifiesto = json.loads(
                    archivo.read(self.MANIFIESTO).decode("utf-8")
                )

                if not isinstance(manifiesto, dict):
                    raise ValueError("Manifiesto inválido.")

                if manifiesto.get("version") != self.VERSION:
                    raise ValueError("Versión incompatible.")

                archivos = manifiesto.get("archivos")
                fecha = manifiesto.get("fecha")

                if (
                    not isinstance(archivos, list)
                    or not all(
                        isinstance(n, str) for n in archivos
                    )
                    or len(archivos) != len(set(archivos))
                    or not isinstance(fecha, str)
                ):
                    raise ValueError("Manifiesto inválido.")

                datetime.fromisoformat(fecha)

                if set(archivos) != (
                    set(nombres) - {self.MANIFIESTO}
                ):
                    raise ValueError(
                        "El contenido no coincide con el manifiesto."
                    )

                contenido = {
                    nombre: archivo.read(nombre)
                    for nombre in archivos
                }

                self._validar_contenido(contenido)

                return manifiesto, contenido

        except (
            zipfile.BadZipFile,
            OSError,
            UnicodeError,
            json.JSONDecodeError,
            KeyError,
            TypeError,
            RuntimeError,
            NotImplementedError
        ) as error:
            raise ValueError(
                "No se pudo validar el respaldo."
            ) from error

    def validar_respaldo(self, ruta_zip):
        manifiesto, _ = self._leer_respaldo(ruta_zip)
        return manifiesto

    def _reemplazar_directorio(self, origen, destino):
        origen.replace(destino)

    def restaurar(self, ruta_zip, usuario_actual):
        usuario = self._comprobar_permisos(usuario_actual)

        _, contenido = self._leer_respaldo(ruta_zip)

        for elemento in self.directorio.iterdir():
            if (
                elemento.name not in self._archivos_permitidos()
                or elemento.is_symlink()
                or not elemento.is_file()
            ):
                raise ValueError(
                    "Existen elementos desconocidos en data. "
                    "Restauracion cancelada para evitar perdida de datos."
                )

        preventivo = self.crear_respaldo(usuario_actual)

        temporal = Path(
            tempfile.mkdtemp(
                prefix="gato_restauracion_",
                dir=self.directorio.parent
            )
        )

        nuevo = temporal / "nuevo"
        original = temporal / "original"

        nuevo.mkdir()

        conservar_temporal = False

        try:
            for nombre, datos in contenido.items():
                (nuevo / nombre).write_bytes(datos)

            comprobacion = {
                nombre: (nuevo / nombre).read_bytes()
                for nombre in contenido
            }

            self._validar_contenido(comprobacion)

            self._reemplazar_directorio(
                self.directorio, original
            )

            try:
                self._reemplazar_directorio(
                    nuevo, self.directorio
                )

                self._leer_datos_actuales()

                AuditoriaService(self.directorio).registrar(
                    usuario["usuario"],
                    "respaldos",
                    "Restauración",
                    "Respaldo restaurado correctamente."
                )

            except Exception as error:
                try:
                    if self.directorio.exists():
                        self.directorio.replace(
                            temporal / "fallido"
                        )

                    original.replace(self.directorio)

                except Exception as error_recuperacion:
                    conservar_temporal = True

                    raise RuntimeError(
                        "Falló la recuperación. "
                        f"Datos originales: {original}. "
                        "No reinicie el sistema."
                    ) from error_recuperacion

                raise RuntimeError(
                    "Falló la restauración. "
                    "Se recuperaron los datos originales."
                ) from error

        finally:
            if not conservar_temporal:
                shutil.rmtree(temporal)

        return preventivo