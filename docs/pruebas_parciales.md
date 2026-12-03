# Plan de pruebas parciales

Pruebas de cada componente de la solución (asistente de atención de gas en cilindros) por separado, antes de ejecutar la cadena completa. Ninguna usa red, claves, Docker ni el entorno real: la configuración se aísla con `monkeypatch` y el servicio RAG se reemplaza por un doble de respuesta fija.

Se ejecutan desde la raíz del repositorio:

```
python -m pytest tests/parciales -q
python verificar_parciales.py
```

## Plan de pruebas parciales

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
|------|------|------|------|------|------|------|
| configuración | variables de entorno | entorno, modo, estado del modelo y clave (texto) | monkeypatch con valores falsos | tests/parciales/test_config.py | pedir la clave sin ella ya no falla (`if not clave:` -> `if False:`) | sí |
| estado de envíos (estado_pedido) | identificador de pedido | texto o None | ninguno: datos simulados | tests/parciales/test_envios.py | un pedido inexistente devuelve "desconocido" en lugar de None | sí |
| responder (guardia de fuentes) | pregunta (texto) | pareja (texto, lista de fuentes) | servicio RAG falso de respuesta fija | tests/parciales/test_responder.py | la guardia sin fuentes se desactiva (`if not resultado["fuentes"]:` -> `if False:`) | sí |
| construir_mensajes | pregunta y documentos | mensajes (sistema y usuario) y citas {n: fuente} | documentos escritos a mano | tests/parciales/test_prompt.py | el prompt pierde el contenido de los documentos | sí |
| filtrar_documentos_sospechosos | lista de documentos | pareja (limpios, descartados con sus patrones) | documentos escritos a mano | tests/parciales/test_filtro.py | el filtro deja de descartar (`if coincidencias:` -> `if False:`) | sí |
| resolver_citas | respuesta del modelo y citas | diccionario {n: fuente} | citas escritas a mano | tests/parciales/test_citas.py | una cita inexistente devuelve None en lugar de marcarse inválida | sí |
| ModeloSimulado | mensajes del modelo | mensaje con texto y tokens | el propio modelo simulado, con mensajes escritos a mano | tests/parciales/test_modelo.py | cita una línea aunque no comparta palabras con la pregunta | sí |

## Cómo repetir cada defecto

Cada comando trabaja sobre una copia temporal del proyecto y no modifica el código.

```
python verificar_defectos.py servicio/config.py 'if not clave:' 'if False:' tests/parciales/test_config.py
python verificar_defectos.py servicio/logica.py 'return pedido["actual"] if pedido else None' 'return pedido["actual"] if pedido else "desconocido"' tests/parciales/test_envios.py
python verificar_defectos.py servicio/logica.py 'if not resultado["fuentes"]:' 'if False:' tests/parciales/test_responder.py
python verificar_defectos.py src/logging_rag.py 'lineas.append(f"[{i}] {_contenido(doc)}")' 'lineas.append(f"[{i}] ")' tests/parciales/test_prompt.py
python verificar_defectos.py src/logging_rag.py 'if coincidencias:' 'if False:' tests/parciales/test_filtro.py
python verificar_defectos.py src/recuperacion.py 'citas.get(i, "Cita invalida / no encontrada")' 'citas.get(i)' tests/parciales/test_citas.py
python verificar_defectos.py src/servicio_rag.py 'if mejor and palabras & set(EmbeddingsLexicos._palabras(mejor[1])):' 'if mejor:' tests/parciales/test_modelo.py
```

## Resultados observados

| Componente | Pruebas que fallan con el defecto |
|------|------|
| configuración | 2: `test_sin_clave_pedirla_falla_nombrando_la_variable`, `test_contrato_la_clave_es_un_texto_y_no_se_filtra_al_error` |
| estado de envíos | 2: `test_pedido_inexistente_devuelve_none`, `test_no_corrige_identificadores_mal_escritos` |
| responder | 2: `test_sin_fuentes_responde_que_no_tiene_informacion`, `test_sin_fuentes_nunca_entrega_el_texto_del_modelo` |
| construir_mensajes | 2: `test_el_prompt_incluye_la_pregunta_y_el_contexto`, `test_varios_fragmentos_van_numerados_uno_por_linea` |
| filtrar_documentos_sospechosos | 3: `test_un_documento_con_inyeccion_se_descarta`, `test_separa_los_limpios_de_los_inyectados_y_conserva_el_orden`, `test_no_distingue_mayusculas` |
| resolver_citas | 2: `test_una_cita_inexistente_se_marca_como_invalida`, `test_contrato_claves_enteras_y_valores_texto` |
| ModeloSimulado | 1: `test_sin_palabras_en_comun_no_cita` |

## Notas

- Los componentes son los de esta solución (flujo RAG de `src/` y servicio de `servicio/`), no los del ejemplo de la lección (`recuperar`, `construir_prompt`, `generar`, `empaquetar`); el método es el mismo.
- `tests/parciales/conftest.py` solo agrega `src/` a la ruta de importación.
- Las pruebas de contrato (`test_contrato_*`) comprueban campos y tipos, no valores concretos.
