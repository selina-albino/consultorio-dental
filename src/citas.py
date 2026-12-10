"""
Módulo Citas — Selina Albino Roque
Agendar, listar y cancelar citas sin cruces de horario.
Los datos se guardan en datos/citas.json (ver docs/modelo-de-datos.md).

Para otros módulos:
- Historial (Ariana): GestorCitas().marcar_atendida(id_cita)
                      GestorCitas().citas_de_paciente(ci, solo_pendientes=True)
"""

import json
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime
from pathlib import Path

import validaciones as v
from base import Entidad, GestorJSON
from pacientes import GestorPacientes

CARPETA_DATOS = Path(__file__).resolve().parent.parent / "datos"
ARCHIVO = CARPETA_DATOS / "citas.json"
ARCHIVO_DOCTORES = CARPETA_DATOS / "doctores.json"

COLOR_TITULO = "#1F6F8B"
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]


class Cita(Entidad):
    """Una cita entre un paciente y un doctor. Hereda de Entidad."""

    def __init__(self, id, ci_paciente, id_doctor, fecha, hora, motivo, estado="Pendiente"):
        self.id = int(id)
        self.ci_paciente = str(ci_paciente).strip()
        self.id_doctor = int(id_doctor)
        self.fecha = str(fecha).strip()
        self.hora = str(hora).strip()
        self.motivo = str(motivo).strip()
        self._estado = estado     # atributo protegido: se cambia solo con la propiedad estado
        self.validar()

    @property
    def estado(self):
        return self._estado

    @estado.setter
    def estado(self, nuevo):
        """Encapsulamiento: no deja poner un estado que no existe."""
        if not v.validar_estado_cita(nuevo):
            raise ValueError("Estado: Pendiente, Atendida o Cancelada.")
        self._estado = nuevo

    def validar(self):
        """Valida el formato. Las reglas de agenda (fecha futura, horario libre)
        se revisan en GestorCitas.agendar, para poder cargar citas pasadas."""
        if not v.validar_texto_obligatorio(self.motivo):
            raise ValueError("Motivo: no puede estar vacío.")
        if not v.validar_estado_cita(self.estado):
            raise ValueError("Estado: Pendiente, Atendida o Cancelada.")

    def to_dict(self):
        """Redefine el to_dict() de Entidad para guardar "estado" y no "_estado"."""
        datos = dict(vars(self))
        datos["estado"] = datos.pop("_estado")
        return datos


class GestorCitas(GestorJSON[Cita]):
    """Administra las citas. Hereda de GestorJSON la lectura y el guardado del archivo."""

    def __init__(self):
        super().__init__(ARCHIVO, Cita)

    @property
    def citas(self):
        return self.registros

    def recargar(self):
        """Redefine recargar(): además de las citas, vuelve a leer pacientes y doctores.
        Se llama antes de cada cambio para no pisar lo que otra ventana guardó."""
        super().recargar()
        self.pacientes = GestorPacientes()
        self.doctores = []
        if ARCHIVO_DOCTORES.exists():
            with open(ARCHIVO_DOCTORES, encoding="utf-8") as f:
                self.doctores = json.load(f)

    # ---------- Consultas ----------

    def buscar(self, id_cita):
        for c in self.citas:
            if c.id == id_cita:
                return c
        return None

    def buscar_doctor(self, id_doctor):
        for d in self.doctores:
            if d["id"] == id_doctor:
                return d
        return None

    def doctores_activos(self):
        return [d for d in self.doctores if d["activo"] is True]

    def nombre_paciente(self, ci):
        p = self.pacientes.buscar(ci)
        return p.nombre_completo() if p else ci

    def nombre_doctor(self, id_doctor):
        d = self.buscar_doctor(id_doctor)
        return f"{d['nombres']} {d['apellidos']}" if d else f"Doctor {id_doctor}"

    def citas_de_paciente(self, ci, solo_pendientes=False):
        """Lo usa Historial (Ariana) para elegir la cita del tratamiento."""
        return [c for c in self.citas
                if c.ci_paciente == ci and (not solo_pendientes or c.estado == "Pendiente")]

    def horarios_libres(self, id_doctor, fecha):
        """Horas HH:MM (cada 30 min) en que el doctor está libre esa fecha."""
        doctor = self.buscar_doctor(id_doctor)
        if doctor is None or not v.validar_fecha_cita(fecha):
            return []
        citas = [c.to_dict() for c in self.citas]
        ahora = datetime.now()
        es_hoy = fecha == date.today().isoformat()
        libres = []
        for hora in range(doctor["hora_inicio"], doctor["hora_fin"]):
            for minuto in (0, 30):
                texto = f"{hora:02d}:{minuto:02d}"
                ya_paso = es_hoy and (hora, minuto) <= (ahora.hour, ahora.minute)
                if not ya_paso and v.validar_hora_cita(texto, fecha, doctor, citas):
                    libres.append(texto)
        return libres

    def paciente_ocupado(self, ci, fecha, hora):
        return any(c.ci_paciente == ci and c.fecha == fecha and c.hora == hora
                   and c.estado != "Cancelada" for c in self.citas)

    # ---------- Acciones ----------

    def agendar(self, ci, id_doctor, fecha, hora, motivo):
        self.recargar()
        ci = ci.strip()
        if not self.pacientes.existe_activo(ci):
            raise ValueError("No existe un paciente activo con ese CI.")
        if not v.doctor_existe(id_doctor, self.doctores, solo_activos=True):
            raise ValueError("Seleccione un doctor activo.")
        if not v.validar_fecha_cita(fecha):
            raise ValueError("Fecha: formato AAAA-MM-DD, desde hoy y de lunes a sábado.")
        if hora not in self.horarios_libres(id_doctor, fecha):
            raise ValueError("Ese horario no está disponible para el doctor.")
        if self.paciente_ocupado(ci, fecha, hora):
            raise ValueError("El paciente ya tiene otra cita a esa hora.")
        nuevo_id = self.siguiente_id()
        cita = Cita(nuevo_id, ci, id_doctor, fecha, hora, motivo)
        self.citas.append(cita)
        self.guardar()
        return cita

    def cancelar(self, id_cita):
        self.recargar()
        c = self.buscar(id_cita)
        if c is None:
            raise ValueError("No existe esa cita.")
        if c.estado != "Pendiente":
            raise ValueError("Solo se pueden cancelar citas pendientes.")
        c.estado = "Cancelada"
        self.guardar()

    def marcar_atendida(self, id_cita):
        """Lo usa Historial (Ariana) al registrar un tratamiento."""
        self.recargar()
        c = self.buscar(id_cita)
        if c is None:
            raise ValueError("No existe esa cita.")
        if c.estado == "Cancelada":
            raise ValueError("La cita está cancelada.")
        c.estado = "Atendida"
        self.guardar()
        return c


class VentanaCitas(tk.Toplevel):
    """Ventana del módulo Citas."""

    COLUMNAS = [("id", "ID", 40), ("fecha", "Fecha", 85), ("hora", "Hora", 55),
                ("paciente", "Paciente", 170), ("doctor", "Doctor", 150),
                ("motivo", "Motivo", 150), ("estado", "Estado", 80)]

    def __init__(self, padre):
        super().__init__(padre)
        self.title("Citas")
        self.gestor = GestorCitas()

        tk.Label(self, text="Gestión de Citas", bg=COLOR_TITULO, fg="white",
                 font=("Arial", 16, "bold"), pady=8).pack(fill="x")

        cuerpo = tk.Frame(self, padx=10, pady=10)
        cuerpo.pack(fill="both", expand=True)

        self.crear_formulario(cuerpo)
        self.crear_tabla(cuerpo)
        self.mostrar()

    # ---------- Construcción de la ventana ----------

    def crear_formulario(self, cuerpo):
        form = tk.LabelFrame(cuerpo, text="Agendar cita", padx=10, pady=10)
        form.pack(side="left", fill="y")

        tk.Label(form, text="CI del paciente:").grid(row=0, column=0, sticky="w", pady=3)
        self.entrada_ci = tk.Entry(form, width=15)
        self.entrada_ci.grid(row=0, column=1, sticky="w")
        tk.Button(form, text="Buscar", command=self.buscar_paciente).grid(row=0, column=2, padx=5)
        self.etiqueta_paciente = tk.Label(form, text="", fg="#B03A2E", wraplength=260, justify="left")
        self.etiqueta_paciente.grid(row=1, column=0, columnspan=3, sticky="w")

        tk.Label(form, text="Doctor:").grid(row=2, column=0, sticky="w", pady=3)
        self.doctores = self.gestor.doctores_activos()
        opciones = [f"{d['id']} - {d['nombres']} {d['apellidos']} ({d['especialidad']}, "
                    f"{d['hora_inicio']:02d}:00-{d['hora_fin']:02d}:00)" for d in self.doctores]
        self.combo_doctor = ttk.Combobox(form, values=opciones, state="readonly", width=40)
        self.combo_doctor.grid(row=2, column=1, columnspan=2, sticky="w")
        self.combo_doctor.bind("<<ComboboxSelected>>", lambda e: self.cargar_horarios())

        tk.Label(form, text="Fecha (AAAA-MM-DD):").grid(row=3, column=0, sticky="w", pady=3)
        self.entrada_fecha = tk.Entry(form, width=15)
        self.entrada_fecha.insert(0, date.today().isoformat())
        self.entrada_fecha.grid(row=3, column=1, sticky="w")
        tk.Button(form, text="Ver horarios", command=self.cargar_horarios).grid(row=3, column=2, padx=5)

        tk.Label(form, text="Hora:").grid(row=4, column=0, sticky="w", pady=3)
        self.combo_hora = ttk.Combobox(form, values=[], state="readonly", width=12)
        self.combo_hora.grid(row=4, column=1, sticky="w")

        tk.Label(form, text="Motivo:").grid(row=5, column=0, sticky="w", pady=3)
        self.entrada_motivo = tk.Entry(form, width=40)
        self.entrada_motivo.grid(row=5, column=1, columnspan=2, sticky="w")

        botones = tk.Frame(form, pady=10)
        botones.grid(row=6, column=0, columnspan=3)
        tk.Button(botones, text="Agendar cita", width=14, command=self.agendar).pack(side="left", padx=3)
        tk.Button(botones, text="Limpiar", width=10, command=self.limpiar).pack(side="left", padx=3)

        tk.Label(form, text="Elija doctor y fecha, luego pulse\n\"Ver horarios\" para ver las horas libres.",
                 fg="#555", justify="left").grid(row=7, column=0, columnspan=3, sticky="w")

    def crear_tabla(self, cuerpo):
        derecha = tk.Frame(cuerpo, padx=10)
        derecha.pack(side="left", fill="both", expand=True)

        filtros = tk.Frame(derecha)
        filtros.pack(fill="x", pady=(0, 5))
        tk.Label(filtros, text="Fecha:").pack(side="left")
        self.entrada_filtro = tk.Entry(filtros, width=12)
        self.entrada_filtro.pack(side="left", padx=3)
        tk.Button(filtros, text="Ver por fecha", command=self.filtrar_fecha).pack(side="left", padx=3)
        tk.Button(filtros, text="Ver de este paciente", command=self.filtrar_paciente).pack(side="left", padx=3)
        tk.Button(filtros, text="Ver todas", command=self.mostrar).pack(side="left", padx=3)
        self.ver_canceladas = tk.BooleanVar(value=False)
        tk.Checkbutton(filtros, text="Mostrar canceladas", variable=self.ver_canceladas,
                       command=self.mostrar).pack(side="left", padx=3)

        self.tabla = ttk.Treeview(derecha, columns=[c for c, t, a in self.COLUMNAS],
                                  show="headings", height=16)
        for campo, texto, ancho in self.COLUMNAS:
            self.tabla.heading(campo, text=texto)
            self.tabla.column(campo, width=ancho, anchor="center")
        self.tabla.pack(fill="both", expand=True)

        abajo = tk.Frame(derecha, pady=5)
        abajo.pack(fill="x")
        tk.Button(abajo, text="Cancelar cita seleccionada", command=self.cancelar).pack(side="left")
        self.etiqueta_total = tk.Label(abajo, text="")
        self.etiqueta_total.pack(side="right")

    # ---------- Tabla ----------

    def mostrar(self, lista=None):
        if lista is None:
            self.gestor.recargar()
            lista = self.gestor.citas
        if not self.ver_canceladas.get():
            lista = [c for c in lista if c.estado != "Cancelada"]
        self.tabla.delete(*self.tabla.get_children())
        for c in sorted(lista, key=lambda c: (c.fecha, c.hora)):
            self.tabla.insert("", "end", iid=str(c.id), values=(
                c.id, c.fecha, c.hora, self.gestor.nombre_paciente(c.ci_paciente),
                self.gestor.nombre_doctor(c.id_doctor), c.motivo, c.estado))
        pendientes = sum(1 for c in lista if c.estado == "Pendiente")
        self.etiqueta_total.config(text=f"Citas: {len(lista)}   Pendientes: {pendientes}")

    def filtrar_fecha(self):
        self.gestor.recargar()
        fecha = self.entrada_filtro.get().strip() or date.today().isoformat()
        try:
            date.fromisoformat(fecha)
        except ValueError:
            messagebox.showerror("Error", "Fecha: use el formato AAAA-MM-DD.", parent=self)
            return
        self.mostrar([c for c in self.gestor.citas if c.fecha == fecha])

    def filtrar_paciente(self):
        self.gestor.recargar()
        ci = self.entrada_ci.get().strip()
        if not ci:
            messagebox.showwarning("Citas", "Escriba el CI del paciente en el formulario.", parent=self)
            return
        self.mostrar(self.gestor.citas_de_paciente(ci))

    # ---------- Acciones ----------

    def buscar_paciente(self):
        ci = self.entrada_ci.get().strip()
        self.gestor.recargar()
        p = self.gestor.pacientes.buscar(ci)
        if p is None:
            self.etiqueta_paciente.config(text="No se encontró ese CI.")
        elif not p.activo:
            self.etiqueta_paciente.config(text=f"{p.nombre_completo()} está dado de baja.")
        else:
            self.etiqueta_paciente.config(text=f"{p.nombre_completo()}  |  Alergias: {p.alergias}")

    def id_doctor_elegido(self):
        indice = self.combo_doctor.current()
        return self.doctores[indice]["id"] if indice >= 0 else None

    def cargar_horarios(self):
        self.gestor.recargar()
        self.combo_hora.set("")
        id_doctor = self.id_doctor_elegido()
        fecha = self.entrada_fecha.get().strip()
        if id_doctor is None:
            self.combo_hora.config(values=[])
            return
        if not v.validar_fecha_cita(fecha):
            self.combo_hora.config(values=[])
            messagebox.showerror("Error", "Fecha: formato AAAA-MM-DD, desde hoy y de lunes a sábado.",
                                 parent=self)
            return
        libres = self.gestor.horarios_libres(id_doctor, fecha)
        self.combo_hora.config(values=libres)
        if not libres:
            messagebox.showinfo("Sin horarios", "El doctor no tiene horarios libres ese día.", parent=self)

    def agendar(self):
        id_doctor = self.id_doctor_elegido()
        if id_doctor is None:
            messagebox.showerror("Error", "Seleccione un doctor.", parent=self)
            return
        if not self.combo_hora.get():
            messagebox.showerror("Error", "Seleccione una hora (pulse \"Ver horarios\").", parent=self)
            return
        try:
            cita = self.gestor.agendar(self.entrada_ci.get(), id_doctor, self.entrada_fecha.get().strip(),
                                       self.combo_hora.get(), self.entrada_motivo.get())
        except ValueError as error:
            messagebox.showerror("Error", str(error), parent=self)
            return
        dia = DIAS[date.fromisoformat(cita.fecha).weekday()]
        messagebox.showinfo("Listo", f"Cita {cita.id} registrada: {dia} {cita.fecha} a las {cita.hora}.",
                            parent=self)
        self.limpiar()
        self.mostrar()

    def cancelar(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning("Cancelar", "Seleccione una cita de la tabla.", parent=self)
            return
        id_cita = int(seleccion[0])
        if messagebox.askyesno("Confirmar", f"¿Cancelar la cita {id_cita}?", parent=self):
            try:
                self.gestor.cancelar(id_cita)
                self.mostrar()
            except ValueError as error:
                messagebox.showerror("Error", str(error), parent=self)

    def limpiar(self):
        for entrada in (self.entrada_ci, self.entrada_motivo):
            entrada.delete(0, "end")
        self.entrada_fecha.delete(0, "end")
        self.entrada_fecha.insert(0, date.today().isoformat())
        self.combo_doctor.set("")
        self.combo_hora.set("")
        self.combo_hora.config(values=[])
        self.etiqueta_paciente.config(text="")


def abrir_citas(padre=None):
    """Se llama desde main.py: abrir_citas(ventana_principal)."""
    if padre:
        return VentanaCitas(padre)
    raiz = tk.Tk()           # para probar este módulo solo: python citas.py
    raiz.withdraw()
    VentanaCitas(raiz).protocol("WM_DELETE_WINDOW", raiz.destroy)
    raiz.mainloop()


if __name__ == "__main__":
    abrir_citas()
