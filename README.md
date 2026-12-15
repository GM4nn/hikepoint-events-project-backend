# Hikepoint · Backend de eventos e invitados

API para consultar eventos e invitados y **cargar invitados en masa desde un archivo CSV**. El archivo se procesa en segundo plano, por lotes, y el avance se envía al navegador en tiempo real.

Frontend: [hikepoint-events-project-frontend](https://github.com/GM4nn/hikepoint-events-project-frontend)
## Qué hace

- Lista eventos y sus invitados, con paginación.
- Recibe un CSV de invitados para un evento y responde de inmediato con un `task_id`.
- Valida cada fila, inserta las correctas y reporta las rechazadas con su motivo.
- Publica el avance de cada lote por Server-Sent Events (SSE).

## Arquitectura

Despliegue en la nube: el frontend en Vercel y el backend en AWS (EKS, S3 y ECR).

- Frontend: https://hikepoint-events-project-frontend-554kkhe69.vercel.app
- API: http://a5403354b006d49a283d19da6644742e-2026803430.us-east-2.elb.amazonaws.com:8000/docs

![Diagrama de arquitectura](arquitectura.png)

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

# S3 (Garage) - claves de ejemplo, solo para desarrollo local
BOTO_URL=http://garage:3900
BOTO_REGION=garage
BUCKET_NAME=hikepoint
BOTO_ACCESS_KEY=GK1236ac990a07bdc65fa7b8d6
BOTO_SECRET_KEY=9f236604809fd7aa6e1cff2ac87a6014764265aa3f4eb1c8b609d8e4db9bdb87
```

### 3. Levantar los servicios

```bash
make up
```

La primera vez, PostgreSQL crea las tablas y carga datos de ejemplo desde `sample/sql/`. Garage se configura solo: crea el bucket y registra las claves del archivo `.env`.

### 4. Usar otras claves de Garage (opcional)

Las claves de ejemplo funcionan tal cual. Si se prefiere usar otras, se pueden generar con Garage mediante Docker:

```bash
docker exec garage /garage key create mi-llave
```

El comando muestra un **Key ID** y un **Secret key**. Se colocan en `BOTO_ACCESS_KEY` y `BOTO_SECRET_KEY` dentro de `.env`, y se aplica el cambio:


```bash
make up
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
