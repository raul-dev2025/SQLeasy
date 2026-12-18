# DEFAULT QUERY
all_registers = """
    SELECT *
    FROM clients_aux
"""

# Consulta un único registro
single_client = """
    SELECT *
    FROM clients
    WHERE name = 'Tal Mengano DeFulanito'
"""

# Single mail
single_mail = """
    SELECT name, email
    FROM clients
    WHERE name = 'Tal Mengano DeFulanito'
"""

# Mailing list
mailing_list = """
    SELECT name, email
    FROM clients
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
    FROM clients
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
    FROM clients c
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