from copy import deepcopy
from modelos import Persona

from services.validacion_service import ValidacionService


class DocenteService:
    """
    Servicio encargado de gestionar las operaciones
    relacionadas con los docentes.
    """

    @staticmethod
    def generar_id(datos):

        configuracion = datos.get("configuracion", {})

        ultimo_id = configuracion.get(
            "ultimo_id_docente", 0
        )

        if type(ultimo_id) is not int or ultimo_id < 0:

            raise ValueError(
                "El contador de docentes no es válido."
            )

        numeros = [ultimo_id]

        for docente in datos.get("docentes", []):

            identificador = docente.get("id", "")

            if not isinstance(identificador, str):
                continue

            if identificador.startswith("DOC-"):

                numero = identificador[4:]

                if numero.isdigit():

                    numeros.append(int(numero))

        siguiente = max(numeros) + 1

        return f"DOC-{siguiente:03d}"

 
    @staticmethod
    def registrar_docente(
        datos,
        nombre,
        identificacion,
        materias
    ):

        nombre = nombre.strip()

        if not isinstance(identificacion, str):
            raise ValueError("La cedula debe ser un texto de 10 digitos.")

        identificacion = identificacion.strip()

        if not nombre:

            raise ValueError(
                "El nombre del docente es obligatorio."
            )

        if not Persona.ident_valida(identificacion):

            raise ValueError(
                "La cédula ecuatoriana no es válida."
            )

        if not isinstance(materias, list) or not materias:

            raise ValueError(
                "Debe seleccionar al menos una materia."
            )

        nuevos_datos = deepcopy(datos)

        docente_id = DocenteService.generar_id(
            nuevos_datos

        )
        nuevos_datos.setdefault(
            "configuracion", {}
        )["ultimo_id_docente"] = int(docente_id[4:])


        nuevo_docente = {
            "id": docente_id,
            "nombre": nombre,
            "identificacion": identificacion
        }

        nuevos_datos["docentes"].append(
            nuevo_docente
        )

        for codigo in materias:

            nuevos_datos["asignaciones"].append({
                "docente_id": docente_id,
                "materia_codigo": codigo
            })

        ValidacionService.validar_datos(
            nuevos_datos
        )

        return nuevos_datos

    @staticmethod
    def listar_docentes(datos):

        return deepcopy(
            datos.get("docentes", [])
        )

    @staticmethod
    def buscar_docente(datos, docente_id):

        for docente in datos.get("docentes", []):

            if docente.get("id") == docente_id:

                return deepcopy(docente)

        return None

    @staticmethod
    def obtener_materias(datos, docente_id):

        return [
            asignacion["materia_codigo"]
            for asignacion in datos.get("asignaciones", [])
            if asignacion["docente_id"] == docente_id
        ]
    