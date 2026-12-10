import json
from pathlib import Path
from tempfile import NamedTemporaryFile
import tkinter as tk
from tkinter import messagebox, ttk

import validaciones as v

ARCHIVO = Path(__file__).resolve().parents[1] / "datos" / "doctores.json"


def leer_doctores():
    with ARCHIVO.open(encoding="utf-8") as archivo:
        return json.load(archivo)


def registrar(nombres, apellidos, especialidad, matricula, telefono, inicio, fin):
    doctores = leer_doctores()
    if not v.validar_nombre(nombres) or not v.validar_nombre(apellidos):
        raise ValueError("Escribe los nombres y apellidos usando letras y espacios.")
    if not v.validar_especialidad(especialidad):
        raise ValueError("Selecciona una especialidad.")
    if not v.validar_matricula(matricula, doctores):
        raise ValueError("La matrícula es obligatoria y debe ser única.")
    if not v.validar_telefono(telefono):
        raise ValueError("El teléfono debe tener 8 dígitos y comenzar con 6 o 7.")
    if not v.validar_horario_doctor(inicio, fin):
        raise ValueError("La atención debe comenzar entre 7 y 20 y terminar después, hasta las 21.")

    doctor = dict(id=max((d["id"] for d in doctores), default=0) + 1,
                  nombres=nombres.strip(), apellidos=apellidos.strip(), especialidad=especialidad,
                  matricula=matricula.strip(), telefono=telefono, hora_inicio=inicio,
                  hora_fin=fin, activo=True)
    doctores.append(doctor)
    
    with NamedTemporaryFile(dir=ARCHIVO.parent, delete=False, mode="w", encoding="utf-8") as salida:
        temporal = Path(salida.name)
    try:
        with temporal.open("w", encoding="utf-8") as salida:
            json.dump(doctores, salida, indent=2, ensure_ascii=False)
            salida.write("\n")
        temporal.replace(ARCHIVO)
    finally:
        temporal.unlink(missing_ok=True)
    return doctor


class VentanaDoctores(tk.Toplevel):
    def __init__(self, padre):
        super().__init__(padre)
        self.title("Doctores")
        tk.Label(self, text="Registro de odontólogos", bg="#1F6F8B", fg="white",
                 font=("Arial", 16, "bold"), pady=10).pack(fill="x")
        formulario = ttk.Frame(self, padding=12)
        formulario.pack(fill="x")
        self.campos = {}
        opciones = {"Especialidad": v.ESPECIALIDADES, "Inicio": range(7, 21), "Fin": range(8, 22)}
        for fila, campo in enumerate(("Nombres", "Apellidos", "Especialidad", "Matrícula",
                                      "Teléfono", "Inicio", "Fin")):
            ttk.Label(formulario, text=campo).grid(row=fila, column=0, sticky="w", pady=2)
            if campo in opciones:
                entrada = ttk.Combobox(formulario, values=list(opciones[campo]), state="readonly")
                entrada.current(0)
            else:
                entrada = ttk.Entry(formulario)
            entrada.grid(row=fila, column=1, sticky="ew", padx=8)
            self.campos[campo] = entrada
        ttk.Button(formulario, text="Registrar", command=self.guardar).grid(row=7, column=1, pady=6)
        columnas = ("Nombre completo", "Especialidad", "Matrícula", "Teléfono", "Horario", "Estado")
        self.tabla = ttk.Treeview(self, columns=columnas, show="headings", height=8)
        for columna, ancho in zip(columnas, (200, 125, 100, 95, 115, 70)):
            self.tabla.heading(columna, text=columna)
            self.tabla.column(columna, width=ancho)
        self.tabla.pack(fill="both", expand=True, padx=12, pady=5)
        ttk.Button(self, text="Actualizar lista", command=self.actualizar).pack(pady=6)
        self.actualizar()

    def actualizar(self):
        try:
            doctores = leer_doctores()
        except (OSError, ValueError) as error:
            messagebox.showerror("No se pudo leer la lista", str(error), parent=self)
            return
        self.tabla.delete(*self.tabla.get_children())
        for d in doctores:
            self.tabla.insert("", "end", values=(f"{d['nombres']} {d['apellidos']}", d["especialidad"],
                              d["matricula"], d["telefono"], f"{d['hora_inicio']:02}:00 – {d['hora_fin']:02}:00",
                              "Activo" if d["activo"] else "Inactivo"))

    def guardar(self):
        datos = {nombre: entrada.get().strip() for nombre, entrada in self.campos.items()}
        try:
            registrar(datos["Nombres"], datos["Apellidos"], datos["Especialidad"], datos["Matrícula"],
                      datos["Teléfono"], int(datos["Inicio"]), int(datos["Fin"]))
        except (ValueError, OSError) as error:
            messagebox.showerror("Registro de odontólogo", str(error), parent=self)
            return
        self.actualizar()
        for nombre in ("Nombres", "Apellidos", "Matrícula", "Teléfono"):
            self.campos[nombre].delete(0, "end")
        messagebox.showinfo("Doctores", "Odontólogo registrado.", parent=self)


def abrir_doctores(padre):
    return VentanaDoctores(padre)
