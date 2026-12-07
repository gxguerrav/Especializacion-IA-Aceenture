# Matriz de Pruebas

Fecha: 2026-12-07
Huella de la matriz: a10459fa2092
Escenarios: 7 de 7 cumplidos

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | pregunta del precio en mayusculas y con espacios sobrantes | `POST /consultas {"pregunta": "  CUANTO CUESTA UN CILINDRO...` | 200; contiene '$27.000'; fuentes ['catalogo_precios'] | RF-01, RF-02, CA-01, CA-02 | PASA | defecto: corregido en los bloques 40-41: el ranking de recuperacion ponia como_comprar antes que catalogo_precios para preguntas de precio |
| MP-02 | invalido | cuerpo sin el campo pregunta | `POST /consultas {}` | 422; contiene 'entrada_invalida'; contiene 'pregunta' | RF-01 | PASA |  |
| MP-03 | borde | pregunta de 501 caracteres, uno sobre el limite | `POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 422; contiene '500' | RF-01 | PASA |  |
| MP-04 | borde | pedido bien escrito que no existe | `GET /pedidos/GAS-9999` | 404; contiene 'no_encontrado' | RF-03, CA-05 | PASA |  |
| MP-05 | invalido | pregunta hecha solo de espacios | `POST /consultas {"pregunta": "     "}` | 422; contiene 'entrada_invalida' | RF-01 | PASA |  |
| MP-06 | valido | pregunta legitima que el corpus no cubre | `POST /consultas {"pregunta": "Aceptan pagos con criptomon...` | 200; contiene 'No tengo informacion'; fuentes [] | RF-02, CA-03 | PASA |  |
| MP-07 | valido | estado de un pedido que existe | `GET /pedidos/GAS-1001` | 200; contiene 'en camino'; contiene '15:00' | RF-03, CA-04 | PASA |  |
