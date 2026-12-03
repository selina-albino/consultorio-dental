# Modelo de datos

Todos usamos exactamente estos campos, con estos nombres y tipos. Nadie cambia un campo sin avisar al grupo.

- Datos guardados en JSON dentro de `datos/`: `pacientes.json`, `doctores.json`, `citas.json`, `tratamientos.json`.
- Nombres de campo en minúsculas, sin tildes, con guion bajo.
- Fechas como texto `AAAA-MM-DD`; horas como texto `HH:MM`.

## Paciente — `pacientes.json`

| Campo | Tipo | Validación | Ejemplo |
|---|---|---|---|
| ci | texto | Solo dígitos, 5 a 10, no se repite (clave) | "8765432" |
| nombres | texto | Solo letras y espacios, no vacío | "Ana María" |
| apellidos | texto | Solo letras y espacios, no vacío | "Pérez Rojas" |
| edad | entero | 0 a 120 | 25 |
| sexo | texto | "M" o "F" | "F" |
| telefono | texto | 8 dígitos, empieza con 6 o 7 | "71234567" |
| alergias | texto | Puede ser "Ninguna" | "Penicilina" |
| fecha_registro | texto | AAAA-MM-DD, lo pone el sistema | "2026-12-02" |
| activo | booleano | true al registrar; false al dar de baja | true |

## Doctor — `doctores.json`

| Campo | Tipo | Validación | Ejemplo |
|---|---|---|---|
| id | entero | Autoincremental | 1 |
| nombres | texto | Solo letras y espacios | "Carlos" |
| apellidos | texto | Solo letras y espacios | "Vargas López" |
| especialidad | texto | General, Ortodoncia, Endodoncia, Periodoncia, Odontopediatría, Cirugía | "Ortodoncia" |
| matricula | texto | No vacío, no se repite | "MP-1234" |
| telefono | texto | 8 dígitos, empieza con 6 o 7 | "76543210" |
| hora_inicio | entero | 7 a 20 | 8 |
| hora_fin | entero | Mayor que hora_inicio, máximo 21 | 16 |
| activo | booleano | true o false | true |

## Cita — `citas.json`

| Campo | Tipo | Validación | Ejemplo |
|---|---|---|---|
| id | entero | Autoincremental | 1 |
| ci_paciente | texto | Existe en pacientes y está activo | "8765432" |
| id_doctor | entero | Existe en doctores y está activo | 1 |
| fecha | texto | Válida, hoy o después, lunes a sábado | "2026-12-10" |
| hora | texto | Cada 30 min, dentro del horario del doctor, sin otra cita del mismo doctor a esa hora | "09:30" |
| motivo | texto | No vacío | "Dolor de muela" |
| estado | texto | "Pendiente", "Atendida" o "Cancelada" | "Pendiente" |

## Tratamiento (historial clínico) — `tratamientos.json`

| Campo | Tipo | Validación | Ejemplo |
|---|---|---|---|
| id | entero | Autoincremental | 1 |
| ci_paciente | texto | Existe en pacientes | "8765432" |
| id_doctor | entero | Existe en doctores | 1 |
| id_cita | entero | Cita del mismo paciente; al registrar pasa a "Atendida" | 1 |
| fecha | texto | AAAA-MM-DD, lo pone el sistema | "2026-12-10" |
| pieza_dental | entero | FDI: 11–18, 21–28, 31–38, 41–48 | 36 |
| diagnostico | texto | No vacío | "Caries profunda" |
| tratamiento | texto | No vacío | "Endodoncia" |
| costo | decimal | Mayor a 0, en Bs | 350.00 |
| pagado | booleano | true o false | false |
| observaciones | texto | Opcional | "Control en 7 días" |

## Relaciones

- Una **cita** une un paciente (`ci_paciente`) con un doctor (`id_doctor`).
- Un **tratamiento** cuelga de una cita (`id_cita`).
