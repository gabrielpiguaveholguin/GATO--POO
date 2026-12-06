from repositories.json_repository import RepositorioJSON
from services.usuario_service import UsuarioService

repo = RepositorioJSON("data")
servicio = UsuarioService(repo)

usuario = servicio.buscar_usuario("admin")

if usuario is None:
    servicio.registrar_usuario(
        usuario="admin",
        clave="admin123",
        rol="administrador"
    )

    print("Administrador creado correctamente.")

elif usuario.get("rol") == "administrador":
    servicio.cambiar_clave("admin", "admin123")
    servicio.cambiar_estado(usuario["id"], True)

    print("Administrador actualizado correctamente.")

else:
    print("El usuario admin existe, pero no es administrador.")