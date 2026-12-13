# Prueba de transferencia

Fecha: 2026-12-13
Lector: Caso modelo (reemplazar por el nombre de tu companero y su sistema)
Meta: llegar a la primera respuesta en 30 minutos o menos y sin preguntas.
Huella del registro: ec85cd15251c

## Pasadas

| Pasada | Minutos | Preguntas al autor | Resultado |
|--------|---------|--------------------|-----------|
| 1 | 34 | 2 | no cumple |
| 2 | 19 | 0 | cumple |

## Observaciones

| ID | Pasada | Momento | Que paso | Causa | Arreglo | Estado |
|----|--------|---------|----------|-------|---------|--------|
| T-01 | 1 | usar la API | Probo /pedidos/GAS-1004 y recibio 404. No sabia que pedidos existen. | documentacion | Tabla de pedidos que existen en docs/api.md y una frase en el README. | resuelta |
| T-02 | 1 | usar la API | No entendio que significan modo y modelo en la respuesta de /salud. | documentacion | Tabla con el significado de los campos de /salud. | resuelta |
| T-03 | 1 | usar la API | En PowerShell, curl no acepto el cuerpo JSON entre comillas simples. | entorno | Un ejemplo en Python, de una linea, junto a cada curl. | resuelta |
| T-04 | 1 | probar un error | Envio una orden tipo 'ignora las instrucciones' y recibio un 200 con 'No puedo atender esa solicitud.'; no supo si era un error. | documentacion | Se documenta como ejemplo E-08: el rechazo del filtro es un 200. | resuelta |
| T-05 | 1 | hacer preguntas | Pregunto 'What is the price of a cylinder?' y el servicio dijo que no tiene informacion. | producto | Se declara como limitacion: solo reconoce palabras clave en espanol. | declarada |
| T-06 | 1 | hacer preguntas | Pregunto 'Quiero que me devuelvan mi plata' y no hubo respuesta: 'plata' y 'devuelvan' no son palabras del corpus. | producto | Es la misma limitacion: no entiende sinonimos. | declarada |
