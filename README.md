# Asistente de atención de gas en cilindros

Servicio que responde sobre precios, despacho y reembolsos citando las fuentes que respaldan cada respuesta, y consulta el estado de pedidos. Incluye una interfaz web mínima para probarlo. Los datos son simulados. Se ejecuta con Docker Compose: una API (`servicio/main.py`) y una interfaz (`interfaz/main.py`).

## Requisitos

- Docker con Compose. Comprueba con `docker compose version` y que Docker esté en ejecución.
- Los puertos 8000 y 8080 libres en tu equipo (en PowerShell: `netstat -ano | findstr :8000`; si no imprime nada, está libre).
- Opcional, solo para los verificadores: Python 3.10 o superior y las librerías de `requirements-dev.txt` (`pip install -r requirements-dev.txt`).

## Configuración

1. Copia la plantilla de variables: `cp .env.example .env` (en PowerShell: `Copy-Item .env.example .env`).
2. Completa los valores en `.env`. El archivo `.env` no se sube a git ni entra a las imágenes.
   - `GEMINI_API_KEY` (secreto, opcional): clave de la API de Gemini. Solo se usa con `SERVICIO_MODO=real`; la generas en Google AI Studio con tu propia cuenta. Puede quedar vacía: el servicio arranca y `/salud` dice "sin clave".
   - `ENTORNO` (configuración, opcional): `desarrollo` o `produccion`. Por omisión, `desarrollo`.
   - `SERVICIO_MODO` (configuración, opcional): `simulado` (sin clave ni red, por omisión) o `real` (usa Gemini y requiere `GEMINI_API_KEY`).

## Cómo arrancar

```
docker compose up -d --build
```

La primera vez construye las dos imágenes y puede tardar varios minutos. Cuando termine, la solución queda en estas direcciones:

- API y su documentación interactiva: http://127.0.0.1:8000/docs
- Comprobación de salud de la API: http://127.0.0.1:8000/salud
- Interfaz web: http://127.0.0.1:8080

## Cómo comprobar que funciona

1. `docker compose ps` debe mostrar `api` e `interfaz` en `healthy`.
2. Abre http://127.0.0.1:8000/salud: debe responder `{"estado":"ok", ... "modelo":"sin clave"}` si dejaste la clave vacía, o `"configurado"` si la definiste. Nunca muestra la clave.
3. Abre http://127.0.0.1:8080, escribe "¿Cuál es el precio de un cilindro de gas?" y pulsa Preguntar: debe aparecer una respuesta con la fuente `catalogo_precios`.
4. Una pregunta que el corpus no cubre ("¿Aceptan pagos con criptomonedas?") debe responder que no hay información suficiente, con `fuentes` vacío.
5. Opcional: `python verificar_stack.py` levanta la composición, ejecuta los 14 casos válidos e inválidos contra la API y la apaga; debe terminar con "7 de 7 comprobaciones cumplidas".
6. Opcional: `python buscar_secretos.py asistente-gas/api:0.3` debe terminar con "5 de 5 comprobaciones cumplidas".

## Cómo detener

```
docker compose down
```

Elimina los contenedores y la red del proyecto; las imágenes quedan para la próxima vez.

## Problemas frecuentes

- **`Bind for 0.0.0.0:8000 failed: port is already allocated`**: otro programa o contenedor usa el puerto. Detenlo, o cambia el número de la izquierda en `ports` de `compose.yaml` (por ejemplo `"8001:8000"`) y actualiza las direcciones de este README y del inicio de `verificar_stack.py`.
- **`/salud` dice "sin clave"**: es normal si `GEMINI_API_KEY` está vacía. Si la completaste en `.env`, recrea los contenedores con `docker compose up -d`: las variables se leen al crearlos.
- **La interfaz responde 502 `api_no_disponible`**: la API no está disponible; revisa `docker compose logs api`.
- **`failed to connect to the docker API`**: Docker no está en ejecución; ábrelo y espera a que termine de iniciar.
- **`docker compose config` muestra secretos**: sin `--quiet` imprime los valores de `.env`. Para validar usa siempre `docker compose config --quiet`.

## Verificación cruzada

El registro de la revisión de un par está en `docs/verificacion_cruzada.md`. La documentación de los módulos anteriores está en `docs/README_modulos_1_2.md` y `docs/README_gate2.md`.
