from services.autenticacion_service import AutenticacionService


def sesion_valida(usuario, datos):
    if not isinstance(usuario, dict):
        return False

    if not usuario.get("activo", True):
        return False

    rol = usuario.get("rol")

    if rol not in AutenticacionService.ROLES_PERMITIDOS:
        return False

    registro = next(
        (
            u for u in datos.get("usuarios", [])
            if u.get("usuario") == usuario.get("usuario")
            and u.get("id") == usuario.get("id")
        ),
        None
    )

    if registro is None or not registro.get("activo", True):
        return False

    if registro.get("rol") != rol:
        return False

    if rol == "docente":
        docente_id = usuario.get("docente_id")

        if not docente_id:
            return False

        if registro.get("docente_id") != docente_id:
            return False

        return any(
            d.get("id") == docente_id
            for d in datos.get("docentes", [])
        )

    return True
