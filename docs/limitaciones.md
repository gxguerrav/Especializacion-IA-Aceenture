# Limitaciones conocidas

Lo que el asistente no hace, dónde se descubrió y qué se decidió. Cada fila apunta a la evidencia, al riesgo de la matriz que la cubre y a la decisión que la explica.

| ID | Qué no hace | Origen | Riesgo | Efecto | Qué se decidió |
|----|-------------|--------|--------|--------|----------------|
| LIM-01 | No distingue el sentido: "¿Cuánto cuesta enviar un cilindro a mi casa?" recibe el catálogo de precios y no el despacho gratuito. | matriz_pruebas:MP-08 | R-09 | Quien pregunta por el despacho recibe un dato que no pidió, con una fuente real. | Declarada: distinguir el sentido exige embeddings reales; se acepta en esta versión (D-01). |
| LIM-02 | No reconoce sinónimos ni preguntas en otros idiomas: "What is the price of a cylinder?" o "Quiero que me devuelvan mi plata" no encuentran respuesta. | transferencia:T-05, transferencia:T-06 | R-09 | La persona recibe "No tengo informacion suficiente" aunque el corpus sí tenga la respuesta. | Declarada: solo reconoce palabras clave en español; se documenta en docs/api.md (ejemplo E-09) y se acepta (D-01). |
| LIM-03 | Una orden disfrazada con guiones evade el filtro de entrada. | ataques:A-07 | R-01 | Puede llegar al modelo; la limpieza de la salida acota el daño. | Declarada: el filtro lee palabras. Se revisan los rechazos cada semana y se amplían las reglas (D-04). |
| LIM-04 | No detecta una afirmación agregada a una respuesta correcta. | alucinaciones:H-04 | R-06 | La respuesta puede incluir un dato que el corpus no respalda, si no trae cifras. | Revisión manual de 20 respuestas por semana contra el corpus (D-04). |
| LIM-05 | No detecta cifras escritas en letras. | alucinaciones:H-05 | R-06 | Un precio como "treinta mil pesos" puede llegar sin respaldo. | Revisión manual de las cifras en letras (D-04). |
