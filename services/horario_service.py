import uuid

from copy import deepcopy
from services.validacion_service import ValidacionService

from modelos import Horario
from services.conflicto_service import ConflictoService


class HorarioService:
    """
    Servicio encargado de gestionar la planificación
    manual de horarios académicos de GATO.
    """

    def __init__(self, repositorio):
        self.repositorio = repositorio

    def listar_horarios(self):
        datos = self.repositorio.cargar()

        return datos.get("horarios", [])

    def buscar_horario(self, horario_id):

        horario_id = str(horario_id).strip().casefold()

        for horario in self.listar_horarios():

            if horario["id"].strip().casefold() == horario_id:
                return horario

        return None

    def generar_id(self):

        return f"HOR-{uuid.uuid4().hex.upper()}"

    def preparar_horario(
        self,
        docente_id,
        materia_codigo,
        curso_codigo,
        aula_codigo,
        dia,
        hora_inicio,
        hora_fin
    ):

        horario = Horario(
            id=self.generar_id(),
            docente_id=docente_id,
            materia_codigo=materia_codigo,
            curso_codigo=curso_codigo,
            aula_codigo=aula_codigo,
            dia=dia,
            hora_inicio=hora_inicio,
            hora_fin=hora_fin
        )

        datos_horario = horario.a_diccionario()

        ConflictoService.validar_horario(datos_horario)

        return datos_horario

    def consultar_por_docente(self, docente_id):

        return [
            horario
            for horario in self.listar_horarios()
            if horario["docente_id"] == docente_id
        ]

    def consultar_por_curso(self, curso_codigo):

        return [
            horario
            for horario in self.listar_horarios()
            if horario["curso_codigo"] == curso_codigo
        ]

    def consultar_por_aula(self, aula_codigo):

        return [
            horario
            for horario in self.listar_horarios()
            if horario["aula_codigo"] == aula_codigo
        ]

    def detectar_conflictos(
        self,
        horario,
        horario_id_excluido=None
    ):

        datos = self.repositorio.cargar()

        return ConflictoService.detectar_conflictos(
            horario,
            datos.get("horarios", []),
            horario_id_excluido=horario_id_excluido
        )

    def validar_planificacion(
        self,
        horario,
        horario_id_excluido=None
    ):

        datos = self.repositorio.cargar()

        configuracion = datos.get("configuracion", {})

        campos_requeridos = {
            "dias",
            "inicio",
            "fin"
        }

        if not campos_requeridos.issubset(configuracion):
            raise ValueError(
                "La configuración institucional está incompleta."
            )

        conflictos = ConflictoService.validar_planificacion(
            nuevo_horario=horario,
            horarios_existentes=datos.get("horarios", []),
            configuracion=configuracion,
            horario_id_excluido=horario_id_excluido
        )

        return conflictos


    def registrar_horario(
        self,
        docente_id,
        materia_codigo,
        curso_codigo,
        aula_codigo,
        dia,
        hora_inicio,
        hora_fin
    ):

        datos = deepcopy(self.repositorio.cargar())

        horario = self.preparar_horario(
            docente_id,
            materia_codigo,
            curso_codigo,
            aula_codigo,
            dia,
            hora_inicio,
            hora_fin
        )

        datos.setdefault("horarios", []).append(horario)

        ValidacionService.validar_datos(datos)

        conflictos = self.validar_planificacion(horario)

        if conflictos:
            raise ValueError(
                "\n".join(
                    conflicto["mensaje"]
                    for conflicto in conflictos
                )
            )

        return datos

    def editar_horario(
        self,
        horario_id,
        docente_id,
        materia_codigo,
        curso_codigo,
        aula_codigo,
        dia,
        hora_inicio,
        hora_fin
    ):

        datos = deepcopy(self.repositorio.cargar())

        for indice, horario in enumerate(datos["horarios"]):

            if horario["id"] == horario_id:

                horario_editado = self.preparar_horario(
                    docente_id,
                    materia_codigo,
                    curso_codigo,
                    aula_codigo,
                    dia,
                    hora_inicio,
                    hora_fin
                )

                horario_editado["id"] = horario_id

                datos["horarios"][indice] = horario_editado

                ValidacionService.validar_datos(datos)

                conflictos = self.validar_planificacion(
                    horario_editado,
                    horario_id_excluido=horario_id
                )

                if conflictos:
                    raise ValueError(
                        "\n".join(
                            conflicto["mensaje"]
                            for conflicto in conflictos
                        )
                    )

                return datos

        raise ValueError("El horario seleccionado no existe.")

    def eliminar_horario(self, horario_id):

        datos = deepcopy(self.repositorio.cargar())

        for indice, horario in enumerate(datos["horarios"]):

            if horario["id"] == horario_id:

                datos["horarios"].pop(indice)

                ValidacionService.validar_datos(datos)

                return datos

        raise ValueError("El horario seleccionado no existe.")        