import json
from pathlib import Path
from copy import deepcopy

from services.configuracion_service import ConfiguracionService
from services.usuario_service import UsuarioService


class InicializacionService:

    ARCHIVO_CONFIGURACION = (
        Path(__file__).resolve().parent.parent
        / "data_inicial"
        / "configuracion.json"
    )

    def __init__(self, repositorio):
        self.repositorio = repositorio

    def inicializar(self):
        instalacion_nueva = (
            not self.repositorio.archivo_antiguo.exists()
            and not any(
                (self.repositorio.directorio / archivo).exists()
                for archivo in self.repositorio.ARCHIVOS.values()
            )
        )

        datos = self.repositorio.cargar()
        configuracion = datos["configuracion"]


        if "ultimo_id_docente" not in configuracion:
            identificadores = []

            for docente in datos["docentes"]:
                identificador = docente.get("id", "")

                if identificador.startswith("DOC-"):
                    numero = identificador[4:]

                    if numero.isdigit():
                        identificadores.append(int(numero))

            configuracion["ultimo_id_docente"] = max(
                identificadores,
                default=0
            )

            self.repositorio.guardar(datos)


        if (
            "horarios" not in configuracion
            and not {"dias", "inicio", "fin"}.intersection(configuracion)
        ):
            with self.ARCHIVO_CONFIGURACION.open(
                "r", encoding="utf-8"
            ) as archivo:
                inicial = json.load(archivo)

            ConfiguracionService.validar(inicial["horarios"])

            for clave, valor in inicial.items():
                configuracion.setdefault(
                    clave, deepcopy(valor)
                )

            self.repositorio.guardar(datos)

        servicio = UsuarioService(self.repositorio)

        if instalacion_nueva and not servicio.obtener_usuarios():
            servicio.registrar_usuario(
                usuario="admin",
                clave="admin123",
                rol="administrador"
            )
