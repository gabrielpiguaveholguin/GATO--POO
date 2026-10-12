from abc import ABC, abstractmethod

class Persona(ABC):

    def __init__(self, nombre, id):
        self.nombre = nombre
        self.id = id

    @abstractmethod
    def mostrar_informacion(self):
        pass

class Docente(Persona):

    def __init__(self, nombre, id, area):
        super().__init__(nombre, id)
        self.area = area
        self.cursos = []

    def agregar_curso(self, curso):
        if curso not in self.cursos:
            self.cursos.append(curso)

    def consultar_horario(self):
        print(f"\nHorarios del docente: {self.nombre}")

        for curso in self.cursos:
            for horario in curso.horarios:
                print(f"{curso.paralelo}: {horario.dia}, "
                      f"{horario.franja}")

    def mostrar_informacion(self):
        print("\n DOCENTE ")
        print(f"Nombre: {self.nombre}")
        print(f"ID: {self.id}")
        print(f"Área: {self.area}")

class Estudiante(Persona):

    def __init__(self, nombre, id, carrera):
        super().__init__(nombre, id)
        self.carrera = carrera
        self.cursos = []

    def inscribir_curso(self, curso):
        if curso not in self.cursos:
            self.cursos.append(curso)

    def consultar_horario(self):
        print(f"\nHorarios del estudiante: {self.nombre}")

        for curso in self.cursos:
            for horario in curso.horarios:
                print(f"{curso.paralelo}: {horario.dia}, "
                      f"{horario.franja}")

    def mostrar_informacion(self):
        print("\n ESTUDIANTE ")
        print(f"Nombre: {self.nombre}")
        print(f"ID: {self.id}")
        print(f"Carrera: {self.carrera}")

class Institucion:

    def __init__(self, nombre, direccion):
        self.nombre = nombre
        self.direccion = direccion
        self.departamentos = []

    def agregar_area(self, departamento):
        self.departamentos.append(departamento)

    def mostrar_info(self):
        print("\n INSTITUCIÓN ")
        print(f"Nombre: {self.nombre}")
        print(f"Dirección: {self.direccion}")

        print("\nDepartamentos:")

        for departamento in self.departamentos:
            print(f"- {departamento.nombre}")

class Departamento:

    def __init__(self, nombre, codigo):
        self.nombre = nombre
        self.codigo = codigo
        self.cursos = []

    def agregar_curso(self, curso):
        if curso not in self.cursos:
            self.cursos.append(curso)

    def listar_cursos(self):
        print(f"\nCursos del departamento: {self.nombre}")

        if not self.cursos:
            print("No hay cursos registrados.")
            return

        for curso in self.cursos:
            print(f"- {curso.paralelo} | {curso.codigo_curso}")

class Curso:

    def __init__(self, paralelo, codigo_curso, duracion):
        self.paralelo = paralelo
        self.codigo_curso = codigo_curso
        self.duracion = duracion

        self.materias = []
        self.docentes = []
        self.estudiantes = []
        self.horarios = []

    def agregar_materia(self, materia):
        if materia not in self.materias:
            self.materias.append(materia)

    def asignar_profesor(self, docente):
        if docente not in self.docentes:
            self.docentes.append(docente)

        docente.agregar_curso(self)

    def inscribir_estudiante(self, estudiante):
        if estudiante not in self.estudiantes:
            self.estudiantes.append(estudiante)

        estudiante.inscribir_curso(self)

    def asignar_horario(self, horario):
        if horario not in self.horarios:
            self.horarios.append(horario)

    def mostrar_informacion(self):
        print("\n CURSO ")
        print(f"Paralelo: {self.paralelo}")
        print(f"Código: {self.codigo_curso}")
        print(f"Duración: {self.duracion}")

        print("\nMaterias:")

        if self.materias:
            for materia in self.materias:
                print(f"- {materia.nombre}")
        else:
            print("No hay materias registradas.")

        print("\nDocentes:")

        if self.docentes:
            for docente in self.docentes:
                print(f"- {docente.nombre}")
        else:
            print("No hay docentes asignados.")

        print("\nEstudiantes:")

        if self.estudiantes:
            for estudiante in self.estudiantes:
                print(f"- {estudiante.nombre}")
        else:
            print("No hay estudiantes inscritos.")

        print("\nHorarios:")

        if self.horarios:
            for horario in self.horarios:
                print(f"- {horario.dia}: {horario.franja}")
        else:
            print("No hay horarios asignados.")

class Materia:

    def __init__(self, nombre, codigo_materia, creditos):
        self.nombre = nombre
        self.codigo_materia = codigo_materia
        self.creditos = creditos

    def mostrar_informacion(self):
        print("\n MATERIA ")
        print(f"Nombre: {self.nombre}")
        print(f"Código: {self.codigo_materia}")
        print(f"Créditos: {self.creditos}")

class Horario:

    def __init__(self, dia, franja):
        self.dia = dia
        self.franja = franja
        self.aulas = []

    def asignar_curso(self, curso):
        curso.asignar_horario(self)

        print(
            f"Horario asignado al curso "
            f"{curso.paralelo} correctamente."
        )

    def mostrar_horario(self):
        print("\n HORARIO ")
        print(f"Día: {self.dia}")
        print(f"Franja: {self.franja}")

class Aula:

    def __init__(self, numero, capacidad):
        self.numero = numero
        self.capacidad = capacidad
        self.horarios = []

    def reservar_aula(self, horario):

        if horario.aulas:
            print("Este horario ya tiene un aula asignada.")
            return False

        if horario in self.horarios:
            print("Esta aula ya está asociada a ese horario.")
            return False

        self.horarios.append(horario)
        horario.aulas.append(self)

        print(f"Aula {self.numero} reservada correctamente.")
        return True

    def mostrar_disponibilidad(self):
        print(f"\n AULA {self.numero} ")
        print(f"Capacidad: {self.capacidad}")

        if not self.horarios:
            print("Estado: Disponible")
        else:
            print("Estado: Reservada")

def solicitar_entero(mensaje, minimo=1):

    while True:
        try:
            numero = int(input(mensaje))

            if numero < minimo:
                print(f"Ingrese un número igual o mayor que {minimo}.")
                continue

            return numero

        except ValueError:
            print("Error: debe ingresar un número entero.")


def seleccionar_curso(cursos):

    if not cursos:
        print("Primero debe registrar un curso.")
        return None

    print("\n CURSOS REGISTRADOS ")

    for i, curso in enumerate(cursos, start=1):
        print(
            f"{i}. Paralelo: {curso.paralelo} | "
            f"Código: {curso.codigo_curso}"
        )

    opcion = solicitar_entero("Seleccione el curso: ")

    if opcion > len(cursos):
        print("El curso seleccionado no existe.")
        return None

    return cursos[opcion - 1]

def main():

    print(" SISTEMA DE GESTIÓN INSTITUCIONAL")

    nombre = input("Nombre de la institución: ")
    direccion = input("Dirección de la institución: ")

    institucion = Institucion(nombre, direccion)

    print("\n DEPARTAMENTO PRINCIPAL ")

    nombre_departamento = input("Nombre del departamento: ")
    codigo_departamento = input("Código del departamento: ")

    departamento = Departamento(
        nombre_departamento,
        codigo_departamento
    )

    institucion.agregar_area(departamento)

    cursos = []
    materias = []
    docentes = []
    estudiantes = []
    horarios = []
    aulas = []

    while True:

        print("MENÚ")
        print("1. Registrar curso")
        print("2. Registrar materia")
        print("3. Registrar docente")
        print("4. Registrar estudiante")
        print("5. Registrar horario")
        print("6. Registrar aula")
        print("7. Mostrar información")
        print("8. Salir")

        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":

            print("\n REGISTRO DE CURSO ")

            paralelo = input("Paralelo: ")
            codigo = input("Código del curso: ")
            duracion = input("Duración: ")

            curso = Curso(paralelo, codigo, duracion)

            cursos.append(curso)
            departamento.agregar_curso(curso)

            print("Curso registrado correctamente.")

        elif opcion == "2":

            curso = seleccionar_curso(cursos)

            if curso is None:
                continue

            print("\n REGISTRO DE MATERIA ")

            nombre_materia = input("Nombre de la materia: ")
            codigo = input("Código de la materia: ")
            creditos = solicitar_entero("Número de créditos: ")

            materia = Materia(
                nombre_materia,
                codigo,
                creditos
            )

            materias.append(materia)
            curso.agregar_materia(materia)

            print("Materia registrada y asociada al curso.")

        elif opcion == "3":

            curso = seleccionar_curso(cursos)

            if curso is None:
                continue

            print("\n REGISTRO DE DOCENTE ")

            nombre_docente = input("Nombre del docente: ")
            id_docente = input("ID del docente: ")
            area = input("Área del docente: ")

            docente = Docente(
                nombre_docente,
                id_docente,
                area)

            docentes.append(docente)
            curso.asignar_profesor(docente)

            print("Docente registrado y asignado al curso.")

        elif opcion == "4":

            curso = seleccionar_curso(cursos)

            if curso is None:
                continue

            print("\n REGISTRO DE ESTUDIANTE ")

            nombre_estudiante = input("Nombre del estudiante: ")
            id_estudiante = input("ID del estudiante: ")
            carrera = input("Carrera del estudiante: ")

            estudiante = Estudiante(
                nombre_estudiante,
                id_estudiante,
                carrera)

            estudiantes.append(estudiante)
            curso.inscribir_estudiante(estudiante)

            print("Estudiante registrado e inscrito en el curso.")

        elif opcion == "5":

            curso = seleccionar_curso(cursos)

            if curso is None:
                continue

            print("\n REGISTRO DE HORARIO ")

            dia = input("Día de clases: ")
            franja = input("Franja horaria: ")

            horario = Horario(dia, franja)

            horarios.append(horario)

            horario.asignar_curso(curso)

        elif opcion == "6":

            if not horarios:
                print("Primero debe registrar un horario.")
                continue

            print("\n HORARIOS REGISTRADOS ")

            for i, horario in enumerate(horarios, start=1):
                print(
                    f"{i}. {horario.dia} | "
                    f"{horario.franja}"
                )

            opcion_horario = solicitar_entero(
                "Seleccione el horario: "
            )

            if opcion_horario > len(horarios):
                print("El horario seleccionado no existe.")
                continue

            horario = horarios[opcion_horario - 1]

            print("\n REGISTRO DE AULA ")

            numero = input("Número del aula: ")
            capacidad = solicitar_entero("Capacidad del aula: ")

            aula = Aula(numero, capacidad)

            if aula.reservar_aula(horario):
                aulas.append(aula)

        elif opcion == "7":

            institucion.mostrar_info()
            departamento.listar_cursos()

            print("\n TODAS LAS MATERIAS ")

            if materias:
                for materia in materias:
                    materia.mostrar_informacion()
            else:
                print("No hay materias registradas.")

            print("\n TODOS LOS DOCENTES ")

            if docentes:
                for docente in docentes:
                    docente.mostrar_informacion()
            else:
                print("No hay docentes registrados.")

            print("\n TODOS LOS ESTUDIANTES ")

            if estudiantes:
                for estudiante in estudiantes:
                    estudiante.mostrar_informacion()
            else:
                print("No hay estudiantes registrados.")

            print("\n TODOS LOS CURSOS ")

            if cursos:
                for curso in cursos:
                    curso.mostrar_informacion()
            else:
                print("No hay cursos registrados.")

            print("\n TODOS LOS HORARIOS ")

            if horarios:
                for horario in horarios:
                    horario.mostrar_horario()
            else:
                print("No hay horarios registrados.")

            print("\n TODAS LAS AULAS ")

            if aulas:
                for aula in aulas:
                    aula.mostrar_disponibilidad()
            else:
                print("No hay aulas registradas.")

        elif opcion == "8":

            print("\nGracias por utilizar el sistema.")
            break

        else:
            print("Opción no válida. Intente nuevamente.")

if __name__ == "__main__":
    main()