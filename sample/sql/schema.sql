-- ============================================================================
-- Prueba Técnica Fullstack (Nivel Intermedio)
-- Esquema de Base de Datos PostgreSQL (Tablas: event, guest, guest_tickets)
-- ============================================================================
-- Nota técnica:
-- Este esquema se extrajo del modelo de producción conservando las columnas,
-- restricciones e índices de las tablas event, guest y guest_tickets.
-- Para que el entorno de la prueba sea autocontenido, se omitieron las llaves
-- foráneas hacia tablas externas (client, studio y ticket_type) y se permitió
-- NULL en guest_tickets.ticket_type_id.
-- ============================================================================

CREATE SCHEMA IF NOT EXISTS public;

-- Limpieza opcional para re-ejecución limpia
DROP TABLE IF EXISTS public.guest_tickets CASCADE;
DROP TABLE IF EXISTS public.guest CASCADE;
DROP TABLE IF EXISTS public."event" CASCADE;

-- ----------------------------------------------------------------------------
-- 1. Tabla: public."event"
-- ----------------------------------------------------------------------------
CREATE TABLE public."event" (
    id uuid NOT NULL,
    created_at timestamptz DEFAULT now() NOT NULL,
    updated_at timestamptz DEFAULT now() NOT NULL,
    is_active bool DEFAULT true NOT NULL,
    "name" varchar(255) NOT NULL,
    subtitle varchar(255) NULL,
    "type" varchar(20) NOT NULL,
    status varchar(20) NOT NULL,
    start_date date NOT NULL,
    start_time time NOT NULL,
    end_date date NOT NULL,
    end_time time NOT NULL,
    venue varchar(255) NOT NULL,
    city varchar(120) NOT NULL,
    guests int4 NULL,
    initial_budget numeric(24, 2) NULL,
    dress_code varchar(120) NOT NULL,
    confirmation_deadline date NULL,
    accent_color varchar(7) NOT NULL,
    cover_image varchar(500) NOT NULL,
    client_id uuid NULL,
    studio_id uuid NOT NULL,
    event_code varchar(8) NOT NULL,
    CONSTRAINT event_budget_not_negative CHECK (
        (initial_budget IS NULL) OR (initial_budget >= (0)::numeric)
    ),
    CONSTRAINT event_ends_after_start CHECK (
        (end_date > start_date) OR ((end_date = start_date) AND (end_time > start_time))
    ),
    CONSTRAINT event_event_code_key UNIQUE (event_code),
    CONSTRAINT event_guests_check CHECK (guests >= 0),
    CONSTRAINT event_pkey PRIMARY KEY (id)
);

CREATE INDEX event_client_id_c82b0198 ON public."event" USING btree (client_id);
CREATE INDEX event_studio_id_ee451708 ON public."event" USING btree (studio_id);

-- ----------------------------------------------------------------------------
-- 2. Tabla: public.guest
-- ----------------------------------------------------------------------------
CREATE TABLE public.guest (
    created_at timestamptz DEFAULT now() NOT NULL,
    updated_at timestamptz NULL,
    id uuid NOT NULL,
    guest_name varchar NOT NULL,
    "label" varchar NULL,
    is_graduate bool NULL,
    party_size int4 DEFAULT 1 NOT NULL,
    code varchar NOT NULL,
    rsvp_status varchar DEFAULT 'PENDING'::character varying NOT NULL,
    event_id uuid NOT NULL,
    CONSTRAINT guest_code_key UNIQUE (code),
    CONSTRAINT guest_id_event_id_key UNIQUE (id, event_id),
    CONSTRAINT guest_name_not_blank CHECK (length(TRIM(BOTH FROM guest_name)) > 0),
    CONSTRAINT guest_party_size_positive CHECK (party_size >= 1),
    CONSTRAINT guest_pkey PRIMARY KEY (id),
    CONSTRAINT guest_event_id_9d1e8c44_fk_event_id
        FOREIGN KEY (event_id) REFERENCES public."event"(id)
        ON DELETE CASCADE DEFERRABLE INITIALLY DEFERRED
);

CREATE INDEX guest_code_ceacd58a_like ON public.guest USING btree (code varchar_pattern_ops);
CREATE INDEX guest_event_id_9d1e8c44 ON public.guest USING btree (event_id);
CREATE UNIQUE INDEX guest_event_name_unique ON public.guest USING btree (
    event_id,
    lower(TRIM(BOTH FROM regexp_replace((guest_name)::text, '[ 	
]+'::text, ' '::text, 'g'::text)))
);

-- ----------------------------------------------------------------------------
-- 3. Tabla: public.guest_tickets
-- ----------------------------------------------------------------------------
CREATE TABLE public.guest_tickets (
    created_at timestamptz DEFAULT now() NOT NULL,
    updated_at timestamptz NULL,
    ticket_id uuid NOT NULL,
    ticket_status varchar DEFAULT 'PENDING'::character varying NOT NULL,
    number_of_seats int4 DEFAULT 1 NOT NULL,
    guest_id uuid NOT NULL,
    ticket_type_id uuid NULL,
    ticket_code varchar NOT NULL,
    sale_price numeric(20, 2) NULL,
    CONSTRAINT guest_tickets_pkey PRIMARY KEY (ticket_id),
    CONSTRAINT guest_tickets_ticket_code_key UNIQUE (ticket_code),
    CONSTRAINT guest_tickets_seats_positive CHECK (number_of_seats >= 1),
    CONSTRAINT guest_tickets_guest_id_073bc879_fk_guest_id
        FOREIGN KEY (guest_id) REFERENCES public.guest(id)
        ON DELETE CASCADE DEFERRABLE INITIALLY DEFERRED
);

CREATE INDEX guest_tickets_guest_id_073bc879 ON public.guest_tickets USING btree (guest_id);
CREATE INDEX guest_tickets_ticket_type_id_09bb44f9 ON public.guest_tickets USING btree (ticket_type_id);
