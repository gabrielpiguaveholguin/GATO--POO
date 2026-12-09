from copy import deepcopy


class CatalogoAcademicoService:

    @staticmethod
    def _texto(valor):
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError("Todos los campos son obligatorios.")
        return valor.strip()

    @staticmethod
    def facultades(datos):
        return datos.get("configuracion", {}).get("facultades", [])

    @classmethod
    def carreras(cls, datos, facultad):
        for registro in cls.facultades(datos):
            if registro["nombre"] == facultad:
                return registro["carreras"]
        return []

    @classmethod
    def registrar_facultad(cls, datos, nombre):
        nombre = cls._texto(nombre)
        nuevos = deepcopy(datos)

        facultades = nuevos.setdefault(
            "configuracion", {}
        ).setdefault("facultades", [])

        if any(
            f["nombre"].casefold() == nombre.casefold()
            for f in facultades
        ):
            raise ValueError("La facultad ya existe.")

        facultades.append({
            "nombre": nombre,
            "carreras": []
        })

        return nuevos

    @classmethod
    def registrar_carrera(cls, datos, facultad, carrera):
        facultad = cls._texto(facultad)
        carrera = cls._texto(carrera)
        nuevos = deepcopy(datos)

        for registro in cls.facultades(nuevos):
            if registro["nombre"] == facultad:

                if any(
                    c.casefold() == carrera.casefold()
                    for c in registro["carreras"]
                ):
                    raise ValueError("La carrera ya existe.")

                registro["carreras"].append(carrera)
                return nuevos

        raise ValueError("La facultad no existe.")

    @classmethod
    def registrar_materia(
        cls, datos, codigo, nombre, facultad, carrera
    ):
        codigo = cls._texto(codigo)
        nombre = cls._texto(nombre)
        facultad = cls._texto(facultad)
        carrera = cls._texto(carrera)

        if carrera not in cls.carreras(datos, facultad):
            raise ValueError(
                "La carrera no pertenece a la facultad."
            )

        nuevos = deepcopy(datos)

        if any(
            m["codigo"].casefold() == codigo.casefold()
            for m in nuevos["materias"]
        ):
            raise ValueError("El codigo de materia ya existe.")

        nuevos["materias"].append({
            "codigo": codigo,
            "nombre": nombre,
            "facultad": facultad,
            "carrera": carrera
        })

        return nuevos

    @classmethod
    def clasificar_materia(
        cls, datos, codigo, facultad, carrera
    ):
        if carrera not in cls.carreras(datos, facultad):
            raise ValueError(
                "La carrera no pertenece a la facultad."
            )

        nuevos = deepcopy(datos)

        for materia in nuevos["materias"]:
            if materia["codigo"] == codigo:
                materia["facultad"] = facultad
                materia["carrera"] = carrera
                return nuevos

        raise ValueError("La materia no existe.")

    @classmethod
    def eliminar_materia(cls, datos, codigo):
        codigo = cls._texto(codigo)
        nuevos = deepcopy(datos)

        materia = next(
            (m for m in nuevos["materias"] if m["codigo"] == codigo),
            None
        )

        if materia is None:
            raise ValueError("La materia no existe.")

        if any(a.get("materia_codigo") == codigo
               for a in nuevos.get("asignaciones", [])):
            raise ValueError("La materia esta asignada a un docente.")

        if any(h.get("materia_codigo") == codigo
               for h in nuevos.get("horarios", [])):
            raise ValueError("La materia tiene horarios registrados.")

        nuevos["materias"].remove(materia)
        return nuevos

    @staticmethod
    def filtrar_materias(datos, facultad="", carrera=""):
        return [
            materia
            for materia in datos["materias"]
            if (
                not facultad
                or materia.get("facultad") == facultad
            )
            and (
                not carrera
                or materia.get("carrera") == carrera
            )
        ]

    @classmethod
    def validar(cls, datos):
        facultades = cls.facultades(datos)

        if not isinstance(facultades, list):
            raise ValueError("Catalogo de facultades incorrecto.")

        nombres = set()
        relaciones = set()

        for facultad in facultades:
            if not isinstance(facultad, dict):
                raise ValueError("Facultad incorrecta.")

            nombre = cls._texto(facultad.get("nombre"))

            if nombre.casefold() in nombres:
                raise ValueError("Facultad duplicada.")

            nombres.add(nombre.casefold())

            carreras = facultad.get("carreras")

            if not isinstance(carreras, list):
                raise ValueError("Lista de carreras incorrecta.")

            registradas = set()

            for carrera in carreras:
                carrera = cls._texto(carrera)

                if carrera.casefold() in registradas:
                    raise ValueError("Carrera duplicada.")

                registradas.add(carrera.casefold())
                relaciones.add((nombre, carrera))

        for materia in datos["materias"]:
            if "facultad" not in materia and "carrera" not in materia:
                continue

            facultad = cls._texto(materia.get("facultad"))
            carrera = cls._texto(materia.get("carrera"))

            if (facultad, carrera) not in relaciones:
                raise ValueError(
                    "La materia tiene una clasificacion incorrecta."
                )

        return True
