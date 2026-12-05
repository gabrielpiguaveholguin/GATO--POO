from datetime import datetime
import uuid

from services.autenticacion_service import AutenticacionService

class UsuarioService:

    ROLES_PERMITIDOS = {
        "administrador",
        "docente"
    }

    LONGITUD_MINIMA_CLAVE = 6

    def __init__(self, repositorio, autenticacion=None):
        self.repositorio = repositorio
        self.autenticacion = (
            autenticacion
            if autenticacion is not None
            else AutenticacionService
        )

    def _cargar_usuarios(self):
        usuarios = self.repositorio.cargar_usuarios()

        if not isinstance(usuarios, list):
            raise ValueError(
                "Los datos de usuarios no son válidos."
            )

        return usuarios

    def _guardar_usuarios(self, usuarios):
        self.repositorio.guardar_usuarios(usuarios)

    @staticmethod
    def _normalizar_usuario(nombre_usuario):
        if not isinstance(nombre_usuario, str):
            return ""

        return nombre_usuario.strip().casefold()

    @staticmethod
    def _validar_clave(clave):
        if not isinstance(clave, str) or not clave:
            raise ValueError(
                "La contraseña es obligatoria."
            )

        if len(clave) < UsuarioService.LONGITUD_MINIMA_CLAVE:
            raise ValueError(
                "La contraseña debe tener al menos 6 caracteres."
            )

    def registrar_usuario(
        self,
        usuario,
        clave,
        rol,
        docente_id=None
    ):
        if not isinstance(usuario, str):
            raise ValueError(
                "El nombre de usuario no es válido."
            )

        if not isinstance(rol, str):
            raise ValueError(
                "El rol seleccionado no es válido."
            )

        usuario = usuario.strip()
        rol = rol.strip().lower()

        if not usuario:
            raise ValueError(
                "El nombre de usuario es obligatorio."
            )

        self._validar_clave(clave)

        if rol not in self.ROLES_PERMITIDOS:
            raise ValueError(
                "El rol seleccionado no es válido."
            )

# Validar la relación entre usuario y docente.
        if rol == "docente":

            if not isinstance(docente_id, str) or not docente_id.strip():

                raise ValueError(
                    "Debe asociarse el usuario a un docente."
                )

            docente_id = docente_id.strip()

            datos = self.repositorio.cargar()

            docentes_ids = {
                docente["id"]
                for docente in datos.get("docentes", [])
            }

            if docente_id not in docentes_ids:

                raise ValueError(
                    f"El docente {docente_id} no existe."
                )

        usuarios = self._cargar_usuarios()

        if self.buscar_usuario(usuario):
            raise ValueError(
                "El nombre de usuario ya está registrado."
            )

        usuario_nuevo = {
            "id": str(uuid.uuid4()),
            "usuario": usuario,
            "clave_hash": self.autenticacion.generar_hash(clave),
            "rol": rol,
            "docente_id": docente_id,
            "fecha_registro": datetime.now().isoformat(),
            "activo": True
        }

        usuarios.append(usuario_nuevo)

        self._guardar_usuarios(usuarios)

        return usuario_nuevo

    def obtener_usuarios(self):
        return self._cargar_usuarios()

    def obtener_usuario(self, usuario_id):
        if not usuario_id:
            return None

        usuarios = self._cargar_usuarios()

        for usuario in usuarios:
            if not isinstance(usuario, dict):
                continue

            if usuario.get("id") == usuario_id:
                return usuario

        return None

    def buscar_usuario(self, nombre_usuario):
        nombre_buscado = self._normalizar_usuario(
            nombre_usuario
        )

        if not nombre_buscado:
            return None

        usuarios = self._cargar_usuarios()

        for usuario in usuarios:
            if not isinstance(usuario, dict):
                continue

            nombre_guardado = self._normalizar_usuario(
                usuario.get("usuario", "")
            )

            if nombre_guardado == nombre_buscado:
                return usuario

        return None

    def cambiar_clave(self, nombre_usuario, nueva_clave):
        self._validar_clave(nueva_clave)

        nombre_buscado = self._normalizar_usuario(
            nombre_usuario
        )

        if not nombre_buscado:
            raise ValueError(
                "El nombre de usuario no es válido."
            )

        usuarios = self._cargar_usuarios()

        for usuario in usuarios:
            if not isinstance(usuario, dict):
                continue

            nombre_guardado = self._normalizar_usuario(
                usuario.get("usuario", "")
            )

            if nombre_guardado == nombre_buscado:
                usuario["clave_hash"] = (
                    self.autenticacion.generar_hash(
                        nueva_clave
                    )
                )

                self._guardar_usuarios(usuarios)

                return True

        raise ValueError("El usuario no existe.")

    def listar_usuarios(self):
        usuarios = self._cargar_usuarios()

        listado = []

        for usuario in usuarios:
            if not isinstance(usuario, dict):
                continue

            listado.append({
                "id": usuario.get("id"),
                "usuario": usuario.get("usuario"),
                "rol": usuario.get("rol"),
                "docente_id": usuario.get("docente_id"),
                "fecha_registro": usuario.get("fecha_registro"),
                "activo": usuario.get("activo", True)
            })

        return listado

    def cambiar_estado(self, usuario_id, activo):
        if not isinstance(activo, bool):
            raise ValueError(
                "El estado debe ser verdadero o falso."
            )

        usuarios = self._cargar_usuarios()

        for usuario in usuarios:
            if not isinstance(usuario, dict):
                continue

            if usuario.get("id") == usuario_id:
                usuario["activo"] = activo

                self._guardar_usuarios(usuarios)

                return usuario

        raise ValueError(
            "No se encontró el usuario solicitado."
        )

    def eliminar_usuario(self, usuario_id):
        usuarios = self._cargar_usuarios()

        usuarios_actualizados = [
            usuario
            for usuario in usuarios
            if not isinstance(usuario, dict)
            or usuario.get("id") != usuario_id
        ]

        if len(usuarios_actualizados) == len(usuarios):
            raise ValueError(
                "El usuario que deseas eliminar no existe."
            )

        self._guardar_usuarios(usuarios_actualizados)

        return True