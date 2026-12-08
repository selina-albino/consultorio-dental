"""
Módulo Historial clínico
Registrar tratamientos por paciente (pieza dental, diagnóstico, costo) y ver su historial.
Un tratamiento cuelga de una cita: al registrarlo, la cita pasa a "Atendida".
"""

import json
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from pathlib import Path

import validaciones as v
from citas import GestorCitas

ARCHIVO = Path(__file__).resolve().parent.parent / "datos" / "tratamientos.json"
COLOR_TITULO = "#1F6F8B"  


class Tratamiento:
    """Un tratamiento del historial. Si algún dato es inválido, el objeto no se crea."""

    def __init__(self, id, ci_paciente, id_doctor, id_cita, pieza_dental, diagnostico,
                 tratamiento, costo, pagado=False, observaciones="", fecha=None):
        self.id = id
        self.ci_paciente = ci_paciente
        self.id_doctor = id_doctor
        self.id_cita = id_cita
        self.fecha = fecha or date.today().isoformat()
        self.pieza_dental = int(pieza_dental) if str(pieza_dental).strip().isdigit() else 0
        self.diagnostico = str(diagnostico).strip()
        self.tratamiento = str(tratamiento).strip()
        try:
            self.costo = float(str(costo).replace(",", "."))
        except ValueError:
            self.costo = 0.0
        self.pagado = pagado
        self.observaciones = str(observaciones).strip()
        self.validar()

    def validar(self):
        """Usa las funciones de validaciones.py"""
        if not v.validar_pieza_dental(self.pieza_dental):
            raise ValueError("Pieza dental: 11-18, 21-28, 31-38 o 41-48.")
        if not v.validar_texto_obligatorio(self.diagnostico):
            raise ValueError("El diagnóstico no puede estar vacío.")
        if not v.validar_texto_obligatorio(self.tratamiento):
            raise ValueError("El tratamiento no puede estar vacío.")
        if not v.validar_costo(self.costo):
            raise ValueError("El costo debe ser un número mayor a 0.")

    def to_dict(self):
        return dict(vars(self))


class HistorialClinico:
    """Administra la lista de tratamientos y el archivo JSON."""

    def __init__(self):
        self.tratamientos = []
        if ARCHIVO.exists():
            with open(ARCHIVO, encoding="utf-8") as f:
                for datos in json.load(f):
                    self.tratamientos.append(Tratamiento(**datos))

    def guardar(self):
        with open(ARCHIVO, "w", encoding="utf-8") as f:
            json.dump([t.to_dict() for t in self.tratamientos], f, ensure_ascii=False, indent=2)

    def de_paciente(self, ci):
        return [t for t in self.tratamientos if t.ci_paciente == ci]

    def registrar(self, ci, id_cita, pieza, diagnostico, tratamiento, costo, pagado, observaciones):
        citas = GestorCitas()                      # módulo de Selina, recién leído del archivo
        cita = citas.buscar(id_cita)
        if cita is None or cita.ci_paciente != ci or cita.estado == "Cancelada":
            raise ValueError("Seleccione una cita válida del paciente.")

        nuevo_id = max([t.id for t in self.tratamientos], default=0) + 1
        nuevo = Tratamiento(nuevo_id, ci, cita.id_doctor, cita.id, pieza,
                            diagnostico, tratamiento, costo, pagado, observaciones)
        citas.marcar_atendida(cita.id)             # la cita pasa a "Atendida"
        self.tratamientos.append(nuevo)
        self.guardar()
        return nuevo

    def marcar_pagado(self, id_tratamiento):
        for t in self.tratamientos:
            if t.id == id_tratamiento:
                t.pagado = True
                self.guardar()


class VentanaHistorial(tk.Toplevel):
    """Ventana del módulo"""

    COLUMNAS = [("id", "N°", 40), ("fecha", "Fecha", 85), ("pieza", "Pieza", 50),
                ("diagnostico", "Diagnóstico", 140), ("tratamiento", "Tratamiento", 130),
                ("doctor", "Doctor", 150), ("costo", "Costo (Bs)", 80), ("pagado", "Pagado", 60)]

    def __init__(self, padre):
        super().__init__(padre)
        self.title("Historial clínico")
        self.historial = HistorialClinico()
        self.citas = GestorCitas()
        self.ci = None

        tk.Label(self, text="Historial Clínico", bg=COLOR_TITULO, fg="white",
                 font=("Arial", 16, "bold"), pady=8).pack(fill="x")
        cuerpo = tk.Frame(self, padx=10, pady=10)
        cuerpo.pack(fill="both", expand=True)

        self.crear_formulario(cuerpo)
        self.crear_tabla(cuerpo)

    # ---------- Construcción de la ventana ----------

    def crear_formulario(self, cuerpo):
        form = tk.LabelFrame(cuerpo, text="Registrar tratamiento", padx=10, pady=10)
        form.pack(side="left", fill="y")

        tk.Label(form, text="CI del paciente:").grid(row=0, column=0, sticky="w", pady=3)
        self.entrada_ci = tk.Entry(form, width=15)
        self.entrada_ci.grid(row=0, column=1, sticky="w")
        tk.Button(form, text="Buscar", command=self.buscar_paciente).grid(row=0, column=2, padx=5)
        self.etiqueta_paciente = tk.Label(form, text="", fg="#B03A2E", wraplength=300, justify="left")
        self.etiqueta_paciente.grid(row=1, column=0, columnspan=3, sticky="w")

        tk.Label(form, text="Cita:").grid(row=2, column=0, sticky="w", pady=3)
        self.combo_cita = ttk.Combobox(form, width=40, state="readonly")
        self.combo_cita.grid(row=2, column=1, columnspan=2, sticky="w")

        self.entradas = {}
        campos = [("pieza", "Pieza dental (FDI):"), ("diagnostico", "Diagnóstico:"),
                  ("tratamiento", "Tratamiento:"), ("costo", "Costo (Bs):"),
                  ("observaciones", "Observaciones:")]
        for fila, (campo, texto) in enumerate(campos, start=3):
            tk.Label(form, text=texto).grid(row=fila, column=0, sticky="w", pady=3)
            self.entradas[campo] = tk.Entry(form, width=40)
            self.entradas[campo].grid(row=fila, column=1, columnspan=2, sticky="w")
        self.pagado = tk.BooleanVar()
        tk.Checkbutton(form, text="Pagado", variable=self.pagado).grid(row=8, column=1, sticky="w")

        botones = tk.Frame(form, pady=10)
        botones.grid(row=9, column=0, columnspan=3)
        tk.Button(botones, text="Registrar tratamiento", width=18, command=self.registrar).pack(side="left", padx=3)
        tk.Button(botones, text="Limpiar", width=10, command=self.limpiar).pack(side="left", padx=3)

        tk.Label(form, text="Busque al paciente por CI y elija\nla cita en la que se hizo el tratamiento.",
                 fg="#555", justify="left").grid(row=10, column=0, columnspan=3, sticky="w")

    def crear_tabla(self, cuerpo):
        derecha = tk.Frame(cuerpo, padx=10)
        derecha.pack(side="left", fill="both", expand=True)

        self.tabla = ttk.Treeview(derecha, columns=[c for c, t, a in self.COLUMNAS],
                                  show="headings", height=16)
        for campo, texto, ancho in self.COLUMNAS:
            self.tabla.heading(campo, text=texto)
            self.tabla.column(campo, width=ancho, anchor="center")
        self.tabla.pack(fill="both", expand=True)

        abajo = tk.Frame(derecha, pady=5)
        abajo.pack(fill="x")
        tk.Button(abajo, text="Marcar como pagado", command=self.marcar_pagado).pack(side="left")
        self.etiqueta_total = tk.Label(abajo, text="")
        self.etiqueta_total.pack(side="right")

    # ---------- Tabla ----------

    def mostrar(self):
        self.tabla.delete(*self.tabla.get_children())
        tratamientos = self.historial.de_paciente(self.ci)
        total = 0
        pendiente = 0
        for t in tratamientos:
            self.tabla.insert("", "end", values=(t.id, t.fecha, t.pieza_dental, t.diagnostico,
                                                 t.tratamiento, self.citas.nombre_doctor(t.id_doctor),
                                                 f"{t.costo:.2f}", "Sí" if t.pagado else "No"))
            total += t.costo
            if not t.pagado:
                pendiente += t.costo
        self.etiqueta_total.config(text=f"Tratamientos: {len(tratamientos)}   Total: Bs {total:.2f}"
                                        f"   Pendiente: Bs {pendiente:.2f}")

    # ---------- Acciones ----------

    def buscar_paciente(self):
        self.citas = GestorCitas()    # se vuelve a leer, por si se agendó una cita en otra ventana
        paciente = self.citas.pacientes.buscar(self.entrada_ci.get())
        if paciente is None:
            messagebox.showwarning("Buscar", "No existe un paciente con ese CI.", parent=self)
            return
        self.ci = paciente.ci
        self.etiqueta_paciente.config(text=f"{paciente.nombre_completo()}  |  Alergias: {paciente.alergias}")
        # Citas no canceladas, como "id - fecha hora - doctor (estado)"
        self.combo_cita["values"] = [
            f"{c.id} - {c.fecha} {c.hora} - {self.citas.nombre_doctor(c.id_doctor)} ({c.estado})"
            for c in self.citas.citas_de_paciente(self.ci) if c.estado != "Cancelada"]
        self.combo_cita.set("")
        self.mostrar()

    def registrar(self):
        if self.ci is None or self.combo_cita.get() == "":
            messagebox.showerror("Error", "Busque un paciente y elija una cita.", parent=self)
            return
        id_cita = int(self.combo_cita.get().split(" - ")[0])
        e = self.entradas
        try:
            self.historial.registrar(self.ci, id_cita, e["pieza"].get(), e["diagnostico"].get(),
                                     e["tratamiento"].get(), e["costo"].get(),
                                     self.pagado.get(), e["observaciones"].get())
        except ValueError as error:
            messagebox.showerror("Error", str(error), parent=self)
            return
        messagebox.showinfo("Listo", "Tratamiento registrado. La cita quedó Atendida.", parent=self)
        for entrada in e.values():
            entrada.delete(0, "end")
        self.pagado.set(False)
        self.buscar_paciente()        # actualiza la lista de citas y la tabla

    def marcar_pagado(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning("Pagar", "Seleccione un tratamiento de la tabla.", parent=self)
            return
        id_tratamiento = int(self.tabla.item(seleccion[0], "values")[0])
        self.historial.marcar_pagado(id_tratamiento)
        self.mostrar()

    def limpiar(self):
        for entrada in [self.entrada_ci] + list(self.entradas.values()):
            entrada.delete(0, "end")
        self.pagado.set(False)
        self.combo_cita.set("")
        self.combo_cita["values"] = []
        self.etiqueta_paciente.config(text="")
        self.ci = None
        self.tabla.delete(*self.tabla.get_children())
        self.etiqueta_total.config(text="")


def abrir_historial(padre=None):
    """Se llama desde main.py: abrir_historial(ventana_principal)."""
    if padre:
        return VentanaHistorial(padre)
    raiz = tk.Tk()           # para probar este módulo solo: python historial.py
    raiz.withdraw()
    VentanaHistorial(raiz).protocol("WM_DELETE_WINDOW", raiz.destroy)
    raiz.mainloop()


if __name__ == "__main__":
    abrir_historial()
