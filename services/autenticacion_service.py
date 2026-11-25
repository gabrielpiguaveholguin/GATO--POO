import hashlib
import hmac


class AutenticacionService:
    """
    Servicio encargado de verificar las credenciales
    y administrar la autenticación de los usuarios.
    """

    ROLES_PERMITIDOS = {
        "administrador",
        "docente"
    }

    @staticmethod
    def generar_hash(clave):
        """Genera un hash SHA-256 de la contraseña."""

        return hashlib.sha256(
            clave.encode("utf-8")
        ).hexdigest()

    @staticmethod
    def verificar_clave(clave, hash_guardado):
        """Compara la contraseña ingresada con su hash."""

        hash_ingresado = (
            AutenticacionService.generar_hash(clave)
        )

        return hmac.compare_digest(
            hash_ingresado,
            hash_guardado
        )

    @staticmethod
    def validar_usuario(usuario):
        """Comprueba que los datos del usuario sean correctos."""

        if not isinstance(usuario, dict):
            return False

        nombre_usuario = str(
            usuario.get("usuario", "")
        ).strip()

        hash_clave = str(
            usuario.get("clave_hash", "")
        ).strip()

        rol = str(
            usuario.get("rol", "")
        ).strip().lower()

        if not nombre_usuario or not hash_clave:
            return False

        if rol not in AutenticacionService.ROLES_PERMITIDOS:
            return False

        if len(hash_clave) != 64:
            return False

        return True

    @staticmethod
    def autenticar(usuario, clave, usuarios):
        """
        Comprueba las credenciales y devuelve los datos
        del usuario autenticado.
        """

        if not usuario or not clave:
            return None

        if not isinstance(usuarios, list):
            return None

        usuario_buscado = usuario.strip().casefold()

        for registro in usuarios:

            if not AutenticacionService.validar_usuario(registro):
                continue

            nombre_guardado = (
                registro["usuario"].strip().casefold()
            )

            if nombre_guardado == usuario_buscado:

                if AutenticacionService.verificar_clave(
                    clave,
                    registro["clave_hash"]
                ):

                    return {
                        "id": registro.get("id"),
                        "usuario": registro["usuario"],
                        "rol": registro["rol"].lower(),
                        "docente_id": registro.get("docente_id")
                    }

                return None

        return None

    @staticmethod
    def tiene_permiso(usuario, permiso):
        """Comprueba los permisos según el rol."""

        if not isinstance(usuario, dict):
            return False

        rol = usuario.get("rol")

        permisos = {
            "administrador": {
                "gestionar_usuarios",
                "gestionar_docentes",
                "gestionar_cursos",
                "gestionar_materias",
                "gestionar_aulas",
                "gestionar_configuracion",
                "gestionar_horarios",
                "consultar_reportes"
            },

            "docente": {
                "consultar_horario",
                "consultar_materias_asignadas"
            }
        }

        return permiso in permisos.get(rol, set())