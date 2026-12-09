from services.catalogo_academico_service import CatalogoAcademicoService
from services.conflicto_service import ConflictoService
from services.configuracion_service import ConfiguracionService

class ValidacionService:
    """
    Servicio encargado de comprobar la integridad
    y consistencia de los datos académicos de GATO.
    """

    @staticmethod
    def _obtener_texto(valor):
        """
        Convierte un valor a texto de forma segura.
        """

        if valor is None:
            return ""

        return str(valor).strip()

    @staticmethod
    def validar_datos(datos):

        if not isinstance(datos, dict):
            raise ValueError(
                "Los datos deben tener formato de diccionario."
            )

        entidades = [
            "docentes",
            "cursos",
            "materias",
            "asignaciones",
            "aulas",
            "horarios",
        ]

        for entidad in entidades:

            if entidad not in datos:
                raise ValueError(
                    f"Falta la sección {entidad}."
                )

            if not isinstance(datos[entidad], list):
                raise ValueError(
                    f"La sección {entidad} debe ser una lista."
                )

        configuracion = datos.get("configuracion", {})

        if not isinstance(configuracion, dict):
            raise ValueError(
                "La configuración institucional debe ser un diccionario."
            )

        if "horarios" in configuracion:
            ConfiguracionService.validar(configuracion["horarios"])

        ValidacionService._validar_docentes(datos)

        ValidacionService._validar_cursos(datos)

        ValidacionService._validar_materias(datos)
        CatalogoAcademicoService.validar(datos)

        ValidacionService._validar_asignaciones(datos)

        ValidacionService._validar_aulas(datos)

        ValidacionService._validar_horarios(datos)

        return True

    @staticmethod
    def _validar_docentes(datos):

        identificaciones = set()
        identificadores = set()

        for docente in datos["docentes"]:

            if not isinstance(docente, dict):
                raise ValueError(
                    "Existe un registro de docente incorrecto."
                )

            docente_id = docente.get("id")

            nombre = ValidacionService._obtener_texto(
                docente.get("nombre")
            )

            identificacion = ValidacionService._obtener_texto(
                docente.get("identificacion")
            )

            if not isinstance(docente_id, str) or not docente_id.strip():
                raise ValueError(
                    "El docente debe tener un identificador."
                )

            if docente_id in identificadores:
                raise ValueError(
                    f"El identificador {docente_id} está duplicado."
                )

            if not nombre:
                raise ValueError(
                    "El nombre del docente no puede estar vacío."
                )

            if len(identificacion) < 3:
                raise ValueError(
                    f"La identificación del docente {nombre} no es válida."
                )

            identificacion_normalizada = identificacion.casefold()

            if identificacion_normalizada in identificaciones:
                raise ValueError(
                    f"La identificación {identificacion} ya pertenece a otro docente."
                )

            identificaciones.add(
                identificacion_normalizada
            )

            identificadores.add(docente_id)


    @staticmethod
    def _validar_cursos(datos):

        codigos = set()

        for curso in datos["cursos"]:

            if not isinstance(curso, dict):
                raise ValueError(
                    "Existe un registro de curso incorrecto."
                )

            codigo = ValidacionService._obtener_texto(
                curso.get("codigo")
            )

            nivel = ValidacionService._obtener_texto(
                curso.get("nivel")
            )

            paralelo = ValidacionService._obtener_texto(
                curso.get("paralelo")
            )

            cantidad = curso.get("cantidad_estudiantes")

            if not codigo:
                raise ValueError(
                    "El código del curso no puede estar vacío."
                )

            if not nivel:
                raise ValueError(
                    f"El curso {codigo} no tiene un nivel asignado."
                )

            if not paralelo:
                raise ValueError(
                    f"El curso {codigo} no tiene un paralelo asignado."
                )

            if cantidad is not None:

                if type(cantidad) is not int or cantidad <= 0:

                    raise ValueError(
                        f"La cantidad de estudiantes del curso "
                        f"{codigo} debe ser un entero mayor que cero."
                    )

            codigo_normalizado = codigo.casefold()

            if codigo_normalizado in codigos:
                raise ValueError(
                    f"El código de curso {codigo} ya existe."
                )

            codigos.add(codigo_normalizado)

    @staticmethod
    def _validar_materias(datos):

        codigos = set()

        for materia in datos["materias"]:

            if not isinstance(materia, dict):
                raise ValueError(
                    "Existe un registro de materia incorrecto."
                )

            codigo = ValidacionService._obtener_texto(
                materia.get("codigo")
            )

            nombre = ValidacionService._obtener_texto(
                materia.get("nombre")
            )

            if not codigo:
                raise ValueError(
                    "El código de la materia no puede estar vacío."
                )

            if not nombre:
                raise ValueError(
                    "El nombre de la materia no puede estar vacío."
                )

            codigo_normalizado = codigo.casefold()

            if codigo_normalizado in codigos:
                raise ValueError(
                    f"El código de materia {codigo} ya existe."
                )

            codigos.add(codigo_normalizado)

    @staticmethod
    def _validar_aulas(datos):
        codigos = set()
        for aula in datos["aulas"]:
            if not isinstance(aula, dict):
                raise ValueError("Registro de aula incorrecto.")
            codigo = ValidacionService._obtener_texto(
                aula.get("codigo"))
            nombre = ValidacionService._obtener_texto(
                aula.get("nombre"))
            capacidad = aula.get("capacidad")
            tipo = aula.get("tipo")
            if not codigo or not nombre:
                raise ValueError("Código y nombre obligatorios.")
            if type(capacidad) is not int or capacidad <= 0:
                raise ValueError("Capacidad: entero mayor que cero.")
            if tipo not in {"Normal", "Laboratorio"}:
                raise ValueError("Tipo de aula no válido.")
            if codigo.casefold() in codigos:
                raise ValueError(f"Código duplicado: {codigo}")
            codigos.add(codigo.casefold())

    @staticmethod
    def _validar_asignaciones(datos):

        docentes_ids = {
            docente["id"]
            for docente in datos["docentes"]
            if docente.get("id")
        }

        materias_codigos = {
            materia["codigo"]
            for materia in datos["materias"]
        }

        asignaciones_registradas = set()

        for asignacion in datos["asignaciones"]:

            if not isinstance(asignacion, dict):

                raise ValueError(
                    "Existe un registro de asignación incorrecto."
                )

            docente_id = asignacion.get("docente_id")

            materia_codigo = asignacion.get("materia_codigo")

            if not isinstance(docente_id, str) or not docente_id.strip():

                raise ValueError(
                    "La asignación no tiene un identificador de docente válido."
                )

            if not isinstance(materia_codigo, str) or not materia_codigo.strip():

                raise ValueError(
                    "La asignación no tiene un código de materia válido."
                )

            if docente_id not in docentes_ids:

                raise ValueError(
                    f"El docente {docente_id} no existe."
                )

            if materia_codigo not in materias_codigos:

                raise ValueError(
                    f"La materia {materia_codigo} no existe."
                )

            relacion = (
                docente_id,
                materia_codigo
            )

            if relacion in asignaciones_registradas:

                raise ValueError(
                    f"La asignación {docente_id} - "
                    f"{materia_codigo} está duplicada."
                )

            asignaciones_registradas.add(relacion)

        # Obtener los docentes que tienen materias asignadas.
        docentes_con_asignaciones = {
            docente_id
            for docente_id, materia_codigo
            in asignaciones_registradas
        }

        # Comprobar que todos los docentes tengan materias.
        for docente in datos["docentes"]:

            if docente["id"] not in docentes_con_asignaciones:

                raise ValueError(
                    f"El docente {docente['nombre']} "
                    "debe tener al menos una materia asignada."
                )

    @staticmethod
    def _validar_horarios(datos):

        horarios = datos.get("horarios", [])

        if not isinstance(horarios, list):
            raise ValueError(
                "La sección horarios debe ser una lista."
            )

        identificadores = set()

        docentes_ids = {
            docente["id"]
            for docente in datos["docentes"]
        }

        materias_codigos = {
            materia["codigo"]
            for materia in datos["materias"]
        }

        cursos_por_codigo = {
            curso["codigo"]: curso
            for curso in datos["cursos"]
        }

        aulas_por_codigo = {
            aula["codigo"]: aula
            for aula in datos["aulas"]
        }

        cursos_codigos = set(cursos_por_codigo)

        aulas_codigos = set(aulas_por_codigo)

        asignaciones = {
            (
                asignacion["docente_id"],
                asignacion["materia_codigo"]
            )
            for asignacion in datos["asignaciones"]
        }

        for horario in horarios:

            ConflictoService.validar_horario(horario)

            horario_id = horario["id"].strip().casefold()

            if horario_id in identificadores:
                raise ValueError(
                    f"El horario {horario['id']} está duplicado."
                )

            identificadores.add(horario_id)

            docente_id = horario["docente_id"]
            materia_codigo = horario["materia_codigo"]
            curso_codigo = horario["curso_codigo"]
            aula_codigo = horario["aula_codigo"]

            if docente_id not in docentes_ids:
                raise ValueError(
                    f"El docente {docente_id} no existe."
                )

            if materia_codigo not in materias_codigos:
                raise ValueError(
                    f"La materia {materia_codigo} no existe."
                )

            if curso_codigo not in cursos_codigos:
                raise ValueError(
                    f"El curso {curso_codigo} no existe."
                )

            if aula_codigo not in aulas_codigos:
                raise ValueError(
                    f"El aula {aula_codigo} no existe."
                )

            if (docente_id, materia_codigo) not in asignaciones:
                raise ValueError(
                    f"El docente {docente_id} no tiene "
                    f"asignada la materia {materia_codigo}."
                )

            curso = cursos_por_codigo[curso_codigo]

            aula = aulas_por_codigo[aula_codigo]

            cantidad = curso.get("cantidad_estudiantes")

            if cantidad is not None:

                conflictos = ConflictoService.validar_capacidad(
                    aula,
                    cantidad
                )

                if conflictos:

                    raise ValueError(
                        f"El horario {horario['id']} no cumple "
                        f"con la capacidad del aula {aula_codigo}. "
                        f"{conflictos[0]['mensaje']}"
                    )