from services.usuario_service import UsuarioService
from services.autenticacion_service import AutenticacionService


class GestionUsuarios:

    def __init__(self, repositorio, usuario_actual, auditoria=None):
        self.repositorio = repositorio
        self.usuario_actual = usuario_actual
        self.auditoria = auditoria
        self.usuario_service = UsuarioService(repositorio)

    # Comprobar permisos y estado de la cuenta actual
    def _comprobar_permisos(self):
        usuario = self.usuario_service.obtener_usuario(
            self.usuario_actual.get("id")
        )

        if not usuario or not usuario.get("activo", True):
            raise PermissionError(
                "La cuenta no existe o está desactivada."
            )

        if not AutenticacionService.tiene_permiso(
            usuario, "gestionar_usuarios"
        ):
            raise PermissionError("Acceso no autorizado.")

    # Eliminar información confidencial
    @staticmethod
    def _datos_publicos(usuario):
        if usuario is None:
            return None

        return {
            clave: valor
            for clave, valor in usuario.items()
            if clave != "clave_hash"
        }

    # Registrar acciones en auditoría
    def _registrar_auditoria(self, accion, detalle):
        if self.auditoria is not None:
            try:
                self.auditoria.registrar(
                    self.usuario_actual["usuario"],
                    "usuarios",
                    accion,
                    detalle
                )
            except Exception:
                raise RuntimeError(
                    "El cambio se guardó correctamente, "
                    "pero falló el registro de auditoría."
                ) from None

    # Registrar usuario
    def registrar_usuario(
        self, usuario, clave, rol, docente_id=None
    ):
        self._comprobar_permisos()

        if not isinstance(rol, str):
            raise ValueError("El rol no es válido.")

        rol = rol.strip().lower()

        if rol == "docente":
            datos = self.repositorio.cargar()
            docentes = datos.get("docentes", [])

            existe = any(
                docente.get("id") == docente_id
                for docente in docentes
            )

            if not docente_id or not existe:
                raise ValueError(
                    "El docente seleccionado no existe."
                )

        elif rol == "administrador":
            docente_id = None

        nuevo = self.usuario_service.registrar_usuario(
            usuario,
            clave,
            rol,
            docente_id
        )

        self._registrar_auditoria(
            "registrar",
            f"Usuario registrado: {nuevo['usuario']}"
        )

        return self._datos_publicos(nuevo)

    # Listar usuarios
    def listar_usuarios(self):
        self._comprobar_permisos()

        return self.usuario_service.listar_usuarios()

    # Buscar usuario
    def buscar_usuario(self, nombre_usuario):
        self._comprobar_permisos()

        usuario = self.usuario_service.buscar_usuario(
            nombre_usuario
        )

        return self._datos_publicos(usuario)

    # Cambiar contraseña
    def cambiar_clave(self, nombre_usuario, nueva_clave):
        self._comprobar_permisos()
        resultado = self.usuario_service.cambiar_clave(
            nombre_usuario, nueva_clave
        )
        self._registrar_auditoria(
            "cambiar_clave",
            f"Contraseña actualizada: {nombre_usuario}"
        )
        return resultado

    # Proteger cuentas administrativas
    def _proteger_administrador(self, usuario):
        if usuario["id"] == self.usuario_actual.get("id"):
            raise ValueError(
                "No puedes eliminar o desactivar "
                "tu propia cuenta."
            )

        if (
            usuario.get("rol") == "administrador"
            and usuario.get("activo", True)
        ):
            administradores = [
                registro
                for registro in self.usuario_service.listar_usuarios()
                if registro.get("rol") == "administrador"
                and registro.get("activo", True)
            ]

            if len(administradores) <= 1:
                raise ValueError(
                    "No puedes eliminar o desactivar "
                    "al último administrador activo."
                )

    # Activar o desactivar usuario
    def cambiar_estado(self, usuario_id, activo):
        self._comprobar_permisos()

        if not isinstance(activo, bool):
            raise ValueError("El estado no es válido.")

        usuario = self.usuario_service.obtener_usuario(
            usuario_id
        )

        if usuario is None:
            raise ValueError("El usuario no existe.")

        if not activo:
            self._proteger_administrador(usuario)

        resultado = self.usuario_service.cambiar_estado(
            usuario_id,
            activo
        )

        accion = "activar" if activo else "desactivar"

        self._registrar_auditoria(
            accion,
            f"Usuario: {usuario['usuario']}"
        )

        return self._datos_publicos(resultado)

    # Eliminar usuario
    def eliminar_usuario(self, usuario_id):
        self._comprobar_permisos()

        usuario = self.usuario_service.obtener_usuario(
            usuario_id
        )

        if usuario is None:
            raise ValueError("El usuario no existe.")

        self._proteger_administrador(usuario)

        resultado = self.usuario_service.eliminar_usuario(
            usuario_id
        )

        self._registrar_auditoria(
            "eliminar",
            f"Usuario eliminado: {usuario['usuario']}"
        )

        return resultado