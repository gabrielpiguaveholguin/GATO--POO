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
            "aulas",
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

        ValidacionService._validar_docentes(datos)

        ValidacionService._validar_cursos(datos)

        ValidacionService._validar_materias(datos)

        ValidacionService._validar_aulas(datos)
        return True


    @staticmethod
    def _validar_docentes(datos):

        identificaciones = set()

        for docente in datos["docentes"]:

            if not isinstance(docente, dict):
                raise ValueError(
                    "Existe un registro de docente incorrecto."
                )

            nombre = ValidacionService._obtener_texto(
                docente.get("nombre")
            )

            identificacion = ValidacionService._obtener_texto(
                docente.get("identificacion")
            )

            materia = ValidacionService._obtener_texto(
                docente.get("materia")
            )

            if not nombre:
                raise ValueError(
                    "El nombre del docente no puede estar vacío."
                )

            if len(identificacion) < 3:
                raise ValueError(
                    f"La identificación del docente {nombre} no es válida."
                )

            if not materia:
                raise ValueError(
                    f"El campo materia del docente {nombre} está vacío."
                )

            identificacion_normalizada = identificacion.casefold()

            if identificacion_normalizada in identificaciones:
                raise ValueError(
                    f"La identificación {identificacion} ya pertenece a otro docente."
                )

            identificaciones.add(
                identificacion_normalizada
            )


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