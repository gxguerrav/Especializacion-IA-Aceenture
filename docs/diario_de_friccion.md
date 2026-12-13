# Diario de fricción del caso modelo

Proyecto seguido: asistente-ajeno, el asistente de atención de gas con un README de seis líneas.
Cada fila es un momento en que me detuve o tuve que adivinar.

| Nº | Qué pasó | Qué faltaba | Sección |
|----|----------|-------------|---------|
| 1 | La carpeta tiene más de 50 entradas y ninguna guía de cuál importa. | Qué hay en cada carpeta. | Estructura |
| 2 | El README solo decía "docker compose up". No supe si necesitaba Docker, qué versión de Python ni qué puertos. | Lo que hay que tener antes de empezar. | Requisitos |
| 3 | Con un entorno nuevo, pytest dijo "No module named pytest". | Los pasos de instalación. | Instalación |
| 4 | Hay dos archivos de requisitos y nada dice cuál. Con requirements.txt faltó pytest, y "python -m pytest -q" recogió también prompts/test_consistencia.py, que llama a Gemini y se cortó por tiempo. | Qué archivo instalar y qué pruebas ejecutar. | Instalación |
| 5 | Sin Docker no supe cómo arrancar. Lo encontré leyendo la última línea del Dockerfile. | El comando para arrancar sin contenedor. | Cómo arrancar |
| 6 | "/salud" respondió "sin clave" y no supe si era un error. | Qué debe verse cuando todo va bien. | Cómo comprobar |
| 7 | El archivo ".env.example" estaba oculto y ninguna variable estaba explicada. | Cada variable, si es secreto y su valor por omisión. | Configuración |
| 8 | No supe qué enviar a "/consultas": usé "question" y dio 422. | Las operaciones y el cuerpo de cada una. | Descripción |
| 9 | "/pedidos/1001" dio 422. El formato GAS-0000 solo aparecía en el mensaje de error. | El formato del identificador. | Descripción |
| 10 | "¿Cuánto cuesta enviar un cilindro a mi casa?" respondió con el catálogo de precios y no con el despacho gratuito. No supe si era un error. | Lo que se sabe que no hace bien. | Limitaciones |
| 11 | Las respuestas salían literales del corpus y "/salud" decía "simulado". Nada explicaba por qué el modelo es simulado. | Por qué el modelo es simulado. | Decisiones |
| 12 | Con el puerto 8000 ocupado, uvicorn dijo "address already in use". | Qué hacer cuando el puerto está ocupado. | Problemas frecuentes |

## Qué se ve en la tabla

- Cada fila nombra una sección de las diez que debe tener un README; ninguna pide algo nuevo.
- Descripción, Instalación y las demás acumulan fricciones distintas: las dos con más filas son Descripción e Instalación.
- La columna "Qué faltaba" habla de lo que el lector necesitaba, no de lo que yo habría querido escribir.
