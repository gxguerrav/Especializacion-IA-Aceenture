# Verificación cruzada del despliegue

Revisor: [Nombre del revisor; si es autorrevisión, "Gamaliel Guerra Venegas (autorrevisión)"]
Repositorio revisado: Diplomado-IA (rama main)
Fecha: [AAAA-MM-DD]
Se siguió únicamente: README.md

## Resultado por criterio

El revisor completa cada línea con PASA o FALLA y la evidencia (comando ejecutado y lo que apareció), en un clon limpio y siguiendo solo el README.

- VC-1 (clon limpio): [PASA/FALLA] - [evidencia]
- VC-2 (configuración documentada): [PASA/FALLA] - [evidencia]
- VC-3 (arranque con un comando): [PASA/FALLA] - [evidencia]
- VC-4 (servicios sanos y alcanzables): [PASA/FALLA] - [evidencia]
- VC-5 (comportamiento verificable): [PASA/FALLA] - [evidencia]
- VC-6 (sin secretos y apagado limpio): [PASA/FALLA] - [evidencia]

## Hallazgos

Un hallazgo por problema observado, con el criterio que afecta. Si no hubo ninguno, reemplaza esta sección por la frase "Sin hallazgos". Decisión: aceptado, rechazado o aplazado.

- Hallazgo 1 (VC-n): [síntoma observable]
  Decisión: [aceptado/rechazado/aplazado] - [motivo o acción realizada]

## Autoverificación del autor (no reemplaza la revisión de un par)

Ejecutada en el equipo del autor antes de pedir la revisión:

- `python verificar_dockerfile.py` y `python verificar_dockerfile.py interfaz/Dockerfile`: 7 de 7 reglas cumplidas en cada uno.
- `python buscar_secretos.py asistente-gas/api:0.3`: 5 de 5 comprobaciones cumplidas.
- `python verificar_stack.py`: 7 de 7 comprobaciones cumplidas (14 de 14 casos contra la API).
