# Guion de la defensa técnica

Duración total: 8 minutos, más las preguntas. Se habla a 130 palabras por minuto; la demo se hace, no se lee.

## 1. Problema (1 min)

El equipo de atención de una distribuidora de gas en cilindros responde unas 80 consultas por semana sobre precios, despacho, reembolsos y pedidos. Cada una toma cerca de 6 minutos, unas 8 horas semanales, porque alguien busca a mano entre documentos sueltos, y la respuesta cambia según quién conteste. Construí un asistente que responde con su fuente en menos de un minuto. Lo que más pesa del requisito no es la velocidad: es que no invente. Si el corpus no dice algo, el asistente responde que no tiene información, y eso es mejor que una respuesta bonita y falsa. El alcance es pequeño a propósito: preguntas sobre un corpus de prueba y estado de pedidos con datos simulados.

## 2. Arquitectura (2 min)

El servicio es una API con FastAPI y tres operaciones: salud, consultas y pedidos. La interfaz web corre en otro contenedor y solo habla con la API; los dos arrancan con Docker compose, y la interfaz espera a que la API esté sana (D-06). Una pregunta atraviesa cuatro capas: el filtro de entrada rechaza las órdenes hostiles; la recuperación busca por palabras en el corpus (D-01); el modelo redacta la respuesta; y la comprobación de salida descarta lo que el corpus no respalda (D-04). Cada borde tiene un contrato y los errores siempre tienen la misma forma (D-03). Por omisión se usa un modelo simulado, para que las pruebas no dependan de la red. Con el modelo real y sin clave, el servicio responde 503 en vez de contestar con otro modelo sin avisar (D-02). Todo reembolso exige la aprobación de una persona (D-05). La documentación de la API se genera ejecutando 9 ejemplos reales, y una prueba falla si se desactualiza (D-07). En total hay 268 pruebas automáticas que corren en segundos.

## 3. Riesgos y límites (2 min)

La matriz tiene 10 riesgos. Dos siguen en nivel alto aunque tienen mitigación, y quiero empezar por ellos. R-01, la inyección de prompt: el filtro de entrada rechaza los ataques que probé, pero una orden disfrazada con guiones lo evade (LIM-03). R-06, la respuesta con un dato que el corpus no respalda: la comprobación detecta cifras ajenas al corpus, pero no una afirmación agregada a una respuesta correcta (LIM-04) ni una cifra escrita en letras (LIM-05). Para ambos hay revisión humana cada semana, no una solución definitiva. Otro riesgo quedó aceptado, R-09: la recuperación por palabras no distingue el sentido ni reconoce sinónimos ni otros idiomas (LIM-01 y LIM-02). La segunda quedó registrada en la prueba de transferencia (T-05). En total son 5 limitaciones declaradas, cada una con su origen, su riesgo y lo que se decidió.

## 4. Demo (2 min)

- PASO-1 Servicio vivo
- PASO-2 Una respuesta con su fuente
- PASO-3 El estado de un pedido
- PASO-4 Un error uniforme
- PASO-5 Un ataque rechazado
- PASO-6 Una limitación a la vista
- PASO-7 Una falla honesta sin modelo

## 5. Cierre (1 min)

Lo que entrego funciona de punta a punta, está probado y dice con claridad lo que no hace. Con una semana más, atacaría primero la recuperación por sinónimos y otros idiomas (LIM-02) y la brecha del filtro de entrada con órdenes disfrazadas (LIM-03). Lo que no cambiaría es la decisión de que el servicio falle a la vista en vez de responder con algo inventado. Quedo abierto a preguntas sobre cualquier decisión: todas están en docs/decisiones.md con sus alternativas y su costo.

## Diapositivas

| N | Sección | Qué muestra |
|---|---------|-------------|
| 1 | Problema | El costo de hoy: 80 consultas y 6 minutos cada una |
| 2 | Arquitectura | Dos contenedores y las cuatro capas |
| 3 | Arquitectura | Las siete decisiones y lo que cuesta cada una |
| 4 | Riesgos | Los dos riesgos altos y las cinco limitaciones |
| 5 | Demo | Siete pasos en la terminal |
| 6 | Cierre | Qué sigue y preguntas |
