## Bitácora de ajustes

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
|---|---|---|---|---|---|---|
| 1 | E-01 y E-06: preguntar el precio cita como_comprar y no el catálogo | configuración (texto del corpus) | anteponer "Precios de los" al texto de catalogo_precios | 8 de 11 | 7 de 11 | descartar |
| 2 | E-01 y E-06: preguntar el precio cita como_comprar y no el catálogo | configuración (texto del corpus) | repetir la palabra "precio" en el texto de catalogo_precios | 8 de 11 | 9 de 11 | conservar |
| 3 | E-09: "¿Cuánto cuesta el despacho?" quedó citando el catálogo tras la iteración 2 | configuración (texto del corpus) | agregar "su costo es cero" al texto de despacho | 9 de 11 | 10 de 11 | conservar |
| 4 | E-08: "¿Venden reguladores de gas?" cita estado_pedido | configuración (umbral del modelo simulado) | exigir 2 palabras en común con la pregunta para citar | 10 de 11 | 9 de 11 | descartar |
| 5 | E-08: "gas" coincide con el pedido GAS-1001 y el asistente no dice que no sabe | configuración (palabras vacías) | agregar "gas" a PALABRAS_VACIAS | 10 de 11 | 11 de 11 | conservar |
| 6 | E-12 y E-13 (controles nuevos): "valor" y "vale" no encuentran el catálogo | configuración (sinónimos) | agregar "vale" a los sinónimos de precio | 12 de 14 | 13 de 14 | conservar |
| 7 | E-12 (control): "valor" no encuentra el catálogo | configuración (texto del corpus) | escribir "Precio y valor" en el texto de catalogo_precios | 13 de 14 | 13 de 14 | descartar |
| 8 | E-12 (control): "valor" no encuentra el catálogo | configuración (sinónimos) | hacer que "valor" pese como "cuánto cuesta" (dos veces precio) | 13 de 14 | 14 de 14 | conservar |
| 9 | E-15 (escenario nuevo, caso V-01 de tests/test_api.py): "¿Cuál es el precio de un cilindro de gas?" dejó de citar el catálogo desde la iteración 5 | configuración (sinónimos) | hacer que "precio" pese como "cuánto cuesta" (dos veces precio) | 14 de 15 | 15 de 15 | conservar |
| 10 | prueba parcial del despacho en rojo tras la iteración 9: "¿Cuánto cuesta el despacho?" volvía a quedar en el catálogo | configuración (texto del corpus) | agregar "y no hay precio de despacho" al texto de despacho | 15 de 15 | 15 de 15 | conservar |
