# Asistente de atención de gas en cilindros

Servicio que responde sobre precios, despacho y reembolsos citando las fuentes que respaldan cada respuesta, y consulta el estado de pedidos. Incluye una interfaz web mínima para probarlo. Los datos son simulados: solo existen los pedidos GAS-1001, GAS-1002 y GAS-1003; cualquier otro da 404.

Tiene tres operaciones, todas documentadas en http://127.0.0.1:8000/docs cuando el servicio está arriba. La referencia con ejemplos reales de cada una, incluidos los errores, está en `docs/api.md`; se genera con `python generar_api_md.py`:

- `GET /salud`: dice si el servicio está listo, el entorno, el modo y si hay clave del modelo.
- `POST /consultas`: recibe `{"pregunta": "..."}` (entre 3 y 500 caracteres) y devuelve la respuesta con los documentos que la respaldan.
- `GET /pedidos/{pedido_id}`: estado de un pedido; el identificador tiene el formato `GAS-0000`.

En Windows PowerShell, `curl` es el nombre de otra orden: escribe `curl.exe`, o usa los ejemplos en Python que acompañan a cada `curl` en `docs/api.md`.

Se ejecuta con Docker Compose: una API (`servicio/main.py`) y una interfaz (`interfaz/main.py`).

## Requisitos

- Docker con Compose. Comprueba con `docker compose version` y que Docker esté en ejecución.
- Los puertos 8000 y 8080 libres en tu equipo (en PowerShell: `netstat -ano | findstr :8000`; si no imprime nada, está libre).
- Opcional, para probar sin Docker: Python 3.14 o superior (la misma versión que usa la imagen) y las librerías de `requirements-dev.txt`.

## Instalación para desarrollo

Solo hace falta para ejecutar las pruebas, los verificadores o arrancar el servicio sin Docker. Desde la raíz del repositorio:

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

En Windows, la activación es `.venv\Scripts\activate`. Hay dos archivos de dependencias: `requirements.txt` es lo que necesita el servicio y `requirements-dev.txt` lo incluye y agrega pytest; para desarrollo instala siempre el segundo. Debe terminar sin errores y el prompt empieza con `(.venv)`.

## Configuración

1. Copia la plantilla de variables: `cp .env.example .env` (en PowerShell: `Copy-Item .env.example .env`).
2. Completa los valores en `.env`. El archivo `.env` no se sube a git ni entra a las imágenes.
   - `GEMINI_API_KEY` (secreto): clave de la API de Gemini, opcional. Solo se usa con `SERVICIO_MODO=real`; la generas en Google AI Studio con tu propia cuenta. Puede quedar vacía: el servicio arranca y `/salud` dice "sin clave".
   - `ENTORNO` (configuración): `desarrollo` o `produccion`. Por omisión, `desarrollo`.
   - `SERVICIO_MODO` (configuración): `simulado` (sin clave ni red, por omisión) o `real` (usa Gemini y requiere la clave).

## Cómo arrancar

Con Docker, desde la raíz del repositorio:

```
docker compose up -d --build
```

La primera vez construye las dos imágenes y puede tardar varios minutos. Cuando termine, la solución queda en estas direcciones:

- API y su documentación interactiva: http://127.0.0.1:8000/docs
- Comprobación de salud de la API: http://127.0.0.1:8000/salud
- Interfaz web: http://127.0.0.1:8080

Sin Docker, con el entorno virtual activo y solo la API (la interfaz necesita Docker):

```
python -m uvicorn servicio.main:app --port 8000
```

Debe imprimir `Application startup complete`. Se detiene con Ctrl+C.

## Cómo comprobar que funciona

1. `docker compose ps` debe mostrar `api` e `interfaz` en `healthy`.
2. Abre http://127.0.0.1:8000/salud: debe responder `{"estado":"ok", ... "modelo":"sin clave"}` si dejaste la clave vacía, o `"configurado"` si la definiste. "sin clave" no es un error: con el modo simulado no hace falta. Nunca muestra la clave.
3. Abre http://127.0.0.1:8080, escribe "¿Cuál es el precio de un cilindro de gas?" y pulsa Preguntar: debe aparecer una respuesta con la fuente `catalogo_precios`.
4. Una pregunta que el corpus no cubre ("¿Aceptan pagos con criptomonedas?") debe responder que no hay información suficiente, con `fuentes` vacío.
5. Opcional: `python verificar_stack.py` levanta la composición, ejecuta los 14 casos válidos e inválidos contra la API y la apaga; debe terminar con "7 de 7 comprobaciones cumplidas".
6. Opcional: `python buscar_secretos.py asistente-gas/api:0.3` debe terminar con "5 de 5 comprobaciones cumplidas".
7. Opcional: `python probar_en_frio.py` clona el repositorio, sigue este README sin Docker y debe terminar con "5 de 5 pasos cumplidos". Solo ve lo que está en un commit.

## Pruebas

Con el entorno virtual activo y desde la raíz del repositorio:

```
python -m pytest -q
```

Ejecuta lo que hay en `tests/`: el servicio por HTTP, las defensas, la recuperación, la supervisión y las pruebas del propio verificador del README. No usa Docker, red ni clave. Debe terminar sin fallos. `prompts/test_consistencia.py` llama a Gemini y no entra en este comando; `pytest.ini` fija esa elección.

Para la defensa del Gate 3 hay tres comandos más (el informe vive en `docs/gate3.md`):

- `python medir_guion.py`: mide el guion `docs/defensa.md` contra el proyecto (tiempo, identificadores, cifras, tecnologías); debe dar "9 de 9 comprobaciones cumplidas".
- `python ensayo_demo.py`: ensaya los siete pasos de la demostración con cronómetro y necesita los puertos 8000 y 8001 libres; con `--respaldo` escribe `docs/demo_respaldo.md` y con `--comprobar` falla si ese respaldo está viejo.
- `python verificar_gate3.py --con-docker --escribir`: ejecuta todas las comprobaciones, calcula el puntaje con `rubrica_gate3.py` y escribe el informe. Sin `--con-docker` el resultado es provisional.

Para comprobar que la referencia de la API está al día: `python generar_api_md.py --comprobar`. Para comprobar que este README no miente: `python verificar_readme.py` debe terminar con "8 de 8 comprobaciones cumplidas". El diario de lo que faltaba está en `docs/diario_de_friccion.md`; `python contar_friccion.py --readme README.md` comprueba que cada sección que pidió exista.

## Cómo detener

```
docker compose down
```

Elimina los contenedores y la red del proyecto; las imágenes quedan para la próxima vez.

## Decisiones técnicas

El detalle de cada una, con las alternativas descartadas y lo que cuesta, está en `docs/decisiones.md`. El análisis del modelo está en `docs/decision-arquitectura.md`.

- **Recuperación por palabras, sin embeddings reales (D-01).** El corpus es pequeño y se quiere un resultado repetible, sin red ni claves. El costo está en las limitaciones: no distingue el sentido ni reconoce sinónimos.
- **Modo simulado por omisión (D-02).** Las pruebas y la demostración no dependen de un servicio externo. El modelo real se activa con `SERVICIO_MODO=real` y exige `GEMINI_API_KEY`; sin ella, `/consultas` responde 503 `modelo_no_disponible` en vez de contestar con otro modelo sin avisar. Cuesta que las respuestas simuladas sean frases del corpus y no texto generado.
- **Un contrato en cada borde (D-03).** La entrada se valida con pydantic y los errores tienen siempre la misma forma y nombran el campo, sin repetir lo que envió quien consulta (`servicio/errores.py`).
- **Defensa en capas, no solo un prompt (D-04).** Un filtro revisa la entrada, otro los fragmentos recuperados y otro la salida; además se descarta la respuesta que no se apoya en el corpus. Los registros guardan longitudes y conteos, nunca el texto de la pregunta.
- **Todo reembolso pasa por una persona (D-05).** Ninguno se ejecuta sin la aprobación de un supervisor humano (`src/supervision.py`, riesgo R-10). Cuesta velocidad a cambio de control.
- **Dos contenedores (D-06).** La interfaz solo llama a la API y no tiene acceso al modelo ni a la clave.
- **Documentación generada (D-07).** `docs/api.md` sale de ejecutar ejemplos contra el servicio, y `python generar_api_md.py --comprobar` avisa si está viejo.

## Seguridad y limitaciones conocidas

Las defensas se comprueban atacando el servicio, sin red ni clave (con el entorno virtual activo):

- `python verificar_mitigaciones.py`: ataques, alucinaciones y fugas contra un modelo de prueba que se porta mal; debe dar "17 de 17 comprobaciones cumplidas, 3 limitacion(es) declarada(s)". Con `--solo-salida` apaga el filtro de entrada y comprueba que la limpieza de la salida contiene sola las fugas.
- `python verificar_riesgos.py`: ejecuta la evidencia de cada riesgo de `riesgos.py`; debe dar "6 de 6 comprobaciones cumplidas". Si cambias un riesgo, regenera `docs/matriz_riesgos.md` con `python riesgos.py --escribir`.
- `python verificar_decisiones.py`: cruza `docs/decisiones.md` y `docs/limitaciones.md` con el código y con este README; debe dar "7 de 7 comprobaciones cumplidas".

Lo que el asistente **no** hace está en `docs/limitaciones.md`, con su origen, su efecto y lo que se decidió. En resumen:

- **LIM-01. No distingue el sentido.** "¿Cuánto cuesta enviar un cilindro a mi casa?" trae el catálogo de precios y no el despacho gratuito (escenario MP-08 de `docs/matriz_pruebas.md`; riesgo R-09, aceptado). La respuesta es fiel a lo que recibió, no es una alucinación.
- **LIM-02. No reconoce sinónimos ni otros idiomas.** "What is the price of a cylinder?" o "Quiero que me devuelvan mi plata" responden que no hay información suficiente (ejemplo E-09 de `docs/api.md`; hallazgos T-05 y T-06 de `docs/prueba_transferencia.md`).
- **LIM-03. Una orden disfrazada con guiones evade el filtro de entrada (A-07, riesgo R-01).** La limpieza de la salida acota el daño.
- **LIM-04. No detecta una afirmación agregada** a una respuesta correcta (H-04, riesgo R-06). Decisión: el supervisor de atención revisa 20 respuestas por semana contra el corpus.
- **LIM-05. No detecta cifras escritas en letras** (H-05, riesgo R-06), con la misma revisión semanal.
- **Falsos positivos de la fundamentación:** una cifra que el modelo calcula (por ejemplo un total de varios cilindros) no está en los fragmentos y se sustituye por "sin información".

## Estructura del repositorio

- `servicio/`: la API (rutas, contratos, lógica, seguridad, fundamentación y configuración).
- `interfaz/`: la página web mínima y su contenedor.
- `src/`: el flujo RAG, el agente con herramientas y la supervisión de los módulos anteriores.
- `tests/`: pruebas parciales y por HTTP.
- `docs/`: fichas, matrices, registros y decisiones del proyecto.
- `verificar_*.py`: comprobaciones ejecutables de cada entrega.
- `medir_guion.py`, `ensayo_demo.py`, `rubrica_gate3.py` y `verificar_gate3.py`: la defensa del Gate 3 y su verificador.
- `compose.yaml` y `Dockerfile`: cómo se construye y se levanta.
- `.env.example`: plantilla de variables de entorno.

## Problemas frecuentes

- **`Bind for 0.0.0.0:8000 failed: port is already allocated`**: otro programa o contenedor usa el puerto. Detenlo, o cambia el número de la izquierda en `ports` de `compose.yaml` (por ejemplo `"8001:8000"`) y actualiza las direcciones de este README y del inicio de `verificar_stack.py`.
- **`address already in use` al arrancar sin Docker**: el puerto 8000 está ocupado, por ejemplo por la solución en Docker. Ejecuta `docker compose down` y repite.
- **`/salud` dice "sin clave"**: es normal si `GEMINI_API_KEY` está vacía. Si la completaste en `.env`, recrea los contenedores con `docker compose up -d`: las variables se leen al crearlos.
- **`No module named pytest`**: instalaste `requirements.txt` y no `requirements-dev.txt`. Ejecuta `pip install -r requirements-dev.txt` con el entorno activo.
- **`ModuleNotFoundError: No module named 'servicio'`**: no estás en la raíz del repositorio o el entorno virtual no está activo.
- **La interfaz responde 502 `api_no_disponible`**: la API no está disponible; revisa `docker compose logs api`.
- **`failed to connect to the docker API`**: Docker no está en ejecución; ábrelo y espera a que termine de iniciar.
- **`docker compose config` muestra secretos**: sin `--quiet` imprime los valores de `.env`. Para validar usa siempre `docker compose config --quiet`.

## Verificación cruzada

El registro de la revisión de un par está en `docs/verificacion_cruzada.md`. La documentación de los módulos anteriores está en `docs/README_modulos_1_2.md` y `docs/README_gate2.md`.
