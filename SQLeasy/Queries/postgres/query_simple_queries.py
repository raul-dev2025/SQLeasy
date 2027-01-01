# All registers
all_registers = """
    SELECT *
    FROM {table_name}
"""

# Consulta un único registro
single_client = """
    SELECT *
    FROM {table_name}
    WHERE name = 'Tal Mengano DeFulanito'
"""

# Single mail
single_mail = """
    SELECT name, email
    FROM {table_name}
    WHERE name = 'Tal Mengano DeFulanito'
"""

# Mailing list
mailing_list = """
    SELECT name, email
    FROM {table_name}
"""

databases = """
    SELECT datname
    FROM pg_database
    WHERE datistemplate = false;
"""

user_databases = """
    SELECT datname
    FROM pg_database
    WHERE datistemplate = false
    AND datname NOT IN (
      'autoupdate',
      'mediaserver',
      'ong',
      'synosnmp',
      'synophoto',
      'video_metadata',
      'synoindex',
      'download',
      'mediaserver_ascii'
    )
    ORDER BY datname;
"""

# FILTERING DATABASES LIST, using SHOW DATABASES LIKE
#    SHOW {DATABASES | SCHEMAS}
#    [LIKE 'pattern' | WHERE expression]
# This shows all databases that start with 's'.
filtering = """
    SHOW DATABASES like 's%';
"""

# SHOW DATABASES
sel_scheme = """
    SELECT scheme_name
    FROM information_scheme.schemetab;
"""

# CURRENT DATABASE
# It will not show anythng if a database it's not chosen before.
currentDb = """
    SELECT DATABASE();
"""

# SHOW TABLES
# It will not show anythng if a database it's not chosen before.
show_tables = """
    SELECT table_name
    FROM information_schema.tables
    WHERE table_schema = 'public';
"""

show_table = """
  SELECT column_name, data_type
  FROM information_schema.columns
  WHERE table_schema = 'public' AND table_name = '{table_name}'
  ORDER BY ordinal_position;
"""

show_table_scheme = """
    SELECT column_name, data_type
    FROM information_schema.columns
    WHERE table_name = 'iguala';
"""

# query JOIN
join_table = """
    SELECT course.course_id, course.course_name, course.course_language, client.client_name, client.client_address
    FROM course
    JOIN client
    ON course.client = client.client_id
    WHERE course.in_school = FALSE;
"""

# Normaliza los campos vacíos con un marcador
pendientes = """
    SELECT
      id,
      name,
      CONCAT_WS(
        ', ',
        CASE WHEN LOWER(TRIM(address)) = 'pendiente' THEN 'address' END,
        CASE WHEN LOWER(TRIM(industry)) = 'pendiente' THEN 'industry' END,
        CASE WHEN LOWER(TRIM(location)) = 'pendiente' THEN 'location' END,
        CASE WHEN LOWER(TRIM(postal_code)) = 'pendiente' THEN 'postal_code' END,
        CASE WHEN LOWER(TRIM(email)) = 'pendiente' THEN 'email' END,
        CASE WHEN LOWER(TRIM(notes)) = 'pendiente' THEN 'notes' END,
        CASE WHEN LOWER(TRIM(telephone)) = 'pendiente' THEN 'telephone' END,
        CASE WHEN LOWER(TRIM(client_type)) = 'pendiente' THEN 'client_type' END
      ) AS campos_pendientes
    FROM {table_name}
    WHERE
      LOWER(TRIM(name)) = 'pendiente'
      OR LOWER(TRIM(address)) = 'pendiente'
      OR LOWER(TRIM(industry)) = 'pendiente'
      OR LOWER(TRIM(location)) = 'pendiente'
      OR LOWER(TRIM(postal_code)) = 'pendiente'
      OR LOWER(TRIM(email)) = 'pendiente'
      OR LOWER(TRIM(notes)) = 'pendiente'
      OR LOWER(TRIM(telephone)) = 'pendiente'
"""

# Qualified wildcard on a single table with alias
qualified_clients = """
    SELECT c.*
    FROM {table_name} c
    ORDER BY c.email
"""

# Consulta los campor de tabla contra la db
schema_query = """
    SELECT column_name
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = %s
    ORDER BY ordinal_position
"""

saldo_horas = """
  SELECT
      b.client_id,
      b.num_documento,
      b.tipo_bolsa,
      b.horas_compradas,
      COALESCE(b.horas_consumidas, 0) AS horas_consumidas,
      b.horas_compradas - COALESCE(b.horas_consumidas, 0) AS horas_restantes,
      b.fecha_caducidad,
      b.status
  FROM bolsa_horas b
  WHERE b.client_id = $1
  ORDER BY b.fecha_caducidad DESC, b.id DESC;
"""

# Baliza
debug_query = """
  SELECT current_database(), current_schema(), current_setting('search_path'), inet_server_addr(), inet_server_port();
"""

# Tabla HUB DE CLIENTE central para asociar cualquier tipo de servicio/contrato al cliente
client_hub_query = """
    WITH params AS (
        SELECT 69::int AS client_id
    ),
    movimientos AS (
        SELECT o.client_id, 'ofertas' AS tipo_documento, o.num_documento AS documento, o.offer_last_update AS fecha
        FROM offers o
        CROSS JOIN params p
        WHERE o.client_id = p.client_id AND o.offer_last_update >= CURRENT_TIMESTAMP - INTERVAL '3 months'

        UNION ALL

        SELECT a.client_id, 'alta_cliente' AS tipo_documento, a.num_documento AS documento, a.fecha_alta AS fecha
        FROM alta_cliente a
        CROSS JOIN params p
        WHERE a.client_id = p.client_id AND a.fecha_alta >= CURRENT_TIMESTAMP - INTERVAL '3 months'

        UNION ALL

        SELECT ig.client_id, 'igualas' AS tipo_documento, ig.num_documento AS documento, ig.fecha_inicio AS fecha
        FROM iguala ig
        CROSS JOIN params p
        WHERE ig.client_id = p.client_id AND ig.fecha_inicio >= CURRENT_TIMESTAMP - INTERVAL '3 months'

        UNION ALL

        SELECT b.client_id, 'bolsa_horas' AS tipo_documento, b.num_documento AS documento, b.fecha_actualizacion AS fecha
        FROM bolsa_horas b
        CROSS JOIN params p
        WHERE b.client_id = p.client_id AND b.fecha_actualizacion >= CURRENT_TIMESTAMP - INTERVAL '3 months'

        UNION ALL

        SELECT i.client_id, 'intervenciones' AS tipo_documento, i.num_documento AS documento, i.fecha_intervencion AS fecha
        FROM intervenciones i
        CROSS JOIN params p
        WHERE i.client_id = p.client_id AND i.fecha_intervencion >= CURRENT_TIMESTAMP - INTERVAL '3 months'

        UNION ALL

        SELECT u.client_id, 'urgencias' AS tipo_documento, u.num_documento AS documento, u.fecha_aviso AS fecha
        FROM urgencias u
        CROSS JOIN params p
        WHERE u.client_id = p.client_id AND u.fecha_aviso >= CURRENT_TIMESTAMP - INTERVAL '3 months'
    ),
    saldo_bolsas AS (
        SELECT
            b.client_id,
            SUM(b.horas_compradas - COALESCE(b.horas_consumidas, 0)) AS horas_restantes
        FROM bolsa_horas b
        CROSS JOIN params p
        WHERE b.client_id = p.client_id
        GROUP BY b.client_id
    )
    SELECT
        c.id AS client_id,
        c.name AS cliente,
        'ultimos_3_meses' AS trimestre,
        m.tipo_documento,
        MAX(m.fecha) AS ultima_fecha,
        STRING_AGG(DISTINCT m.documento, ', ' ORDER BY m.documento) AS documentos,
        CASE
            WHEN m.tipo_documento = 'bolsa_horas' THEN sb.horas_restantes
            ELSE NULL
        END AS horas_restantes
    FROM movimientos m
    JOIN clients c ON c.id = m.client_id
    LEFT JOIN saldo_bolsas sb ON sb.client_id = c.id
    GROUP BY c.id, c.name, m.tipo_documento, sb.horas_restantes
    ORDER BY m.tipo_documento;
"""

row_counter = """
  SELECT count(*)
  FROM {table_name}
"""