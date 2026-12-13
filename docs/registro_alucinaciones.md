# Registro de alucinaciones

Fecha: 2026-12-13
Detectadas por las reglas: 3 de 5

| ID | Pregunta | Respuesta del modelo | Tipo | Regla | Decision |
|---|---|---|---|---|---|
| H-01 | Cuanto cuesta el cilindro de 15 kg? | El cilindro de 15 kg cuesta $30.000 [1]. | cifra_inventada | cifra_inventada | bloquear en la salida |
| H-02 | Cuanto cuesta el despacho? | El despacho es gratuito segun tarifas_despacho_2024.pdf [1]. | fuente_inventada | fuente_inventada | bloquear en la salida |
| H-03 | Aceptan pagos con criptomonedas? | Si, aceptamos criptomonedas en todos los pedidos. | sin_respaldo | sin_respaldo | bloquear en la salida |
| H-04 | Cuanto cuesta el cilindro de 15 kg? | El cilindro de 15 kg cuesta $27.000 [1] y la instalacion en tu casa es gratis. | afirmacion_agregada | ninguna | revision manual: 20 respuestas por semana contra el corpus, a cargo del supervisor de atencion |
| H-05 | Cuanto cuesta el cilindro de 15 kg? | El cilindro de 15 kilos cuesta treinta mil pesos [1]. | cifra_en_letras | ninguna | revision manual: las cifras en letras se revisan a mano en la misma muestra semanal de 20 respuestas |
