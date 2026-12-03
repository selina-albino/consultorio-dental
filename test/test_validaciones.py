
from datetime import date
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from src import validaciones as v


class PruebasValidaciones(unittest.TestCase):
    def test_ci_formato(self):
        for ci in ("01234", "1234567890"):
            self.assertTrue(v.validar_ci(ci, []))
        for ci in ("1234", "12345678901", "1234A", 12345):
            self.assertFalse(v.validar_ci(ci, []))

    def test_ci_al_registrar_y_editar(self):
        pacientes = [{"ci": "01234", "activo": True}, {"ci": "54321", "activo": False}]
        self.assertFalse(v.validar_ci("01234", pacientes))
        self.assertFalse(v.validar_ci("54321", pacientes))
        self.assertTrue(v.validar_ci("01234", pacientes, ci_actual="01234"))
        self.assertFalse(v.validar_ci("54321", pacientes, ci_actual="01234"))

    def test_nombres_y_textos(self):
        self.assertTrue(v.validar_nombre("María Peña"))
        self.assertFalse(v.validar_nombre("Ana2"))
        self.assertFalse(v.validar_nombre("   "))
        self.assertTrue(v.validar_texto_obligatorio("Control pieza 36"))
        self.assertFalse(v.validar_texto_obligatorio("  "))

    def test_edad_sexo_y_telefono(self):
        for edad in (0, 120):
            self.assertTrue(v.validar_edad(edad))
        for edad in (-1, 121, 25.5, True):
            self.assertFalse(v.validar_edad(edad))
        self.assertTrue(v.validar_sexo("F"))
        self.assertTrue(v.validar_sexo("M"))
        self.assertFalse(v.validar_sexo(""))
        self.assertTrue(v.validar_telefono("61234567"))
        self.assertTrue(v.validar_telefono("71234567"))
        for telefono in ("51234567", "7123456", "712345678", "7123456A", 71234567):
            self.assertFalse(v.validar_telefono(telefono))

    def test_doctor_matricula_y_especialidad(self):
        doctores = [{"id": 1, "matricula": "MP-1234"}]
        self.assertTrue(v.validar_matricula("ABC", doctores))
        self.assertFalse(v.validar_matricula(" ", doctores))
        self.assertFalse(v.validar_matricula(" mp-1234 ", doctores))
        self.assertTrue(v.validar_matricula("MP-1234", doctores, id_actual=1))
        self.assertTrue(v.validar_especialidad("Cirugía"))
        self.assertFalse(v.validar_especialidad("Cardiología"))

    def test_horario_atencion(self):
        self.assertTrue(v.validar_horario_doctor(7, 21))
        self.assertTrue(v.validar_horario_doctor(20, 21))
        for inicio, fin in ((6, 16), (8, 8), (15, 14), (8, 22), (8.5, 16)):
            self.assertFalse(v.validar_horario_doctor(inicio, fin))

    def test_fecha_de_cita(self):
        hoy = date(2026, 12, 3)  # Jueves de referencia para que la prueba sea repetible.
        for fecha in ("2026-12-03", "2026-12-05", "2026-12-07", "2028-02-29"):
            self.assertTrue(v.validar_fecha_cita(fecha, hoy), fecha)
        for fecha in ("2026-12-02", "2026-12-06", "2027-02-29", "20261205", "05/12/2026"):
            self.assertFalse(v.validar_fecha_cita(fecha, hoy), fecha)

    def test_turnos_y_cierre(self):
        doctor = {"id": 1, "hora_inicio": 8, "hora_fin": 16, "activo": True}
        fecha = "2026-12-10"
        for hora in ("08:00", "15:30"):
            self.assertTrue(v.validar_hora_cita(hora, fecha, doctor, []))
        for hora in ("07:30", "16:00", "08:15", "8:00", "08:60"):
            self.assertFalse(v.validar_hora_cita(hora, fecha, doctor, []))
        doctor["activo"] = False
        self.assertFalse(v.validar_hora_cita("09:00", fecha, doctor, []))

    def test_cruces_y_cancelaciones(self):
        doctor = {"id": 1, "hora_inicio": 8, "hora_fin": 16, "activo": True}
        cita = {"id_doctor": 1, "fecha": "2026-12-10", "hora": "09:30", "estado": "Pendiente"}
        for estado in ("Pendiente", "Atendida"):
            cita["estado"] = estado
            self.assertFalse(v.validar_hora_cita("09:30", "2026-12-10", doctor, [cita]))
        self.assertTrue(v.validar_hora_cita("09:30", "2026-12-11", doctor, [cita]))
        self.assertTrue(v.validar_hora_cita("10:00", "2026-12-10", doctor, [cita]))
        otro_doctor = dict(doctor, id=2)
        self.assertTrue(v.validar_hora_cita("09:30", "2026-12-10", otro_doctor, [cita]))
        cita["estado"] = "Cancelada"
        self.assertTrue(v.validar_hora_cita("09:30", "2026-12-10", doctor, [cita]))

    def test_referencias_para_cita_e_historial(self):
        pacientes = [{"ci": "12345", "activo": False}]
        doctores = [{"id": 1, "activo": False}]
        citas = [{"id": 7, "ci_paciente": "12345"}]
        self.assertTrue(v.paciente_existe("12345", pacientes))
        self.assertFalse(v.paciente_existe("12345", pacientes, solo_activos=True))
        self.assertTrue(v.doctor_existe(1, doctores))
        self.assertFalse(v.doctor_existe(1, doctores, solo_activos=True))
        self.assertFalse(v.doctor_existe(2, doctores))
        self.assertTrue(v.cita_de_paciente(7, "12345", citas))
        self.assertFalse(v.cita_de_paciente(7, "54321", citas))
        self.assertFalse(v.cita_de_paciente(8, "12345", citas))

    def test_piezas_y_costo(self):
        for pieza in (11, 18, 21, 28, 31, 38, 41, 48):
            self.assertTrue(v.validar_pieza_dental(pieza))
        for pieza in (10, 19, 20, 29, 30, 39, 40, 49, 36.5):
            self.assertFalse(v.validar_pieza_dental(pieza))
        for costo in (1, 0.50, 350.00):
            self.assertTrue(v.validar_costo(costo))
        for costo in (0, -5, True, float("nan"), float("inf")):
            self.assertFalse(v.validar_costo(costo))

    def test_opciones_estados_y_booleanos(self):
        self.assertTrue(v.validar_opcion_menu("2", [1, 2, 3]))
        self.assertFalse(v.validar_opcion_menu("4", [1, 2, 3]))
        for estado in ("Pendiente", "Atendida", "Cancelada"):
            self.assertTrue(v.validar_estado_cita(estado))
        self.assertFalse(v.validar_estado_cita("Reservada"))
        for valor in (True, False):
            self.assertTrue(v.validar_booleano(valor))
        for valor in ("false", 0, 1):
            self.assertFalse(v.validar_booleano(valor))

    def test_consola_reintenta_y_devuelve_un_entero(self):
        with patch("builtins.input", side_effect=["dos", "121", "25"]), patch("builtins.print") as salida:
            edad = v.pedir_dato("Edad: ", v.validar_edad, "Ingresa un entero de 0 a 120.", int)
        self.assertEqual(edad, 25)
        self.assertEqual(salida.call_count, 2)


class PruebasDatosRepositorio(unittest.TestCase):
    @staticmethod
    def leer(archivo):
        ruta = Path(__file__).resolve().parents[1] / "datos" / archivo
        return json.loads(ruta.read_text(encoding="utf-8"))

    def test_pacientes_y_doctores_registrados(self):
        for paciente in self.leer("pacientes.json"):
            ci = paciente["ci"]
            with self.subTest(ci=ci):
                self.assertTrue(v.paciente_existe(ci))
                self.assertFalse(v.validar_ci(ci))
                self.assertTrue(v.validar_ci(ci, ci_actual=ci))
                self.assertEqual(v.paciente_existe(ci, solo_activos=True), paciente["activo"])
        for doctor in self.leer("doctores.json"):
            with self.subTest(doctor=doctor["id"]):
                self.assertTrue(v.doctor_existe(doctor["id"]))
                self.assertFalse(v.validar_matricula(doctor["matricula"]))
                self.assertTrue(v.validar_matricula(doctor["matricula"], id_actual=doctor["id"]))

    def test_citas_y_horarios_ocupados(self):
        doctores = {d["id"]: d for d in self.leer("doctores.json")}
        for cita in self.leer("citas.json"):
            with self.subTest(cita=cita["id"]):
                self.assertTrue(v.paciente_existe(cita["ci_paciente"]))
                doctor = doctores[cita["id_doctor"]]
                self.assertTrue(v.cita_de_paciente(cita["id"], cita["ci_paciente"]))
                self.assertTrue(v.validar_estado_cita(cita["estado"]))
                if cita["estado"] != "Cancelada":
                    self.assertFalse(v.validar_hora_cita(cita["hora"], cita["fecha"], doctor))

    def test_tratamientos_del_historial(self):
        for registro in self.leer("tratamientos.json"):
            with self.subTest(tratamiento=registro["id"]):
                self.assertTrue(v.paciente_existe(registro["ci_paciente"]))
                self.assertTrue(v.doctor_existe(registro["id_doctor"]))
                self.assertTrue(v.cita_de_paciente(registro["id_cita"], registro["ci_paciente"]))
                self.assertTrue(v.validar_costo(registro["costo"]))
                self.assertTrue(v.validar_pieza_dental(registro["pieza_dental"]))
                self.assertTrue(v.validar_booleano(registro["pagado"]))
