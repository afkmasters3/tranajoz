"""Lógica principal: crear, listar, completar y eliminar tareas guardadas en JSON."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path


@dataclass
class Tarea:
    id: int
    titulo: str
    completada: bool = False
    creada: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))


class GestorTareas:
    def __init__(self, ruta: str | Path = "tareas.json") -> None:
        self.ruta = Path(ruta)
        self.tareas: list[Tarea] = self._cargar()

    def _cargar(self) -> list[Tarea]:
        if not self.ruta.exists():
            return []
        datos = json.loads(self.ruta.read_text(encoding="utf-8"))
        return [Tarea(**t) for t in datos]

    def _guardar(self) -> None:
        self.ruta.write_text(
            json.dumps([asdict(t) for t in self.tareas], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def agregar(self, titulo: str) -> Tarea:
        titulo = titulo.strip()
        if not titulo:
            raise ValueError("El título no puede estar vacío")
        nuevo_id = max((t.id for t in self.tareas), default=0) + 1
        tarea = Tarea(id=nuevo_id, titulo=titulo)
        self.tareas.append(tarea)
        self._guardar()
        return tarea

    def listar(self, solo_pendientes: bool = False) -> list[Tarea]:
        if solo_pendientes:
            return [t for t in self.tareas if not t.completada]
        return list(self.tareas)

    def _buscar(self, tarea_id: int) -> Tarea:
        for t in self.tareas:
            if t.id == tarea_id:
                return t
        raise KeyError(f"No existe la tarea {tarea_id}")

    def completar(self, tarea_id: int) -> Tarea:
        tarea = self._buscar(tarea_id)
        tarea.completada = True
        self._guardar()
        return tarea

    def eliminar(self, tarea_id: int) -> None:
        self.tareas.remove(self._buscar(tarea_id))
        self._guardar()
