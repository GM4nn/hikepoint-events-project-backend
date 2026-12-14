# Hikepoint · Backend de eventos e invitados

API para consultar eventos e invitados y **cargar invitados en masa desde un archivo CSV**. El archivo se procesa en segundo plano, por lotes, y el avance se envía al navegador en tiempo real.

Frontend: [hikepoint-events-project-frontend](https://github.com/GM4nn/hikepoint-events-project-frontend)
## Qué hace

- Lista eventos y sus invitados, con paginación.
- Recibe un CSV de invitados para un evento y responde de inmediato con un `task_id`.
- Valida cada fila, inserta las correctas y reporta las rechazadas con su motivo.
- Publica el avance de cada lote por Server-Sent Events (SSE).

## Levantar en local

### Requisitos

- Docker Desktop (incluye Docker Compose)
- Git

### 1. Clonar el repositorio

```bash
git clone https://github.com/GM4nn/hikepoint-events-project-backend.git
cd hikepoint-events-project-backend
```

### 2. Crear el archivo `.env`

En la raíz del proyecto:

```properties
# DB
POSTGRES_HOST=db
POSTGRES_PORT=5432
POSTGRES_DB=hikepoint
POSTGRES_USER=hikepoint
POSTGRES_PASSWORD=cambia-esta-clave

# S3 (Garage)
BOTO_URL=http://garage:3900
BOTO_REGION=garage
BUCKET_NAME=hikepoint
BOTO_ACCESS_KEY=
BOTO_SECRET_KEY=
```

Las dos últimas se llenan en el paso 4.

### 3. Levantar los servicios

```bash
docker compose up --build -d
```

La primera vez, PostgreSQL crea las tablas y carga datos de ejemplo desde `sample/sql/`.

### 4. Preparar Garage (solo la primera vez)

Se copia el ID del nodo que muestra este comando:

```bash
docker exec garage /garage status
```

Se crean el espacio, el bucket y la llave, reemplazando `<ID_DEL_NODO>`:

```bash
docker exec garage /garage layout assign -z dc1 -c 1G <ID_DEL_NODO>
docker exec garage /garage layout apply --version 1
docker exec garage /garage bucket create hikepoint
docker exec garage /garage key create api-key
docker exec garage /garage bucket allow --read --write --owner hikepoint --key api-key
```

`key create` muestra un **Key ID** y un **Secret key**. Ambos se colocan en `BOTO_ACCESS_KEY` y `BOTO_SECRET_KEY` dentro de `.env`, y se aplica el cambio:

```bash
docker compose up -d
```

### 5. Comprobar

| Qué | Dirección |
|---|---|
| Documentación interactiva (Swagger) | http://localhost:8000/docs/ |
| Eventos | http://localhost:8000/api/events/ |
| Servidor SSE | `http://localhost:8001/<canal>` |
| PostgreSQL | `localhost:5434` |

No hace falta correr migraciones: las tablas las crea `sample/sql/schema.sql`.

### Comandos útiles

| Con `make` | Sin `make` (Windows) | Qué hace |
|---|---|---|
| `make up` | `docker compose up --build -d` | Levanta todo |
| `make down` | `docker compose down` | Detiene todo |
| `make logs` | `docker compose logs -f` | Muestra los logs |
| `make logs-api` | `docker compose logs -f api` | Logs de la API |
| `make logs-worker` | `docker compose logs -f worker` | Logs del worker |
| `make restart-worker` | `docker compose restart worker` | Necesario tras cambiar código del worker |
| `make reset` | `docker compose down -v` y `up --build -d` | **Borra la base de datos** y la crea de nuevo |

## Probar la carga

Eventos incluidos en los datos de ejemplo:

| Evento | `event_code` |
|---|---|
| Boda | `BSA20271` |
| Graduación | `GRAD2027` |
| XV años | `XVVAL27A` |
| Corporativo | `CORP2027` |

```bash
curl -F "file=@sample/csv/lote_01_boda.csv" -F "event_code=BSA20271" http://localhost:8000/api/guests/
```

Respuesta:

```json
{ "task_id": "…", "filename": "lote_01_boda.csv", "status": "PENDING" }
```

El avance se puede ver en los logs del worker:

```bash
docker compose logs -f worker
```

Ahí se ve el evento encontrado, el número de lotes y el resultado de cada uno.

En `sample/csv/` hay 10 archivos. `lote_05_mixto_valido.csv` mezcla varios eventos y `lote_06_con_errores_validacion.csv` trae errores a propósito. Si se carga dos veces el mismo archivo, la segunda vez sus filas se reportan como duplicadas.
