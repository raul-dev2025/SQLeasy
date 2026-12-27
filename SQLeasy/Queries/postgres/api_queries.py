# -*- coding: utf-8 -*-
# Copyright (c) 2026 Raúl Vílchez Ruiz <raulmicrosistemas@gmail.com>
# Distributed under the terms of the MIT License.
# See LICENSE file in the project root for full license information.

# Comprobar el id del cliente
check_name = """
  SELECT id
  FROM clients
  WHERE LOWER(TRIM(name)) = LOWER(TRIM(%s))
"""

# //////////////////////// ALTAS ////////////////////////////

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

# //////////////////////// BAJAS ////////////////////////////

# DESACTIVA EL ESTADO DE CLIENTE
api_status = """
    UPDATE clients
    SET status = FALSE
    WHERE id = %s
    RETURNING id;
"""

api_baja = """
    UPDATE alta_cliente
    SET estado = 'finalizado'
    WHERE client_id = %s
    RETURNING client_id, estado;
"""

# DESACTIVA/Anula el contrato IGUALA
api_cancel = """
    UPDATE iguala
    SET
      status = FALSE,
      fecha_actualizacion = CURRENT_DATE
    WHERE client_id = %s AND status = TRUE;
"""

# Inserta el REGISTRO en la tabla de BAJAS
api_offboarding = """
    INSERT INTO baja_cliente (client_id, num_documento, motivo, observaciones)
    VALUES (%s, %s, %s, %s)
    ON CONFLICT (client_id) DO UPDATE SET
    num_documento = EXCLUDED.num_documento,
    motivo = EXCLUDED.motivo,
    fecha = EXCLUDED.fecha,
    observaciones = EXCLUDED.observaciones    
    RETURNING id;
"""

api_doc = """
  select num_documento, observaciones
  from alta_cliente
  WHERE client_id = %s
"""

show_down = """
  SELECT *
  FROM clients
  WHERE id = %s
"""