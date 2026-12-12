-- ============================================================================
-- Prueba Técnica Fullstack (Nivel Intermedio)
-- Datos Iniciales (SEED) - Eventos de ejemplo e invitados base
-- ============================================================================
-- Ejecutar después de schema.sql
-- ============================================================================

BEGIN;

-- ----------------------------------------------------------------------------
-- Eventos de ejemplo (4 eventos activos de distintos tipos)
-- ----------------------------------------------------------------------------
INSERT INTO public."event" (
    id, created_at, updated_at, is_active, "name", subtitle, "type", status,
    start_date, start_time, end_date, end_time, venue, city, guests,
    initial_budget, dress_code, confirmation_deadline, accent_color,
    cover_image, client_id, studio_id, event_code
) VALUES
(
    '11111111-1111-4111-8111-111111111101',
    now(), now(), true,
    'Boda Sofía & Alejandro',
    'Celebración en Hacienda Los Arcos',
    'WEDDING', 'ACTIVE',
    '2027-04-17', '17:00:00', '2027-04-18', '02:00:00',
    'Hacienda Los Arcos', 'Querétaro', 180,
    450000.00, 'Etiqueta Rigurosa', '2027-03-20', '#C9A227',
    'https://example.com/covers/boda-sofia-alejandro.jpg',
    '22222222-2222-4222-8222-222222222201',
    '33333333-3333-4333-8333-333333333301',
    'BSA20271'
),
(
    '11111111-1111-4111-8111-111111111102',
    now(), now(), true,
    'Graduación Ingeniería 2027',
    'Generación 2023 - 2027',
    'GRADUATION', 'ACTIVE',
    '2027-06-12', '19:30:00', '2027-06-13', '03:00:00',
    'Centro de Congresos Querétaro', 'Querétaro', 350,
    780000.00, 'Formal', '2027-05-15', '#1E3A5F',
    'https://example.com/covers/graduacion-ing-2027.jpg',
    '22222222-2222-4222-8222-222222222202',
    '33333333-3333-4333-8333-333333333301',
    'GRAD2027'
),
(
    '11111111-1111-4111-8111-111111111103',
    now(), now(), true,
    'XV Años Valentina',
    'Noche de Estrellas',
    'XV', 'ACTIVE',
    '2027-08-21', '18:00:00', '2027-08-22', '01:30:00',
    'Salón Jardín San Miguel', 'San Miguel de Allende', 150,
    310000.00, 'Cóctel / Formal', '2027-07-25', '#9B5DE5',
    'https://example.com/covers/xv-valentina.jpg',
    '22222222-2222-4222-8222-222222222203',
    '33333333-3333-4333-8333-333333333301',
    'XVVAL27A'
),
(
    '11111111-1111-4111-8111-111111111104',
    now(), now(), true,
    'Cumbre Anual de Manufactura',
    'Innovación y Logística Industrial',
    'CORPORATE', 'ACTIVE',
    '2027-10-08', '08:30:00', '2027-10-08', '19:00:00',
    'Hotel Grand Fiesta Americana', 'Monterrey', 220,
    520000.00, 'Business Formal', '2027-09-25', '#0F766E',
    'https://example.com/covers/cumbre-manufactura.jpg',
    '22222222-2222-4222-8222-222222222204',
    '33333333-3333-4333-8333-333333333301',
    'CORP2027'
);

-- ----------------------------------------------------------------------------
-- Invitados y boletos iniciales (para validar visualización y detección de duplicados)
-- ----------------------------------------------------------------------------
INSERT INTO public.guest (
    id, created_at, updated_at, guest_name, "label", is_graduate,
    party_size, code, rsvp_status, event_id
) VALUES
(
    '44444444-4444-4444-8444-444444444401',
    now(), now(), 'Familia Mendoza Ruiz', 'Familia Novia', false,
    4, 'BSA-G0001', 'CONFIRMED', '11111111-1111-4111-8111-111111111101'
),
(
    '44444444-4444-4444-8444-444444444402',
    now(), now(), 'Carlos Eduardo Vega', 'Amigos Universidad', false,
    2, 'BSA-G0002', 'PENDING', '11111111-1111-4111-8111-111111111101'
),
(
    '44444444-4444-4444-8444-444444444403',
    now(), now(), 'Mariana Torres López', 'Graduado', true,
    5, 'GRAD-G0001', 'CONFIRMED', '11111111-1111-4111-8111-111111111102'
);

INSERT INTO public.guest_tickets (
    ticket_id, created_at, updated_at, ticket_status, number_of_seats,
    guest_id, ticket_type_id, ticket_code, sale_price
) VALUES
(
    '55555555-5555-4555-8555-555555555501',
    now(), now(), 'CONFIRMED', 4,
    '44444444-4444-4444-8444-444444444401', NULL, 'TKT-BSA-0001', 0.00
),
(
    '55555555-5555-4555-8555-555555555502',
    now(), now(), 'PENDING', 2,
    '44444444-4444-4444-8444-444444444402', NULL, 'TKT-BSA-0002', 0.00
),
(
    '55555555-5555-4555-8555-555555555503',
    now(), now(), 'CONFIRMED', 5,
    '44444444-4444-4444-8444-444444444403', NULL, 'TKT-GRAD-0001', 1250.00
);

COMMIT;
