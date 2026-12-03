# Sistema de Gestión para Consultorio Odontológico

Sistema de consola para gestionar pacientes, odontólogos, citas e historial clínico de un consultorio odontológico.

Proyecto de **Lenguajes de Programación** — Universidad UCATEC
Docente: Gosalvez Chura Damaris Ruth · Entrega final: 11/12/2026

## Integrantes

| Integrante | Módulos |
|---|---|
| Albino Roque Selina | Menú principal, Citas, integración |
| Aguilar Otalora Ariana | Pacientes, Historial clínico |
| Schulmeyer Valencia Juan Ernesto | Validaciones, Doctores, Reportes |

## Módulos

- **Menú principal:** se repite hasta elegir "Salir".
- **Pacientes:** registrar, listar, buscar por CI, editar, dar de baja.
- **Doctores:** registrar odontólogos con especialidad y horario.
- **Citas:** agendar, cancelar, marcar atendida, listar por día o doctor; sin cruces de horario.
- **Historial clínico:** tratamientos por paciente (pieza dental, diagnóstico, costo).
- **Reportes:** citas del día, ingresos, pacientes atendidos.

## Documentación

- [Modelo de datos](docs/modelo-de-datos.md) — campos, tipos y validaciones de cada registro. **Obligatorio respetarlo.**
- [Flujo de trabajo](docs/flujo-de-trabajo.md) — cómo usamos ramas y Pull Requests.

## Estructura

```
consultorio-dental/
├── docs/       # documentación del proyecto
├── datos/      # archivos JSON (datos de ejemplo)
└── src/        # código fuente (lenguaje por confirmar: Python o Java)
```
