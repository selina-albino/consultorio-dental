# Flujo de trabajo con GitHub

Trabajamos los tres en paralelo, cada uno en su rama.

## Ramas

| Rama | Responsable |
|---|---|
| `main` | Versión estable. Nadie sube directo aquí |
| `validaciones` | Juan Ernesto (va primero, todos lo usan) |
| `doctores`, `reportes` | Juan Ernesto |
| `pacientes`, `historial` | Ariana |
| `menu`, `citas` | Selina |

## Pasos para trabajar

```bash
# 1. Una sola vez: clonar
git clone https://github.com/<usuario>/consultorio-dental.git
cd consultorio-dental

# 2. Crear tu rama
git checkout -b pacientes

# 3. Antes de empezar cada día: traer lo nuevo de main
git checkout main
git pull
git checkout pacientes
git merge main

# 4. Guardar y subir tu avance
git add .
git commit -m "Agrega registro de pacientes con validaciones"
git push -u origin pacientes
```

## Unir a `main`

1. En GitHub, abrir un **Pull Request** de tu rama hacia `main`.
2. Otro integrante lo revisa y lo prueba.
3. Si está bien, se une (Merge). Si no, se comenta qué corregir.

## Reglas

- Respetar el [modelo de datos](modelo-de-datos.md).
- Mientras un módulo ajeno no esté listo, probar con los datos de ejemplo de `datos/`.
- Commits pequeños y con mensaje claro de qué se hizo.
- Tareas como **Issues**, seguidas en **Projects** (Por hacer / En proceso / Hecho).
