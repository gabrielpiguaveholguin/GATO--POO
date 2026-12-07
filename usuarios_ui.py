"""Interfaz de gestión de usuarios de GATO y demostración independiente."""
import tkinter as tk
from tkinter import ttk, messagebox

from services.gestion_usuarios_service import GestionUsuarios


class UsuariosFrame(ttk.Frame):
    def __init__(self, parent, repositorio, usuario_actual, auditoria=None, al_actualizar=None):
        super().__init__(parent, padding=16)
        self.repositorio = repositorio
        self.al_actualizar = al_actualizar
        self.gestion = GestionUsuarios(repositorio, usuario_actual, auditoria)
        # Comprobar el acceso antes de mostrar el formulario.
        usuarios = self.gestion.listar_usuarios()

        self.usuario = tk.StringVar(master=self)
        self.clave = tk.StringVar(master=self)
        self.rol = tk.StringVar(master=self, value="administrador")
        self.docente = tk.StringVar(master=self)
        self.docentes = {}

        ttk.Label(self, text="Gestión de usuarios", font=("Arial", 18, "bold")).pack(anchor="w")
        ttk.Label(self, text="Escribe un usuario para buscarlo o selecciona una fila para modificarla.").pack(anchor="w", pady=(2, 12))

        formulario = ttk.LabelFrame(self, text="Datos de la cuenta", padding=12)
        formulario.pack(fill="x")
        formulario.columnconfigure(1, weight=1)
        formulario.columnconfigure(3, weight=1)

        ttk.Label(formulario, text="Usuario:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        ttk.Entry(formulario, textvariable=self.usuario).grid(row=0, column=1, sticky="ew", padx=5)
        ttk.Label(formulario, text="Contraseña:").grid(row=0, column=2, sticky="w", padx=5)
        ttk.Entry(formulario, textvariable=self.clave, show="*").grid(row=0, column=3, sticky="ew", padx=5)

        ttk.Label(formulario, text="Rol:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        roles = ttk.Combobox(formulario, textvariable=self.rol, values=("administrador", "docente"), state="readonly")
        roles.grid(row=1, column=1, sticky="ew", padx=5)
        roles.bind("<<ComboboxSelected>>", self._cambiar_rol)
        ttk.Label(formulario, text="Docente:").grid(row=1, column=2, sticky="w", padx=5)
        self.combo_docente = ttk.Combobox(formulario, textvariable=self.docente, state="disabled")
        self.combo_docente.grid(row=1, column=3, sticky="ew", padx=5)

        botones = ttk.Frame(self)
        botones.pack(fill="x", pady=12)
        for texto, evento in (
            ("Registrar", self.registrar), ("Buscar", self.buscar),
            ("Cambiar clave", self.cambiar_clave),
            ("Activar/Desactivar", self.cambiar_estado),
            ("Eliminar", self.eliminar), ("Limpiar", self.limpiar),
        ):
            ttk.Button(botones, text=texto, command=evento).pack(side="left", padx=(0, 6))

        tabla = ttk.Frame(self)
        tabla.pack(fill="both", expand=True)
        tabla.columnconfigure(0, weight=1)
        tabla.rowconfigure(0, weight=1)
        columnas = ("usuario", "rol", "docente", "estado", "fecha")
        self.lista = ttk.Treeview(tabla, columns=columnas, show="headings", selectmode="browse")
        for columna, titulo, ancho in zip(columnas, ("Usuario", "Rol", "Docente", "Estado", "Fecha de registro"), (130, 110, 190, 90, 165)):
            self.lista.heading(columna, text=titulo)
            self.lista.column(columna, width=ancho, minwidth=70)
        self.lista.grid(row=0, column=0, sticky="nsew")
        barra = ttk.Scrollbar(tabla, orient="vertical", command=self.lista.yview)
        barra.grid(row=0, column=1, sticky="ns")
        self.lista.configure(yscrollcommand=barra.set)
        self.lista.bind("<<TreeviewSelect>>", self._seleccionar)
        self.estado = tk.StringVar(master=self)
        ttk.Label(self, textvariable=self.estado).pack(anchor="w", pady=(8, 0))
        self._cargar_docentes()
        self._mostrar(usuarios)

    def _cargar_docentes(self):
        registros = self.repositorio.cargar().get("docentes", [])
        self.docentes = {f"{d['id']} - {d['nombre']}": d['id'] for d in registros}
        self.combo_docente.configure(values=list(self.docentes))
        if self.docente.get() not in self.docentes:
            self.docente.set("")

    def _cambiar_rol(self, evento=None):
        es_docente = self.rol.get() == "docente"
        self.combo_docente.configure(state="readonly" if es_docente else "disabled")
        if not es_docente:
            self.docente.set("")

    def _mostrar(self, usuarios):
        self.lista.delete(*self.lista.get_children())
        self.filas = {str(u['id']): u for u in usuarios}
        nombres = {valor: texto for texto, valor in self.docentes.items()}
        for identificador, u in self.filas.items():
            self.lista.insert("", "end", iid=identificador, values=(
                u['usuario'], u['rol'], nombres.get(u.get('docente_id'), u.get('docente_id') or "—"),
                "Activo" if u.get('activo', True) else "Inactivo",
                str(u.get('fecha_registro') or "").replace("T", " ")[:19],
            ))
        self.estado.set(f"Usuarios mostrados: {len(usuarios)}")

    def _actualizar(self):
        usuarios = self.gestion.listar_usuarios()
        self._cargar_docentes()
        self._mostrar(usuarios)

        if callable(self.al_actualizar):
            self.al_actualizar()

    def _seleccionado(self):
        seleccion = self.lista.selection()
        if not seleccion:
            raise ValueError("Selecciona un usuario en el listado.")
        return self.filas[seleccion[0]]

    def _seleccionar(self, evento=None):
        if not self.lista.selection():
            return
        u = self._seleccionado()
        self.usuario.set(u['usuario'])
        self.rol.set(u['rol'])
        self.clave.set("")
        self.docente.set(next((texto for texto, id_ in self.docentes.items() if id_ == u.get('docente_id')), ""))
        self._cambiar_rol()

    def _vaciar_formulario(self):
        self.usuario.set("")
        self.clave.set("")
        self.rol.set("administrador")
        self.docente.set("")
        self._cambiar_rol()

    def _ejecutar(self, operacion, mensaje=None, limpiar=False):
        try:
            operacion()
        except PermissionError:
            self.lista.delete(*self.lista.get_children())
            self.filas = {}
            self._vaciar_formulario()
            self.estado.set("Acceso no autorizado")
            messagebox.showerror("Acceso denegado", "No tienes permiso para gestionar usuarios.", parent=self)
            return
        except (ValueError, OSError, RuntimeError) as error:
            # Si la escritura terminó pero falló la auditoría, no repetirla.
            if isinstance(error, RuntimeError) and str(error).startswith("El cambio se guardó correctamente"):
                try:
                    self._actualizar()
                except (ValueError, OSError, RuntimeError):
                    pass
                messagebox.showwarning("Aviso", str(error) + " No repitas la operación automáticamente.", parent=self)
            else:
                messagebox.showerror("Gestión de usuarios", str(error), parent=self)
            return
        finally:
            self.clave.set("")
        if limpiar:
            self._vaciar_formulario()
        if mensaje:
            messagebox.showinfo("Gestión de usuarios", mensaje, parent=self)

    def registrar(self):
        def operacion():
            self.gestion.registrar_usuario(self.usuario.get(), self.clave.get(), self.rol.get(), self.docentes.get(self.docente.get()))
            self._actualizar()
        self._ejecutar(operacion, "Usuario registrado correctamente.", limpiar=True)

    def buscar(self):
        def operacion():
            nombre = self.usuario.get().strip()
            if not nombre:
                raise ValueError("Escribe el nombre del usuario que deseas buscar.")
            u = self.gestion.buscar_usuario(nombre)
            if u is None:
                raise ValueError("No se encontró el usuario.")
            self._cargar_docentes()
            self._mostrar([u])
            self.lista.selection_set(str(u['id']))
            self._seleccionar()
        self._ejecutar(operacion)

    def cambiar_clave(self):
        def operacion():
            u = self._seleccionado()
            self.gestion.cambiar_clave(u['usuario'], self.clave.get())
            self._actualizar()
        self._ejecutar(operacion, "Contraseña actualizada correctamente.", limpiar=True)

    def cambiar_estado(self):
        def operacion():
            u = self._seleccionado()
            activo = not u.get('activo', True)
            if not activo and not messagebox.askyesno("Confirmar", f"¿Desactivar a {u['usuario']}?", parent=self):
                return
            self.gestion.cambiar_estado(u['id'], activo)
            self._actualizar()
            self._vaciar_formulario()
            messagebox.showinfo("Gestión de usuarios", "Estado actualizado correctamente.", parent=self)
        self._ejecutar(operacion)

    def eliminar(self):
        def operacion():
            u = self._seleccionado()
            if not messagebox.askyesno("Confirmar", f"¿Eliminar a {u['usuario']}?", parent=self):
                return
            self.gestion.eliminar_usuario(u['id'])
            self._actualizar()
            self._vaciar_formulario()
            messagebox.showinfo("Gestión de usuarios", "Usuario eliminado correctamente.", parent=self)
        self._ejecutar(operacion)

    def limpiar(self):
        self._vaciar_formulario()
        self._ejecutar(self._actualizar)


def demo():
    """Prueba visual con datos ficticios, sin tocar la carpeta data real."""
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from repositories.json_repository import RepositorioJSON
    from services.usuario_service import UsuarioService
    from services.auditoria_service import AuditoriaService

    with TemporaryDirectory(prefix="gato_usuarios_") as temporal:
        ruta = Path(temporal)
        repositorio = RepositorioJSON(ruta / "data", ruta / "inexistente.json")
        datos = repositorio.cargar()
        datos['docentes'] = [{"id": "DOC-001", "nombre": "Docente de prueba", "identificacion": "1234567890"}]
        datos['materias'] = [{"codigo": "POO-001", "nombre": "Programación Orientada a Objetos"}]
        datos['asignaciones'] = [{"docente_id": "DOC-001", "materia_codigo": "POO-001"}]
        repositorio.guardar(datos)
        admin = UsuarioService(repositorio).registrar_usuario("admin_prueba", "Admin123", "administrador")
        auditoria = AuditoriaService(repositorio.directorio)
        ventana = tk.Tk()
        ventana.title("GATO - Gestión de usuarios (demostración)")
        ventana.geometry("900x500")
        ventana.minsize(780, 400)
        try:
            UsuariosFrame(ventana, repositorio, admin, auditoria).pack(fill="both", expand=True)
            ventana.mainloop()
        finally:
            try:
                ventana.destroy()
            except tk.TclError:
                pass


if __name__ == "__main__":
    demo()
