import hashlib
import hmac
import os
import base64


class AutenticacionService:
    """
    Servicio encargado de verificar las credenciales
    y administrar la autenticación de los usuarios.
    """

    ROLES_PERMITIDOS = {
        "administrador",
        "docente"
    }

    ALGORITMO = "pbkdf2_sha256"
    ITERACIONES = 310000
    LONGITUD_SAL = 16
    LONGITUD_HASH = 32

    @staticmethod
    def generar_hash(clave):
        """
        Genera un hash seguro de la contraseña utilizando
        PBKDF2, SHA-256 y una sal aleatoria.
        """

        if not isinstance(clave, str) or not clave:
            raise ValueError("La contraseña no es válida.")

        sal = os.urandom(
            AutenticacionService.LONGITUD_SAL
        )

        hash_clave = hashlib.pbkdf2_hmac(
            "sha256",
            clave.encode("utf-8"),
            sal,
            AutenticacionService.ITERACIONES,
            dklen=AutenticacionService.LONGITUD_HASH
        )

        sal_codificada = base64.b64encode(
            sal
        ).decode("ascii")

        hash_codificado = base64.b64encode(
            hash_clave
        ).decode("ascii")

        return (
            f"{AutenticacionService.ALGORITMO}$"
            f"{AutenticacionService.ITERACIONES}$"
            f"{sal_codificada}$"
            f"{hash_codificado}"
        )

    @staticmethod
    def verificar_clave(clave, hash_guardado):
        """
        Comprueba una contraseña utilizando el hash almacenado.
        """

        if not isinstance(clave, str):
            return False

        if not isinstance(hash_guardado, str):
            return False

        try:
            algoritmo, iteraciones, sal, hash_original = (
                hash_guardado.split("$")
            )

            if algoritmo != AutenticacionService.ALGORITMO:
                return False

            iteraciones = int(iteraciones)

            if not 100000 <= iteraciones <= 2000000:
                return False

            sal = base64.b64decode(
                sal,
                validate=True
            )

            hash_original = base64.b64decode(
                hash_original,
                validate=True
            )

            if len(sal) != AutenticacionService.LONGITUD_SAL:
                return False

            if len(hash_original) != AutenticacionService.LONGITUD_HASH:
                return False

            hash_ingresado = hashlib.pbkdf2_hmac(
                "sha256",
                clave.encode("utf-8"),
                sal,
                iteraciones,
                dklen=AutenticacionService.LONGITUD_HASH
            )

            return hmac.compare_digest(
                hash_ingresado,
                hash_original
            )

        except (ValueError, TypeError, AttributeError):
            return False

    @staticmethod
    def validar_usuario(usuario):
        """
        Comprueba que los datos del usuario sean correctos.
        """

        if not isinstance(usuario, dict):
            return False

        nombre_usuario = str(
            usuario.get("usuario", "")
        ).strip()

        hash_clave = usuario.get("clave_hash")

        rol = str(
            usuario.get("rol", "")
        ).strip().lower()

        if not nombre_usuario:
            return False

        if rol not in AutenticacionService.ROLES_PERMITIDOS:
            return False

        if not AutenticacionService.verificar_formato_hash(
            hash_clave
        ):
            return False

        if rol == "docente":
            if usuario.get("docente_id") is None:
                return False

        return True

    @staticmethod
    def verificar_formato_hash(hash_guardado):
        """
        Comprueba que el hash tenga el formato PBKDF2 esperado.
        """

        if not isinstance(hash_guardado, str):
            return False

        try:
            algoritmo, iteraciones, sal, hash_clave = (
                hash_guardado.split("$")
            )

            if algoritmo != AutenticacionService.ALGORITMO:
                return False

            iteraciones = int(iteraciones)

            if not 100000 <= iteraciones <= 2000000:
                return False

            sal_decodificada = base64.b64decode(
                sal,
                validate=True
            )

            hash_decodificado = base64.b64decode(
                hash_clave,
                validate=True
            )

            return (
                len(sal_decodificada)
                == AutenticacionService.LONGITUD_SAL
                and
                len(hash_decodificado)
                == AutenticacionService.LONGITUD_HASH
            )

        except (ValueError, TypeError):
            return False

    @staticmethod
    def autenticar(usuario, clave, usuarios):
        """
        Comprueba las credenciales y devuelve los datos
        del usuario autenticado.
        """

        if not isinstance(usuario, str) or not usuario.strip():
            return None

        if not isinstance(clave, str) or not clave:
            return None

        if not isinstance(usuarios, list):
            return None

        usuario_buscado = usuario.strip().casefold()

        for registro in usuarios:

            if not AutenticacionService.validar_usuario(registro):
                continue

            if not registro.get("activo", True):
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
        """
        Comprueba los permisos según el rol.
        """

        if not isinstance(usuario, dict):
            return False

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

        rol = usuario.get("rol")

        return permiso in permisos.get(rol, set())