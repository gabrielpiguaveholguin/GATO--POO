# Guía de exposición — rúbrica de POO

## Unidad 1

- Abstracción: `Persona`, `Guardable`, `Autenticable`, `RepositorioAcademico` y los contratos nuevos de creación y estrategia. Mostrar el diagrama `uml.svg`.
- Clases y objetos: `Curso`, `Aula`, `Materia`, `Docente`, `Horario`. Un horario relaciona entidades mediante identificadores; no afirmar que las contiene por composición.
- Encapsulamiento: `Aula._capacidad` y `Curso._cantidad_estudiantes` son atributos internos por convención de Python. Las propiedades validan sus setters. `None` conserva cursos antiguos sin cantidad; no permite planificarlos.
- Constructores y métodos: `__init__`, `describir`, `a_diccionario`.
- Sobrecarga: `Aula.admite` utiliza `singledispatchmethod` con implementaciones para `int` y `Curso`. Python no ofrece sobrecarga tradicional por firma como Java. Ejemplo: `aula.admite(35)` y `aula.admite(curso)`. El servicio de conflictos usa la variante entera.

## Unidad 2

- Herencia: `Docente(Persona)` redefine `describir`. `RepositorioJSON(RepositorioAcademico)` implementa `cargar` y `guardar`.
- Polimorfismo: el creador y la estrategia se pueden sustituir por otras implementaciones que respeten el contrato. `Archivo` y `ArchivoMemoria` implementan `Guardable` (ejemplos del modelo).
- Inyección de dependencias: `HorarioService` recibe repositorio y creador; `PlanificacionAutomaticaService` recibe repositorio y estrategia.
- Programación visual: Tkinter, eventos, combobox, vista previa y confirmación.

## Unidad 3

| Principio | Evidencia concreta | Alcance |
|---|---|---|
| SRP | `ConflictoService` valida; repositorio persiste; UI presenta | Separación en núcleo; App aún coordina múltiples tareas |
| OCP | `EstrategiaPlanificacion` permite nuevas políticas sin modificar el algoritmo | Registrar nueva opción en fachada para mostrarla |
| LSP | `PrimeraDisponibilidad` y `DistribucionEquilibrada` devuelven un orden de los mismos días | Pruebas de estrategias y creador; no prueba formal de todas las clases |
| ISP | Contratos pequeños `RepositorioAcademico`, `CreadorHorario`, `EstrategiaPlanificacion` | Otros servicios necesitan operaciones específicas de usuarios y archivos |
| DIP | Servicios de horarios reciben repositorio abstracto y colaboradores sustituibles | No implica que toda la aplicación sea independiente de JSON |

### Patrones

- Creacional — Factory Method: `CreadorHorario.construir` delega en el método abstracto `crear`; `CreadorHorarioAcademico` fabrica `Horario`. `HorarioService.preparar_horario` usa este creador tanto en planificación manual como automática.
- Estructural — Facade: `PlanificacionFacade` ofrece consultar, generar y confirmar, coordina permisos, estrategia, servicio y callback de guardado. La ventana automática usa esta fachada.
- Comportamiento — Strategy: `EstrategiaPlanificacion.ordenar_dias`; primera disponibilidad conserva el orden institucional, equilibrada prioriza días menos ocupados por el curso. La selección cambia el algoritmo de exploración sin duplicar validaciones.

## Demostración

Crear un curso de 35 estudiantes y aula de 40. Generar tres sesiones de 60 minutos con estrategia equilibrada; verificar días distintos si existen espacios. Confirmar, consultar listado e historial. Intentar un curso de 45 estudiantes con esa aula y comprobar que no se pueda guardar. Mostrar el código de las propiedades, fábrica, fachada y estrategia. Ejecutar `python -m unittest discover -s tests -q`.

La rúbrica visible detalla 5 de 10 puntos. Esta guía cubre los criterios técnicos visibles; no garantiza una calificación ni sustituye los requisitos del tema o la parte restante de la rúbrica.
