# Decisiones de arquitectura

Cada decisión dice qué se decidió, por qué, qué se descartó y qué cuesta. El README las resume; aquí está el detalle.

## D-01 Recuperación por palabras, sin embeddings reales
- **Estado:** vigente
- **Contexto:** El corpus tiene pocos documentos y el servicio debe dar resultados repetibles, sin red ni claves, para poder probarlo.
- **Decisión:** Se recuperan los fragmentos más cercanos con embeddings léxicos locales, que comparan las palabras de la pregunta con las del corpus.
- **Alternativas descartadas:** Embeddings reales de un modelo: exigen red y clave que las pruebas no deben necesitar, y con un corpus tan pequeño no aportan lo suficiente. Búsqueda de texto completo: sigue sin entender el sentido y agrega una dependencia.
- **Costo:** No distingue el sentido ni reconoce sinónimos ni otros idiomas. Lo declaran LIM-01 y LIM-02.

## D-02 Modo simulado por omisión
- **Estado:** vigente
- **Contexto:** Las pruebas y las demostraciones no pueden depender de un servicio externo ni de una clave.
- **Decisión:** SERVICIO_MODO vale simulado por omisión. El modo real se activa con SERVICIO_MODO=real y exige GEMINI_API_KEY; con el modo real y sin clave, /consultas responde 503 modelo_no_disponible; /salud informa el modo y si hay clave, sin mostrarla.
- **Alternativas descartadas:** Exigir siempre el modelo real: impide ejecutar el proyecto y sus pruebas sin clave. Elegir el modo según haya clave o no, o caer al simulado si falta: el comportamiento cambiaría sin que nadie lo decida y se entregarían respuestas que nadie pidió.
- **Costo:** Las respuestas simuladas son frases del corpus y no texto generado, así que una demostración en modo simulado no muestra la calidad del modelo real. Quien pide el modo real sin clave recibe un error en vez de una respuesta.

## D-03 Un contrato en cada borde y errores uniformes
- **Estado:** vigente
- **Contexto:** La entrada del usuario no es de fiar y los errores deben poder diagnosticarse sin revelar lo que envió quien consulta.
- **Decisión:** pydantic valida la pregunta y el identificador del pedido; todos los errores tienen codigo, mensaje y, si aplica, campos, y nunca repiten el valor recibido (servicio/errores.py).
- **Alternativas descartadas:** Validar solo dentro de la lógica: un dato malo llegaría hasta el flujo RAG. Mensajes de error libres: cada ruta fallaría distinto y los clientes no podrían depender de ellos.
- **Costo:** Una respuesta de error menos detallada y mensajes de pydantic en inglés, como se ve en el ejemplo E-04 de docs/api.md.

## D-04 Defensa en capas, no solo un prompt
- **Estado:** vigente
- **Contexto:** Un filtro único se evade, y una instrucción en el prompt no obliga al modelo.
- **Decisión:** Un filtro revisa la entrada, otro los fragmentos recuperados y otro la salida; además se descarta la respuesta que no se apoya en el corpus. Los registros guardan longitudes y conteos, nunca el texto de la pregunta.
- **Alternativas descartadas:** Solo instrucciones en el prompt: el modelo puede ignorarlas. Solo un filtro de entrada: una orden escondida en un fragmento lo atraviesa.
- **Costo:** Las reglas leen palabras y no ven una orden disfrazada ni una afirmación sutil. Lo declaran LIM-03, LIM-04 y LIM-05, con revisión manual semanal, y hay falsos positivos en la fundamentación.

## D-05 Todo reembolso pasa por una persona
- **Estado:** vigente
- **Contexto:** Un reembolso mueve dinero y no se puede deshacer; una orden inyectada o un error del agente podría pedirlo.
- **Decisión:** Ningún reembolso se ejecuta sin la aprobación de un supervisor humano (src/supervision.py, riesgo R-10).
- **Alternativas descartadas:** Aprobar automáticamente los montos pequeños: un monto pequeño repetido muchas veces sigue siendo dinero perdido. Confiar solo en el filtro de entrada: es el que la limitación LIM-03 muestra que se puede evadir.
- **Costo:** Se pierde velocidad a cambio de control: cada reembolso espera a que alguien lo revise.

## D-06 Dos contenedores: API e interfaz
- **Estado:** vigente
- **Contexto:** La interfaz es una pieza de demostración y no debe poder tocar el modelo ni la clave.
- **Decisión:** api e interfaz son dos servicios de compose.yaml. La interfaz solo llama a la API por la red interna.
- **Alternativas descartadas:** Una sola imagen con todo: la interfaz heredaría el acceso a la clave. Una página estática servida por la API: no ejercita la red entre servicios.
- **Costo:** Dos imágenes que mantener, un contenedor más que levantar y un arranque que debe esperar a que la API esté sana.

## D-07 La documentación de la API se genera y se comprueba
- **Estado:** vigente
- **Contexto:** Un documento escrito a mano se desactualiza sin que nadie lo note.
- **Decisión:** docs/api.md se genera ejecutando ejemplos contra el servicio, y python generar_api_md.py --comprobar avisa si está viejo.
- **Alternativas descartadas:** Escribirlo a mano: se desfasa en silencio. Usar solo /docs de FastAPI: no explica los casos, los errores ni las peticiones de ejemplo.
- **Costo:** Cada operación nueva exige al menos un ejemplo, y lo que no sale del contrato, como los campos de /salud, se escribe a mano en ejemplos_api.py.
