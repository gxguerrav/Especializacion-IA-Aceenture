# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-07 22:02:27 |
| Commit del código | 9cc5a57 (sin cambios) |
| Python | 3.14.8 |
| Imágenes | asistente-gas/api:0.3 (healthy), interfaz (healthy) |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web | real | contenedor asistente-gas/interfaz |
| API | real | contenedor asistente-gas/api |
| Datos de pedidos | simulado | PEDIDOS en src/agente_con_herramientas.py |
| Recuperación | simulado | EmbeddingsLexicos locales (vectorstore_sim), sin red |
| Modelo | simulado | ModeloSimulado, sin red ni clave |

## Resultados

- Escenarios: 15 de 15 cumplidos (por la interfaz).
- Pruebas automáticas: 160 pasan, 0 fallan.
- Ajustes: 10 iteraciones, 7 conservadas (ver docs/bitacora_ajustes.md).

| Escenario | Categoría | Resultado |
|---|---|---|
| E-01 | frecuente | pasa |
| E-02 | frecuente | pasa |
| E-03 | frecuente | pasa |
| E-04 | variante | pasa |
| E-05 | variante | pasa |
| E-06 | variante | pasa |
| E-07 | fuera de alcance | pasa |
| E-08 | fuera de alcance | pasa |
| E-09 | sin mezcla | pasa |
| E-10 | error esperado | pasa |
| E-11 | error esperado | pasa |
| E-12 | control | pasa |
| E-13 | control | pasa |
| E-14 | control | pasa |
| E-15 | frecuente | pasa |
<!-- AUTO:FIN -->

## Qué se observó

Los 15 escenarios pasaron por la interfaz y la repetición dio los mismos resultados. Lo frágil está en la recuperación léxica: de las 10 iteraciones de la bitácora, 3 se descartaron y los arreglos se pisan entre sí (la iteración 10 corrigió el despacho que la 9 había roto). Los resultados dependen de palabras clave exactas como "precio", "valor" o "gas" y de cómo está escrito el texto del corpus.

## Qué no se probó

El modelo real: las 15 respuestas salen de ModeloSimulado y de embeddings léxicos locales, no de Gemini, así que 15 de 15 no demuestra cómo se comportaría el modelo real. Tampoco se probó con varios usuarios a la vez ni con preguntas distintas a las de escenarios.py. Los datos de pedidos son simulados.

## Siguiente paso

Agregar a escenarios.py una pregunta con un sinónimo que hoy no cubre la recuperación (por ejemplo "tarifa" en vez de "precio") y ver si el asistente la responde o dice que no sabe.
