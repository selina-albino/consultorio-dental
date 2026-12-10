"""
Clases base que comparten Pacientes, Citas e Historial.

- Entidad: clase abstracta. Todo registro del sistema (Paciente, Cita, Tratamiento)
  debe saber validarse y convertirse en diccionario.
- GestorJSON: clase genérica. Lee y guarda en un archivo JSON una lista de objetos
  de cualquier tipo T que sea una Entidad.
"""

import json
from abc import ABC, abstractmethod
from typing import Generic, TypeVar


class Entidad(ABC):
    """Clase abstracta: no se pueden crear objetos Entidad, solo de sus hijas."""

    @abstractmethod
    def validar(self):
        """Cada hija la implementa con sus propias reglas."""

    def to_dict(self):
        """Por defecto devuelve los atributos del objeto. Una hija puede redefinirlo."""
        return dict(vars(self))


T = TypeVar("T", bound=Entidad)   # T = cualquier clase hija de Entidad


class GestorJSON(Generic[T]):
    """Administra una lista de objetos de tipo T guardada en un archivo JSON."""

    def __init__(self, archivo, clase):
        self._archivo = archivo   # atributos protegidos: solo los usa el gestor
        self._clase = clase
        self.registros: list[T] = []
        self.recargar()

    def recargar(self):
        """Vuelve a leer el archivo y crea un objeto de la clase T por cada registro."""
        self.registros = []
        if self._archivo.exists():
            with open(self._archivo, encoding="utf-8") as f:
                for datos in json.load(f):
                    self.registros.append(self._clase(**datos))

    def guardar(self):
        # Polimorfismo: cada objeto usa su propio to_dict()
        with open(self._archivo, "w", encoding="utf-8") as f:
            json.dump([r.to_dict() for r in self.registros], f, ensure_ascii=False, indent=2)

    def siguiente_id(self):
        return max((r.id for r in self.registros), default=0) + 1
