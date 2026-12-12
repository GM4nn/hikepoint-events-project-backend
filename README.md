# EventsProject

API REST con Django REST Framework y PostgreSQL para gestionar eventos, invitados y boletos.

## Requisitos

- Docker Desktop (incluye Docker Compose)

## Configuración

Crea un archivo `.env` en la raíz:

```properties
POSTGRES_HOST=db
POSTGRES_DB=postgres
POSTGRES_USER=tu_usuario
POSTGRES_PASSWORD=tu_password
POSTGRES_PORT=5432
```

## Levantar el proyecto

```bash
make up
make migrate
```

## Comandos útiles

```bash
make logs
make down
make reset
```

## Servicios

| Servicio | Imagen | Puerto | Descripción |
|---|---|---|---|
| `db` | `postgres:18` | 5432 | Base de datos. En el primer arranque ejecuta `schema.sql` y `seed.sql` de `sample/sql/` |
| `api` | `EventsProject/Dockerfile` | 8000 | API en Django (servidor de desarrollo) |