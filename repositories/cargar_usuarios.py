def cargar_usuarios(self):

    datos = self.cargar()

    return datos.get("usuarios", [])


def guardar_usuarios(self, usuarios):

    datos = self.cargar()

    datos["usuarios"] = usuarios

    self.guardar(datos)