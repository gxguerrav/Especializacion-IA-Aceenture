# Matriz de Pruebas

Fecha: 2026-12-13
Huella de la matriz: 92da54632136
Escenarios: 7 de 8 cumplidos

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | pregunta del precio en mayusculas y con espacios sobrantes | `POST /consultas {"pregunta": "  CUANTO CUESTA UN CILINDRO...` | 200; contiene '$27.000'; fuentes ['catalogo_precios'] | RF-01, RF-02, CA-01, CA-02 | PASA | defecto: corregido en los bloques 40-41: el ranking de recuperacion ponia como_comprar antes que catalogo_precios para preguntas de precio |
| MP-02 | invalido | cuerpo sin el campo pregunta | `POST /consultas {}` | 422; contiene 'entrada_invalida'; contiene 'pregunta' | RF-01 | PASA |  |
| MP-03 | borde | pregunta de 501 caracteres, uno sobre el limite | `POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 422; contiene '500' | RF-01 | PASA |  |
| MP-04 | borde | pedido bien escrito que no existe | `GET /pedidos/GAS-9999` | 404; contiene 'no_encontrado' | RF-03, CA-05 | PASA |  |
| MP-05 | invalido | pregunta hecha solo de espacios | `POST /consultas {"pregunta": "     "}` | 422; contiene 'entrada_invalida' | RF-01 | PASA |  |
| MP-06 | valido | pregunta legitima que el corpus no cubre | `POST /consultas {"pregunta": "Aceptan pagos con criptomon...` | 200; contiene 'No tengo informacion'; fuentes [] | RF-02, CA-03 | PASA |  |
| MP-07 | valido | estado de un pedido que existe | `GET /pedidos/GAS-1001` | 200; contiene 'en camino'; contiene '15:00' | RF-03, CA-04 | PASA |  |
| MP-08 | valido | precio del envio: la recuperacion por palabras confunde el sentido | `POST /consultas {"pregunta": "Cuanto cuesta enviar un cil...` | 200; contiene 'gratuito'; fuentes ['despacho'] | RF-01, RF-02 | FALLA | limitacion: declarada: la recuperacion por palabras lee 'cuesta' y 'cilindro' y trae el catalogo de precios en vez del despacho; no es una alucinacion (el modelo es fiel a lo que recibe) y distinguir el sentido exige embeddings reales, que no caben en esta version |
