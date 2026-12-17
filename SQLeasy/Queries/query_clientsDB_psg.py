# Tabla principal de CLIENTES y datos de contacto
create_clients_table = """
    CREATE TABLE clients(
      id SERIAL PRIMARY KEY,
      name VARCHAR(100) NOT NULL,
      address VARCHAR(100) NOT NULL,
      industry VARCHAR(40),
      location VARCHAR(40),
      postal_code VARCHAR(10),
      email VARCHAR(100),
      notes VARCHAR(500),
      telephone VARCHAR(20),
      created TIMESTAMP NOT NULL,
      client_type VARCHAR(30),
      status BOOLEAN NOT NULL DEFAULT FALSE
    );
"""

# Tabla del catálogo de PRODUCTOS
create_products_table = """
    CREATE TABLE products(
      id SERIAL PRIMARY KEY,
      product_name VARCHAR(40) NOT NULL,
      product_sku_num VARCHAR(20) NOT NULL,
      product_description VARCHAR(60) NOT NULL,
      product_price decimal,
      product_discount INT,
      product_tax INT,
      product_pvp decimal,
      product_last_update TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
      status BOOLEAN NOT NULL DEFAULT FALSE
    );
"""

# Tabla de SERVICIOS disponibles
create_services_table = """
    CREATE TABLE services(
      id SERIAL PRIMARY KEY,
      service_name VARCHAR(40) NOT NULL,
      product_sku_num VARCHAR(20) NOT NULL,
      service_description VARCHAR(60) NOT NULL,
      service_price decimal,
      service_discount INT,
      service_tax INT,
      service_pvp decimal,
      service_last_update TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
      status BOOLEAN NOT NULL DEFAULT FALSE
    );
"""

# Tabla de OFERTAS comerciales vinculadas a clientes
create_offers_table = """
    CREATE TABLE offers(
      id SERIAL PRIMARY KEY,
      client_id INT DEFAULT NULL,
      num_documento VARCHAR(30) NOT NULL,
      resumen VARCHAR(120) NOT NULL,
      importe_total DECIMAL(10,2),
      offer_last_update TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
      status VARCHAR(20) NOT NULL DEFAULT 'pendiente' CHECK (status IN ('pendiente', 'entregada', 'aceptada', 'rechazada')),
      FOREIGN KEY (client_id) REFERENCES clients(id) ON DELETE SET NULL
    );
"""

# Tabla de control de BOLSA DE HORAS y consumo de saldo
create_hourly_pool_table = """
    CREATE TABLE bolsa_horas (
      id SERIAL PRIMARY KEY,
      client_id INT NOT NULL,
      num_documento VARCHAR(30) NOT NULL,
      tipo_bolsa INT NOT NULL CHECK (tipo_bolsa IN (10, 25, 50, 100)),
      horas_compradas NUMERIC(6,2) NOT NULL,
      horas_consumidas NUMERIC(6,2) DEFAULT 0.00,
      fecha_caducidad DATE NOT NULL,
      status BOOLEAN DEFAULT FALSE,
      fecha_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY (client_id) REFERENCES clients(id) ON DELETE CASCADE
    );
"""

# ALTA CLIENTE
create_client_onboarding = """
    CREATE TABLE alta_cliente (
    id SERIAL PRIMARY KEY,
    client_id INT NOT NULL,
    num_documento VARCHAR(60) NOT NULL,
    tipo_servicio VARCHAR(30) NOT NULL,
    estado VARCHAR(20) DEFAULT 'activo' CHECK (estado IN ('activo', 'pausado', 'finalizado', 'renovado')),
    fecha_alta TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    observaciones TEXT,
    FOREIGN KEY (client_id) REFERENCES clients(id) ON DELETE CASCADE
    );
"""

# Tabla de INTERVENCIONES vinculadas a clientes y contratos
create_interventions_table = """
    CREATE TABLE intervenciones (
      id SERIAL PRIMARY KEY,
      client_id INT NOT NULL,
      contrato_cliente_id INT DEFAULT NULL,
      num_documento VARCHAR(30) NOT NULL,
      tipo_actuacion VARCHAR(30) CHECK (tipo_actuacion IN ('presencial', 'remota')),
      fecha_intervencion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
      descripcion TEXT NOT NULL,
      horas_reales_invertidas NUMERIC(5,2) NOT NULL,
      horas_descontadas_o_facturadas NUMERIC(5,2) NOT NULL,
      es_exceso BOOLEAN DEFAULT FALSE,
      status BOOLEAN NOT NULL DEFAULT FALSE,
      FOREIGN KEY (client_id) REFERENCES clients(id) ON DELETE CASCADE,
      FOREIGN KEY (contrato_cliente_id) REFERENCES alta_cliente(id) ON DELETE SET NULL
    );
"""

# Tabla de IGUALAS / contratos recurrentes de soporte
create_retainer_table = """
    CREATE TABLE iguala (
      id SERIAL PRIMARY KEY,
      client_id INT NOT NULL,
      num_documento VARCHAR(30) NOT NULL,
      modalidad VARCHAR(30) NOT NULL CHECK (modalidad IN ('mensual', 'trimestral', 'anual')),
      fecha_inicio DATE NOT NULL,
      fecha_fin DATE DEFAULT NULL,
      horas_incluidas NUMERIC(6,2) NOT NULL,
      horas_consumidas_periodo NUMERIC(6,2) DEFAULT 0.00,
      status BOOLEAN DEFAULT TRUE,
      fecha_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY (client_id) REFERENCES clients(id) ON DELETE CASCADE
    );
"""

# Tabla de gestión de avisos y URGENCIAS prioritarias
create_emergencies_table = """
    CREATE TABLE urgencias (
      id SERIAL PRIMARY KEY,
      client_id INT NOT NULL,
      num_documento VARCHAR(30) NOT NULL,
      intervencion_id INT DEFAULT NULL,
      fecha_aviso TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      nivel_prioridad VARCHAR(20) CHECK (nivel_prioridad IN ('Alta', 'Critica', 'Urgente')),
      descripcion_incidencia TEXT NOT NULL,
      tiempo_respuesta_minutos INT,
      resuelta BOOLEAN DEFAULT FALSE,
      FOREIGN KEY (client_id) REFERENCES clients(id) ON DELETE CASCADE,
      FOREIGN KEY (intervencion_id) REFERENCES intervenciones(id) ON DELETE SET NULL
    );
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

# BAJA CLIENTE
create_client_offboarding = """
    CREATE TABLE baja_cliente (
      id SERIAL PRIMARY KEY,
      client_id INT NOT NULL,
      num_documento VARCHAR(60) NOT NULL,
      fecha TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
      motivo VARCHAR(120) NOT NULL,
      cuotas_pendiente NUMERIC(10, 2) NOT NULL DEFAULT 0.00,
      observaciones TEXT,
      FOREIGN KEY (client_id) REFERENCES clients(id) ON DELETE RESTRICT
    );
"""