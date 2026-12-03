"""Validaciones compartidas del consultorio. Cada validador devuelve True o False.

Las consultas leen los JSON de datos/. Si el módulo ya cargó una lista
puede pasarla para validar sobre esos mismos registros.
"""

from datetime import date
import json
from math import isfinite
from pathlib import Path
import re
from unicodedata import normalize


ESPECIALIDADES = (
    "General", "Ortodoncia", "Endodoncia",
    "Periodoncia", "Odontopediatría", "Cirugía",
)
ESTADOS_CITA = ("Pendiente", "Atendida", "Cancelada")
CARPETA_DATOS = Path(__file__).resolve().parents[1] / "datos"


def _registros(lista, archivo):
    if lista is not None:
        return lista
    with (CARPETA_DATOS / archivo).open(encoding="utf-8") as origen:
        return json.load(origen)


def validar_texto_obligatorio(texto):
    """Sirve para el motivo de una cita, el diagnóstico y el tratamiento."""
    return isinstance(texto, str) and bool(texto.strip())


def validar_nombre(nombre):
    return validar_texto_obligatorio(nombre) and all(
        letra.isalpha() or letra == " " for letra in normalize("NFC", nombre)
    )


def validar_ci(ci, pacientes=None, ci_actual=None):
    """Comprueba formato y duplicados. Al editar, ci_actual es el CI original."""
    if not isinstance(ci, str) or not re.fullmatch(r"[0-9]{5,10}", ci):
        return False
    if ci == ci_actual:
        return True
    return all(paciente["ci"] != ci for paciente in _registros(pacientes, "pacientes.json"))


def validar_edad(edad):
    return type(edad) is int and 0 <= edad <= 120


def validar_sexo(sexo):
    return sexo in ("M", "F")


def validar_telefono(telefono):
    if not isinstance(telefono, str):
        return False
    return re.fullmatch(r"[67][0-9]{7}", telefono) is not None


def validar_booleano(valor):
    """Para los campos activo y pagado del modelo JSON."""
    return isinstance(valor, bool)


def validar_especialidad(especialidad):
    return especialidad in ESPECIALIDADES


def validar_matricula(matricula, doctores=None, id_actual=None):
    """Compara sin espacios exteriores ni distinción de mayúsculas."""
    if not validar_texto_obligatorio(matricula):
        return False
    clave = matricula.strip().casefold()
    for doctor in _registros(doctores, "doctores.json"):
        if doctor["id"] != id_actual and doctor["matricula"].strip().casefold() == clave:
            return False
    return True


def validar_horario_doctor(hora_inicio, hora_fin):
    if type(hora_inicio) is not int or type(hora_fin) is not int:
        return False
    return 7 <= hora_inicio < hora_fin <= 21


def paciente_existe(ci, pacientes=None, solo_activos=False):
    """Usar solo_activos=True al agendar y False al consultar el historial."""
    return any(
        paciente["ci"] == ci and (not solo_activos or paciente["activo"] is True)
        for paciente in _registros(pacientes, "pacientes.json")
    )


def doctor_existe(id_doctor, doctores=None, solo_activos=False):
    return type(id_doctor) is int and any(
        doctor["id"] == id_doctor and (not solo_activos or doctor["activo"] is True)
        for doctor in _registros(doctores, "doctores.json")
    )


def validar_fecha_cita(fecha, hoy=None):
    """Acepta hoy o un día posterior, de lunes a sábado, en formato AAAA-MM-DD."""
    if not isinstance(fecha, str):
        return False
    try:
        dia = date.fromisoformat(fecha)
    except ValueError:
        return False
    if hoy is None:
        hoy = date.today()
    return dia.isoformat() == fecha and dia >= hoy and dia.weekday() < 6


def validar_hora_cita(hora, fecha, doctor, citas=None):
    """Para una fecha ya validada. La hora de cierre es el fin del último turno."""
    if doctor["activo"] is not True:
        return False
    if not isinstance(hora, str) or not re.fullmatch(r"[0-9]{2}:(00|30)", hora):
        return False
    inicio, fin = doctor["hora_inicio"], doctor["hora_fin"]
    if not validar_horario_doctor(inicio, fin) or not inicio <= int(hora[:2]) < fin:
        return False
    for cita in _registros(citas, "citas.json"):
        if (
            cita["id_doctor"] == doctor["id"] and cita["fecha"] == fecha
            and cita["hora"] == hora and cita["estado"] != "Cancelada"
        ):
            return False
    return True


def validar_estado_cita(estado):
    return estado in ESTADOS_CITA


def cita_de_paciente(id_cita, ci_paciente, citas=None):
    return type(id_cita) is int and any(
        cita["id"] == id_cita and cita["ci_paciente"] == ci_paciente
        for cita in _registros(citas, "citas.json")
    )


def validar_pieza_dental(pieza):
    if type(pieza) is not int:
        return False
    return 11 <= pieza <= 18 or 21 <= pieza <= 28 or 31 <= pieza <= 38 or 41 <= pieza <= 48


def validar_costo(costo):
    if type(costo) is int:
        return costo > 0
    return type(costo) is float and isfinite(costo) and costo > 0


def validar_opcion_menu(opcion, opciones):
    """Ejemplo: validar_opcion_menu("2", [1, 2, 3])."""
    return any(str(opcion) == str(permitida) for permitida in opciones)


def pedir_dato(mensaje, validar, mensaje_error, convertir=str):
    """Ejemplo: edad = pedir_dato("Edad: ", validar_edad, "Usa 0 a 120.", int)."""
    while True:
        entrada = input(mensaje).strip()
        try:
            dato = convertir(entrada)
        except ValueError:
            print(mensaje_error)
            continue
        if validar(dato):
            return dato
        print(mensaje_error)
