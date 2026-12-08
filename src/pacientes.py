"""
Módulo Pacientes
Registrar, listar, buscar por CI, editar y dar de baja pacientes.
"""

import json
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from pathlib import Path

import validaciones as v

ARCHIVO = Path(__file__).resolve().parent.parent / "datos" / "pacientes.json"
COLOR_TITULO = "#1F6F8B"   


class Paciente:
    """Un paciente. Si algún dato es inválido, el objeto no se crea."""

    def __init__(self, ci, nombres, apellidos, edad, sexo, telefono,
                 alergias="Ninguna", fecha_registro=None, activo=True):
        self.ci = str(ci).strip()
        self.nombres = str(nombres).strip()
        self.apellidos = str(apellidos).strip()
        self.edad = int(edad) if str(edad).strip().isdigit() else -1
        self.sexo = str(sexo).strip().upper()
        self.telefono = str(telefono).strip()
        self.alergias = str(alergias).strip() or "Ninguna"
        self.fecha_registro = fecha_registro or date.today().isoformat()
        self.activo = activo
        self.validar()

    def validar(self):
        """Usa las funciones de validaciones.py"""
        if not v.validar_ci(self.ci, []):
            raise ValueError("CI: solo dígitos, de 5 a 10.")
        if not v.validar_nombre(self.nombres):
            raise ValueError("Nombres: solo letras y espacios.")
        if not v.validar_nombre(self.apellidos):
            raise ValueError("Apellidos: solo letras y espacios.")
        if not v.validar_edad(self.edad):
            raise ValueError("Edad: número entre 0 y 120.")
        if not v.validar_sexo(self.sexo):
            raise ValueError("Sexo: M o F.")
        if not v.validar_telefono(self.telefono):
            raise ValueError("Teléfono: 8 dígitos, empieza con 6 o 7.")

    def nombre_completo(self):
        return self.nombres + " " + self.apellidos

    def to_dict(self):
        # vars() devuelve los atributos del objeto como diccionario
        return dict(vars(self))


class GestorPacientes:
    """Administra la lista de pacientes y el archivo JSON."""

    def __init__(self):
        self.pacientes = []
        if ARCHIVO.exists():
            with open(ARCHIVO, encoding="utf-8") as f:
                for datos in json.load(f):
                    self.pacientes.append(Paciente(**datos))

    def guardar(self):
        with open(ARCHIVO, "w", encoding="utf-8") as f:
            json.dump([p.to_dict() for p in self.pacientes], f, ensure_ascii=False, indent=2)

    def buscar(self, ci):
        for p in self.pacientes:
            if p.ci == ci.strip():
                return p
        return None

    def existe_activo(self, ci):
        """Lo usa Citas (Selina) antes de agendar."""
        p = self.buscar(ci)
        return p is not None and p.activo

    def registrar(self, paciente):
        if self.buscar(paciente.ci):
            raise ValueError("Ya existe un paciente con ese CI.")
        self.pacientes.append(paciente)
        self.guardar()

    def editar(self, nuevo):
        """Reemplaza al paciente con el mismo CI, sin cambiar su registro ni estado."""
        viejo = self.buscar(nuevo.ci)
        if viejo is None:
            raise ValueError("No existe un paciente con ese CI.")
        nuevo.fecha_registro = viejo.fecha_registro
        nuevo.activo = viejo.activo
        self.pacientes[self.pacientes.index(viejo)] = nuevo
        self.guardar()

    def dar_de_baja(self, ci):
        p = self.buscar(ci)
        if p is None:
            raise ValueError("No existe un paciente con ese CI.")
        p.activo = False
        self.guardar()


class VentanaPacientes(tk.Toplevel):
    """Ventana del módulo"""

    CAMPOS = [("ci", "CI"), ("nombres", "Nombres"), ("apellidos", "Apellidos"),
              ("edad", "Edad"), ("sexo", "Sexo (M/F)"), ("telefono", "Teléfono"),
              ("alergias", "Alergias")]

    def __init__(self, padre):
        super().__init__(padre)
        self.title("Pacientes")
        self.gestor = GestorPacientes()

        tk.Label(self, text="Gestión de Pacientes", bg=COLOR_TITULO, fg="white",
                 font=("Arial", 16, "bold"), pady=8).pack(fill="x")
        cuerpo = tk.Frame(self, padx=10, pady=10)
        cuerpo.pack(fill="both", expand=True)

        self.crear_formulario(cuerpo)
        self.crear_tabla(cuerpo)
        self.mostrar()

    # ---------- Construcción de la ventana ----------

    def crear_formulario(self, cuerpo):
        form = tk.LabelFrame(cuerpo, text="Datos del paciente", padx=10, pady=10)
        form.pack(side="left", fill="y")

        self.entradas = {}
        for fila, (campo, texto) in enumerate(self.CAMPOS):
            tk.Label(form, text=texto + ":").grid(row=fila, column=0, sticky="w", pady=3)
            self.entradas[campo] = tk.Entry(form, width=28)
            self.entradas[campo].grid(row=fila, column=1, sticky="w")

        botones = tk.Frame(form, pady=10)
        botones.grid(row=len(self.CAMPOS), column=0, columnspan=2)
        acciones = [("Registrar", self.registrar), ("Editar", self.editar),
                    ("Dar de baja", self.dar_de_baja), ("Limpiar", self.limpiar)]
        for numero, (texto, accion) in enumerate(acciones):
            tk.Button(botones, text=texto, width=12, command=accion) \
                .grid(row=numero // 2, column=numero % 2, padx=3, pady=3)

        tk.Label(form, text="Seleccione un paciente de la tabla\npara editarlo o darlo de baja.",
                 fg="#555", justify="left").grid(row=len(self.CAMPOS) + 1, column=0, columnspan=2, sticky="w")

    def crear_tabla(self, cuerpo):
        derecha = tk.Frame(cuerpo, padx=10)
        derecha.pack(side="left", fill="both", expand=True)

        filtros = tk.Frame(derecha)
        filtros.pack(fill="x", pady=(0, 5))
        tk.Label(filtros, text="CI:").pack(side="left")
        self.entrada_buscar = tk.Entry(filtros, width=12)
        self.entrada_buscar.pack(side="left", padx=3)
        tk.Button(filtros, text="Buscar", command=self.buscar).pack(side="left", padx=3)
        tk.Button(filtros, text="Ver todos", command=self.mostrar).pack(side="left", padx=3)
        self.ver_baja = tk.BooleanVar(value=False)
        tk.Checkbutton(filtros, text="Mostrar dados de baja", variable=self.ver_baja,
                       command=self.mostrar).pack(side="left", padx=3)

        columnas = self.CAMPOS + [("activo", "Activo")]
        self.tabla = ttk.Treeview(derecha, columns=[c for c, t in columnas], show="headings", height=16)
        for campo, texto in columnas:
            self.tabla.heading(campo, text=texto)
            self.tabla.column(campo, width=90, anchor="center")
        self.tabla.pack(fill="both", expand=True)
        self.tabla.bind("<<TreeviewSelect>>", self.seleccionar)

        self.etiqueta_total = tk.Label(derecha, text="", pady=5)
        self.etiqueta_total.pack(anchor="e")

    # ---------- Tabla ----------

    def leer_formulario(self):
        return {campo: self.entradas[campo].get() for campo, texto in self.CAMPOS}

    def mostrar(self, lista=None):
        if lista is None:
            lista = self.gestor.pacientes
            if not self.ver_baja.get():
                lista = [p for p in lista if p.activo]
        self.tabla.delete(*self.tabla.get_children())
        for p in lista:
            self.tabla.insert("", "end", values=(p.ci, p.nombres, p.apellidos, p.edad, p.sexo,
                                                 p.telefono, p.alergias, "Sí" if p.activo else "No"))
        activos = sum(1 for p in lista if p.activo)
        self.etiqueta_total.config(text=f"Pacientes: {len(lista)}   Activos: {activos}")

    def seleccionar(self, evento):
        """Al hacer clic en una fila, copia sus datos al formulario."""
        seleccion = self.tabla.selection()
        if seleccion:
            valores = self.tabla.item(seleccion[0], "values")
            self.limpiar()
            for (campo, texto), valor in zip(self.CAMPOS, valores):
                self.entradas[campo].insert(0, valor)

    def buscar(self):
        p = self.gestor.buscar(self.entrada_buscar.get())
        if p:
            self.mostrar([p])
        else:
            messagebox.showwarning("Buscar", "No se encontró ese CI.", parent=self)

    # ---------- Acciones ----------

    def registrar(self):
        try:
            self.gestor.registrar(Paciente(**self.leer_formulario()))
            messagebox.showinfo("Listo", "Paciente registrado.", parent=self)
            self.limpiar()
            self.mostrar()
        except ValueError as error:
            messagebox.showerror("Error", str(error), parent=self)

    def editar(self):
        try:
            self.gestor.editar(Paciente(**self.leer_formulario()))
            messagebox.showinfo("Listo", "Paciente actualizado.", parent=self)
            self.mostrar()
        except ValueError as error:
            messagebox.showerror("Error", str(error), parent=self)

    def dar_de_baja(self):
        ci = self.entradas["ci"].get()
        if messagebox.askyesno("Confirmar", "¿Dar de baja al paciente " + ci + "?", parent=self):
            try:
                self.gestor.dar_de_baja(ci)
                self.mostrar()
            except ValueError as error:
                messagebox.showerror("Error", str(error), parent=self)

    def limpiar(self):
        for entrada in self.entradas.values():
            entrada.delete(0, "end")


def abrir_pacientes(padre=None):
    """Selina la llama desde main.py: abrir_pacientes(ventana_principal)."""
    if padre:
        return VentanaPacientes(padre)
    raiz = tk.Tk()          
    raiz.withdraw()
    VentanaPacientes(raiz).protocol("WM_DELETE_WINDOW", raiz.destroy)
    raiz.mainloop()


if __name__ == "__main__":
    abrir_pacientes()