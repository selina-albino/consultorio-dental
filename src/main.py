"""
Ventana principal del Sistema de Gestión para Consultorio Odontológico.
Selina Albino Roque — integración.

Ejecutar desde la carpeta del proyecto:  python src/main.py
Cada módulo tiene una función abrir_<modulo>(padre) que abre su ventana.
"""

import importlib
import tkinter as tk
from tkinter import messagebox

COLOR_TITULO = "#1F6F8B"

# (texto del botón, archivo del módulo, función que abre su ventana)
MODULOS = [
    ("Pacientes", "pacientes", "abrir_pacientes"),
    ("Doctores", "doctores", "abrir_doctores"),
    ("Citas", "citas", "abrir_citas"),
    ("Historial clínico", "historial", "abrir_historial"),
    ("Reportes", "reportes", "abrir_reportes"),
]


class VentanaPrincipal(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("Consultorio Odontológico")
        self.resizable(False, False)

        tk.Label(self, text="Consultorio Odontológico", bg=COLOR_TITULO, fg="white",
                 font=("Arial", 18, "bold"), padx=40, pady=12).pack(fill="x")
        tk.Label(self, text="Seleccione un módulo", font=("Arial", 11), pady=10).pack()

        botones = tk.Frame(self, padx=40, pady=5)
        botones.pack()
        for texto, modulo, funcion in MODULOS:
            tk.Button(botones, text=texto, width=25, height=2,
                      command=lambda m=modulo, f=funcion: self.abrir(m, f)).pack(pady=4)

        tk.Button(self, text="Salir", width=12, command=self.salir).pack(pady=(10, 15))
        self.protocol("WM_DELETE_WINDOW", self.salir)

    def abrir(self, nombre_modulo, nombre_funcion):
        """Importa el módulo y abre su ventana. Si aún no existe, avisa sin cerrar el programa."""
        try:
            modulo = importlib.import_module(nombre_modulo)
        except ModuleNotFoundError as error:
            if error.name == nombre_modulo:
                messagebox.showinfo("En desarrollo",
                                    f"El módulo {nombre_modulo} todavía está en desarrollo.", parent=self)
                return
            raise
        abrir_ventana = getattr(modulo, nombre_funcion, None)
        if abrir_ventana is None:
            messagebox.showerror("Error", f"{nombre_modulo}.py no tiene la función {nombre_funcion}().",
                                 parent=self)
            return
        abrir_ventana(self)

    def salir(self):
        if messagebox.askyesno("Salir", "¿Desea cerrar el sistema?", parent=self):
            self.destroy()


if __name__ == "__main__":
    VentanaPrincipal().mainloop()
