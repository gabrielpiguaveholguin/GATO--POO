# GATO — Gestión Académica de Tiempos y Organización

Aplicación de escritorio en Python y Tkinter para gestionar docentes, materias, cursos, aulas, usuarios y horarios académicos. Almacena los datos en JSON y registra cambios mediante auditoría.

## Instalación y ejecución

Requiere Python 3.12 o posterior con Tkinter. No necesita paquetes externos de Python. En Linux puede ser necesario instalar el paquete Tk de la distribución.

Desde la raíz del repositorio:

```powershell
python -m tkinter
python -m unittest discover -s tests -q
python main.py
```

Si es una instalación nueva sin administrador, ejecutar `python crear_administrador.py` una sola vez. El script crea o restablece la cuenta `admin` con clave inicial `admin123`; cambiarla inmediatamente desde Usuarios. No ejecutar el script sobre una instalación existente sin intención de restablecer esa cuenta.

## Uso

1. Iniciar sesión como administrador. Registrar materias, docentes con sus asignaciones, cursos con cantidad de estudiantes y aulas con capacidad.
2. La planificación requiere configuración institucional con `dias`, `inicio`, `fin` y opcionalmente `recesos` (cada receso tiene `inicio` y `fin`). El módulo gráfico de configuración institucional no está presente en el ZIP base; debe integrarse con el trabajo del equipo. No sobrescribir `ultimo_id_docente`.
3. En Horarios, registrar manualmente o abrir Generar automáticamente. Agregar solicitudes indicando docente/materia, curso, sesiones y minutos. Elegir estrategia, generar vista previa y confirmar solo si todas las sesiones fueron asignadas.
4. El docente consulta su horario y materias asignadas. El administrador gestiona usuarios y consulta auditoría.
5. En Respaldos, elegir una carpeta fuera del proyecto, crear o validar una copia. Restaurar reemplaza los datos y cierra la aplicación; reiniciar después. No usar otros procesos simultáneamente.

## Arquitectura y rúbrica POO

- `modelos.py`: entidades, abstracción, herencia, propiedades y despacho por tipos.
- `repositories/`: contrato `RepositorioAcademico` y almacenamiento `RepositorioJSON`.
- `services/`: lógica académica, autenticación, conflictos, planificación, auditoría y respaldo.
- `ui.py`, `horarios_ui.py`, `planificacion_automatica_ui.py`: presentación Tkinter.
- `tests/`: pruebas automatizadas.

Consultar [guía de exposición](docs/EXPOSICION.md) y [diagrama UML](docs/uml.svg). El diagrama representa el núcleo académico y los patrones, no todas las clases de la aplicación.

## Límites conocidos

La generación es heurística: no garantiza encontrar una solución óptima ni una solución existente en todos los casos. La estrategia equilibrada prioriza días con menos sesiones del curso. No hay disponibilidad individual del docente más allá de ocupación y jornada institucional. Los archivos JSON no ofrecen transacciones multiarchivo ni control de concurrencia entre procesos. Los modelos de autenticación antiguos de `modelos.py` son ejemplos históricos; el inicio de sesión real utiliza `AutenticacionService` con hash PBKDF2. No publicar `data/`, respaldos ni credenciales.
