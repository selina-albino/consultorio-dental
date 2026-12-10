from collections import Counter
from datetime import date
from decimal import Decimal
import tkinter as tk
from tkinter import messagebox, ttk

from citas import GestorCitas
from historial import HistorialClinico


def generar_reporte(fecha):
    agenda = GestorCitas()
    historial = HistorialClinico()
    lineas = [f"Citas del día · {fecha}", ""]
    citas = sorted((c for c in agenda.citas if c.fecha == fecha), key=lambda c: c.hora)
    for cita in citas:
        lineas.append(f"{cita.hora}   {agenda.nombre_paciente(cita.ci_paciente)}   |   "
                      f"{agenda.nombre_doctor(cita.id_doctor)}   |   {cita.estado}")
    if not citas:
        lineas.append("Sin citas registradas para hoy.")

    ingresos = sum((Decimal(str(t.costo)) for t in historial.tratamientos if t.pagado is True),
                   Decimal("0"))
    lineas.extend(["", f"Ingresos cobrados · total histórico: Bs {ingresos:.2f}", ""])
    atendidos = Counter(c.ci_paciente for c in agenda.citas if c.estado == "Atendida")
    lineas.append(f"Pacientes atendidos · total histórico: {len(atendidos)}")
    for ci in sorted(atendidos, key=agenda.nombre_paciente):
        lineas.append(f"{agenda.nombre_paciente(ci)}   |   CI {ci}   |   Atenciones: {atendidos[ci]}")
    return "\n".join(lineas)


class VentanaReportes(tk.Toplevel):
    def __init__(self, padre):
        super().__init__(padre)
        self.title("Reportes del consultorio")
        tk.Label(self, text="Reportes del consultorio", bg="#1F6F8B", fg="white",
                 font=("Arial", 16, "bold"), pady=10).pack(fill="x")
        marco = ttk.Frame(self, padding=12)
        marco.pack(fill="both", expand=True)
        self.salida = tk.Text(marco, width=84, height=20, wrap="word", state="disabled")
        barra = ttk.Scrollbar(marco, command=self.salida.yview)
        self.salida.configure(yscrollcommand=barra.set)
        barra.pack(side="right", fill="y")
        self.salida.pack(fill="both", expand=True)
        ttk.Button(self, text="Actualizar reportes", command=self.actualizar).pack(pady=8)
        self.actualizar()

    def actualizar(self):
        try:
            texto = generar_reporte(date.today().isoformat())
        except (OSError, ValueError) as error:
            messagebox.showerror("No se pudo generar el reporte", str(error), parent=self)
            return
        self.salida.configure(state="normal")
        self.salida.delete("1.0", "end")
        self.salida.insert("1.0", texto)
        self.salida.configure(state="disabled")


def abrir_reportes(padre):
    return VentanaReportes(padre)
