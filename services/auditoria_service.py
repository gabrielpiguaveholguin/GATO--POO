"""Historial local de GATO, separado del repositorio académico."""
import csv
import json
from datetime import datetime
from pathlib import Path
from uuid import uuid4


class AuditoriaService:
    def __init__(self, directorio='data'):
        self.ruta = Path(directorio) / 'auditoria.json'

    def _leer(self):
        if not self.ruta.exists():
            return []
        with self.ruta.open(encoding='utf-8') as archivo:
            datos = json.load(archivo)
        if not isinstance(datos, list) or any(
            not isinstance(r, dict) or not all(
                isinstance(r.get(k), str) for k in
                ('id', 'fecha', 'usuario', 'modulo', 'accion', 'detalle')
            ) for r in datos
        ):
            raise ValueError('Historial inválido; conservar el archivo para revisión.')
        return datos

    def registrar(self, usuario, modulo, accion, detalle=''):
        registros = self._leer()
        registros.append(dict(id=str(uuid4()),
            fecha=datetime.now().astimezone().isoformat(timespec='seconds'),
            usuario=str(usuario), modulo=str(modulo), accion=str(accion),
            detalle=str(detalle)))
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        temporal = self.ruta.with_suffix('.json.tmp')
        with temporal.open('w', encoding='utf-8') as archivo:
            json.dump(registros, archivo, ensure_ascii=False, indent=4)
        temporal.replace(self.ruta)

    def registrar_cambios(self, usuario, antes, despues):
        # No guardar contraseñas, identificaciones ni objetos completos.
        claves = {
            "docentes": "id",
            "cursos": "codigo",
            "materias": "codigo",
            "aulas": "codigo",
            "horarios": "id"
        }
        for modulo, clave in claves.items():
            viejo = antes.get(modulo, [])
            nuevo = despues.get(modulo, [])
            if viejo == nuevo:
                continue
            # Si faltan IDs o no son únicos, registrar cambio general.
            a = {r.get(clave): r for r in viejo}
            b = {r.get(clave): r for r in nuevo}
            if None in a or None in b or len(a) != len(viejo) or len(b) != len(nuevo):
                self.registrar(usuario, modulo, 'Cambio', 'Colección actualizada')
                continue
            for k in sorted(a.keys() | b.keys(), key=str):
                accion = ('Registro' if k not in a else 'Eliminación' if k not in b
                          else 'Modificación' if a[k] != b[k] else None)
                if accion:
                    self.registrar(usuario, modulo, accion, str(k))
        for modulo in ("asignaciones", "configuracion"):
            if antes.get(modulo) != despues.get(modulo):
                self.registrar(usuario, modulo, 'Cambio', 'Colección actualizada')

    def consultar(self, usuario_actual, fecha='', usuario='', modulo='', accion=''):
        if usuario_actual.get('rol') != 'administrador':
            raise PermissionError('Solo administradores pueden consultar el historial.')
        filtros = dict(usuario=usuario, modulo=modulo, accion=accion)
        return [r for r in reversed(self._leer())
                if r['fecha'].startswith(fecha.strip()) and all(
                    v.strip().casefold() in r[k].casefold() for k, v in filtros.items())]

    def exportar(self, usuario_actual, ruta, **filtros):
        registros = self.consultar(usuario_actual, **filtros)
        campos = ['fecha', 'usuario', 'modulo', 'accion', 'detalle']
        with open(ruta, 'w', encoding='utf-8-sig', newline='') as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow(campos)
            for r in registros:
                # Evitar fórmulas al abrir el CSV en Excel.
                escritor.writerow(["'" + r[k] if r[k].lstrip().startswith(
                    ('=', '+', '-', '@')) else r[k] for k in campos])
