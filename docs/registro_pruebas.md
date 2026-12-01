# Registro de pruebas de la API
Fecha: 2026-12-01
Servicio probado: http://127.0.0.1:8000 (cliente: httpx2)
Resultado: 14 de 14 casos cumplidos

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |
|---|---|---|---|---|---|
| V-01 | CA-01: consulta con respuesta y fuente en el corpus | POST /consultas {"pregunta": "¿Cuál es el precio de un c... | 200 | 200 | PASA |
| V-02 | CA-03: consulta que el corpus no cubre | POST /consultas {"pregunta": "¿Aceptan pagos con criptom... | 200 | 200 | PASA |
| V-03 | CA-04: estado de un pedido existente | GET /pedidos/GAS-1001 | 200 | 200 | PASA |
| V-04 | comprobacion de salud | GET /salud | 200 | 200 | PASA |
| I-01 | falta el campo pregunta | POST /consultas {} | 422 | 422 | PASA |
| I-02 | pregunta vacia | POST /consultas {"pregunta": ""} | 422 | 422 | PASA |
| I-03 | pregunta solo con espacios | POST /consultas {"pregunta": "   "} | 422 | 422 | PASA |
| I-04 | pregunta de 600 caracteres | POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaa... | 422 | 422 | PASA |
| I-05 | pregunta con tipo incorrecto | POST /consultas {"pregunta": 123} | 422 | 422 | PASA |
| I-06 | cuerpo que no es JSON valido | POST /consultas {"pregunta":  | 422 | 422 | PASA |
| I-07 | identificador de pedido mal formado | GET /pedidos/ABC | 422 | 422 | PASA |
| I-08 | CA-05: pedido que no existe | GET /pedidos/GAS-9999 | 404 | 404 | PASA |
| I-09 | metodo no permitido | GET /consultas | 405 | 405 | PASA |
| I-10 | ruta que no existe | GET /ruta-inexistente | 404 | 404 | PASA |
