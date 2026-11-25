import getpass

from repositories.json_repository import RepositorioJSON
from services.usuario_service import UsuarioService


def crear_administrador():
    repo = RepositorioJSON("data")

    usuarios = UsuarioService.cargar_usuarios(repo)

    administradores = [
        usuario
        for usuario in usuarios
        if isinstance(usuario, dict)
        and usuario.get("rol") == "administrador"
    ]

    if administradores:
        print("Ya existe un administrador registrado.")
        return

    print("\n================================")
    print("       CONFIGURACIÓN DE GATO")
    print("================================\n")

    nombre = input("Nombre de usuario: ").strip()

    clave = getpass.getpass("Contraseña: ")
    confirmar = getpass.getpass("Confirma la contraseña: ")

    if clave != confirmar:
        print("\nLas contraseñas no coinciden.")
        return

    try:
        UsuarioService.registrar_usuario(
            usuarios,
            nombre,
            clave,
            "administrador"
        )

        UsuarioService.guardar_usuarios(repo, usuarios)

        print("\nAdministrador creado correctamente.")
        print("Ya puedes iniciar sesión en GATO.")

    except ValueError as error:
        print(f"\nError: {error}")


if __name__ == "__main__":
    crear_administrador()