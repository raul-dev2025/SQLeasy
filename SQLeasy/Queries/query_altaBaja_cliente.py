# Inserción de los datos maestros del cliente
query_client = """
    INSERT INTO clients (name, address, industry, location, postal_code, email, notes, telephone, created, client_type, status)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, CURRENT_DATE, %s, %s)
    RETURNING id;
"""

update_client = """
    UPDATE clients
    SET
        name = %s,
        address = %s,
        industry = %s,
        location = %s,
        postal_code = %s,
        email = %s,
        notes = %s,
        telephone = %s,
        client_type = %s,
        status = %s
    WHERE id = %s
    RETURNING id;
"""

insert_client_onboarding = """
    INSERT INTO alta_cliente (client_id, tipo_servicio, num_documento, estado, fecha_alta, observaciones)
    VALUES (%s, %s, %s, %s, CURRENT_DATE, %s)
    ON CONFLICT (client_id) DO UPDATE SET
    tipo_servicio = EXCLUDED.tipo_servicio,
    num_documento = EXCLUDED.num_documento,
    estado = EXCLUDED.estado,
    fecha_alta = CURRENT_DATE,
    observaciones = EXCLUDED.observaciones
    RETURNING id;
"""

existing_client = """
    SELECT id
    FROM clients
    WHERE name = %s OR email = %s;
"""
