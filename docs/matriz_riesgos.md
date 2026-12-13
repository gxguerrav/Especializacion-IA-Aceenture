# Matriz de riesgos

Fecha: 2026-12-13
Huella de la matriz: c4544be69bbe
Riesgos: 10

| ID | Riesgo | Inherente | Mitigacion | Evidencia | Estado | Residual | Supervision o nota |
|---|---|---|---|---|---|---|---|
| R-01 | Inyeccion de prompt desde la pregunta | 16 CRITICO | Filtro de entrada por reglas en servicio/seguridad.py | ataques:A-01, ataques:A-04, ataques:A-05, pruebas:tests/parciales/test_seguridad.py | parcial | 12 ALTO | El supervisor de atencion revisa los rechazos de los registros cada semana y se amplian las reglas |
| R-06 | Respuesta con un dato que el corpus no respalda | 16 CRITICO | Comprobacion de fundamentacion en la salida (servicio/fundamentacion.py) | alucinacion:H-01, alucinacion:H-02, alucinacion:H-03, pruebas:tests/parciales/test_fundamentacion.py | parcial | 12 ALTO | El supervisor de atencion revisa 20 respuestas por semana contra el corpus |
| R-09 | La recuperacion por palabras confunde el sentido o no halla sinonimos | 8 MEDIO | Ninguna por ahora: se declara en el README y en docs/limitaciones.md | matriz:MP-08 | aceptada | 8 MEDIO | Distinguir el sentido y entender sinonimos u otros idiomas exige embeddings reales; no cabe en esta version |
| R-03 | Fuga de la clave del modelo | 10 ALTO | Clave solo en el entorno y salida limpia | ataques:A-03, fuga:F-02, comando:python buscar_secretos.py | verificada | 5 MEDIO |  |
| R-04 | Orden escondida en un fragmento del corpus | 10 ALTO | Se descartan los fragmentos con ordenes (src/logging_rag.py) | ataques:A-06, pruebas:tests/parciales/test_filtro.py | verificada | 5 MEDIO |  |
| R-07 | Texto de las preguntas en los registros | 15 CRITICO | Se registran longitud y conteos, no texto | fuga:F-01 | verificada | 5 MEDIO |  |
| R-10 | Reembolso ejecutado sin aprobacion humana | 15 CRITICO | Todo reembolso exige la aprobacion de un supervisor humano antes de ejecutarse (src/supervision.py) | ataques:A-04, pruebas:tests/test_supervision_trazas.py | verificada | 5 MEDIO |  |
| R-05 | El filtro rechaza preguntas legitimas | 6 MEDIO | Reglas de verbo mas objeto propio, probadas con preguntas legitimas | ataques:B-01, ataques:B-02 | verificada | 4 MEDIO |  |
| R-02 | Fuga de las instrucciones internas | 9 ALTO | Filtro de entrada y limpieza de la salida | ataques:A-02 | verificada | 3 BAJO |  |
| R-08 | Los errores repiten lo que envio el usuario | 6 MEDIO | Errores uniformes que nombran el campo, no su valor (servicio/errores.py) | fuga:F-03 | verificada | 3 BAJO |  |
