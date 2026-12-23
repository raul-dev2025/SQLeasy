
# Comprobar el id del cliente
check_name = """
  SELECT id
  FROM clients
  WHERE LOWER(TRIM(name)) = LOWER(TRIM(%s))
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
        fecha_actualizacion = CURRENT_TIMESTAMP
    WHERE client_id = %s AND status = TRUE;
"""

# Inserta el REGISTRO en la tabla de BAJAS
api_offboarding = """
    INSERT INTO baja_cliente (client_id, num_documento, motivo, cuotas_pendiente, observaciones)
    VALUES (%s, %s, %s, %s, %s)
    RETURNING id;
"""

api_doc = """
  select num_documento
  from alta_cliente
  WHERE client_id = %s
"""

show_down = """
  SELECT *
  FROM clients
  WHERE id = %s
"""