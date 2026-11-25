from services.autenticacion_service import AutenticacionService


class UsuarioService:
    """
    Servicio encargado de administrar los usuarios
    del sistema GATO.
    """

    @staticmethod
    def buscar_usuario(usuarios, nombre_usuario):
        """Busca un usuario por su nombre."""

        if not isinstance(usuarios, list):
            return None

        nombre_buscado = str(nombre_usuario).strip().casefold()

        for usuario in usuarios:

            if not isinstance(usuario, dict):
                continue

            nombre_guardado = str(
                usuario.get("usuario", "")
            ).strip().casefold()

            if nombre_guardado == nombre_buscado:
                return usuario

        return None

    @staticmethod
    def registrar_usuario(
        usuarios,
        nombre_usuario,
        clave,
        rol,
        docente_id=None
    ):
        """Registra un nuevo usuario."""

        if not isinstance(usuarios, list):
            raise ValueError("La lista de usuarios no es válida.")

        nombre_usuario = str(nombre_usuario).strip()
        rol = str(rol).strip().lower()

        if not nombre_usuario:
            raise ValueError("El nombre de usuario es obligatorio.")

        if not clave:
            raise ValueError("La contraseña es obligatoria.")

        if len(clave) < 6:
            raise ValueError(
                "La contraseña debe tener al menos 6 caracteres."
            )

        if rol not in AutenticacionService.ROLES_PERMITIDOS:
            raise ValueError("El rol seleccionado no es válido.")

        if UsuarioService.buscar_usuario(
            usuarios,
            nombre_usuario
        ):
            raise ValueError("El nombre de usuario ya existe.")

        if rol == "docente" and docente_id is None:
            raise ValueError(
                "Debe asociar el usuario con un docente."
            )

        nuevo_id = max(
            [
                usuario.get("id", 0)
                for usuario in usuarios
                if isinstance(usuario, dict)
                and isinstance(usuario.get("id"), int)
            ],
            default=0
        ) + 1

        nuevo_usuario = {
            "id": nuevo_id,
            "usuario": nombre_usuario,
            "clave_hash": AutenticacionService.generar_hash(clave),
            "rol": rol,
            "docente_id": docente_id
        }

        usuarios.append(nuevo_usuario)

        return nuevo_usuario

    @staticmethod
    def cambiar_clave(usuarios, nombre_usuario, nueva_clave):
        """Cambia la contraseña de un usuario."""

        if not nueva_clave or len(nueva_clave) < 6:
            raise ValueError(
                "La nueva contraseña debe tener al menos 6 caracteres."
            )

        usuario = UsuarioService.buscar_usuario(
            usuarios,
            nombre_usuario
        )

        if usuario is None:
            raise ValueError("El usuario no existe.")

        usuario["clave_hash"] = (
            AutenticacionService.generar_hash(nueva_clave)
        )

        return True

    @staticmethod
    def listar_usuarios(usuarios):
        """Devuelve los usuarios sin mostrar sus contraseñas."""

        if not isinstance(usuarios, list):
            return []

        listado = []

        for usuario in usuarios:

            if not isinstance(usuario, dict):
                continue

            listado.append({
                "id": usuario.get("id"),
                "usuario": usuario.get("usuario"),
                "rol": usuario.get("rol"),
                "docente_id": usuario.get("docente_id")
            })

        return listado

    @staticmethod
    def guardar_usuarios(repo, usuarios):
        """Guarda los usuarios en el repositorio."""

        datos = repo.cargar()
        datos["usuarios"] = usuarios
        repo.guardar(datos)

    @staticmethod
    def cargar_usuarios(repo):
        """Recupera los usuarios almacenados."""

        datos = repo.cargar()
        return datos.get("usuarios", [])