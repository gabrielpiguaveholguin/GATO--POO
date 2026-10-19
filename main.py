import tkinter as tk
from tkinter import messagebox, simpledialog
from modelos import (
    Archivo, ArchivoMemoria, Login, LoginHash,
)
from ui import VentanaLogin, App


def elegir_implementaciones():
    # ---------------------------------------------------------
    # INYECCIÓN DE DEPENDENCIAS
    # Aquí se DECIDE qué implementación concreta usar, y luego
    # se INYECTA en VentanaLogin y App. Si mañana agregamos
    # LoginLDAP o ArchivoSQL, solo cambiamos este selector;
    # ni VentanaLogin ni App se tocan.
    # ---------------------------------------------------------
    eleccion_auth = simpledialog.askstring(
        'Autenticación',
        'Elige método de autenticación:\n'
        '  1 = Login (texto plano)\n'
        '  2 = LoginHash (SHA-256)',
        initialvalue='1')
    if eleccion_auth is None:
        return None, None
    auth = LoginHash() if eleccion_auth.strip() == '2' else Login()

    eleccion_repo = simpledialog.askstring(
        'Persistencia',
        'Elige forma de guardar los datos:\n'
        '  1 = Archivo (datos.json)\n'
        '  2 = ArchivoMemoria (se pierde al cerrar)',
        initialvalue='1')
    if eleccion_repo is None:
        return None, None
    repo = ArchivoMemoria() if eleccion_repo.strip() == '2' else Archivo('datos.json')

    return auth, repo


def main():
    # Inyección de dependencias: se eligen UNA sola vez y se pasan a las clases
    auth, repo = elegir_implementaciones()
    if auth is None or repo is None:
        return

    root = tk.Tk()

    def abrir():
        otra = tk.Tk()
        # Inyección de dependencias: App no crea su repo, se lo damos hecho
        App(otra, repo)
        otra.mainloop()

    # Inyección de dependencias: VentanaLogin no crea su auth, se lo damos hecho
    VentanaLogin(root, auth, abrir)
    root.mainloop()


if __name__ == '__main__':
    main()