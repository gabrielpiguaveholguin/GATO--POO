import json
import re
import shutil
from pathlib import Path


def migrar_docentes():

    ruta = Path("data/docentes.json")
    respaldo = Path("data/docentes_antes_ids.bak")

    if not ruta.exists():
        print("No se encontró el archivo de docentes.")
        return

    if not respaldo.exists():
        shutil.copy2(ruta, respaldo)

    with ruta.open("r", encoding="utf-8") as archivo:
        docentes = json.load(archivo)

    if not isinstance(docentes, list):
        print("El archivo de docentes tiene un formato incorrecto.")
        return

    identificadores = set()
    mayor_numero = 0

    for docente in docentes:

        if not isinstance(docente, dict):
            print("Se encontró un registro incorrecto.")
            return

        identificador = docente.get("id")

        if identificador:
            if identificador in identificadores:
                print("Existen identificadores duplicados.")
                return

            identificadores.add(identificador)

            coincidencia = re.fullmatch(
                r"DOC-(\d+)",
                str(identificador)
            )

            if coincidencia:
                mayor_numero = max(
                    mayor_numero,
                    int(coincidencia.group(1))
                )

    for docente in docentes:

        if not docente.get("id"):

            mayor_numero += 1

            docente["id"] = f"DOC-{mayor_numero:03d}"

            print(
                f"Identificador asignado: "
                f"{docente['nombre']} -> {docente['id']}"
            )

    temporal = ruta.with_suffix(".tmp")

    with temporal.open("w", encoding="utf-8") as archivo:
        json.dump(
            docentes,
            archivo,
            ensure_ascii=False,
            indent=4
        )

    temporal.replace(ruta)

    print("\nMigración completada correctamente.")
    print("Total de docentes:", len(docentes))


if __name__ == "__main__":
    migrar_docentes()