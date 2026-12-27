# -*- coding: utf-8 -*-
# Copyright (c) 2026 Raúl Vílchez Ruiz <raulmicrosistemas@gmail.com>
# Distributed under the terms of the MIT License.
# See LICENSE file in the project root for full license information.
import db_session, cli_app, io_ops, db_ops, error_handlers
import knownQueries as sql_strings

def id_resolution(connection):
  """
  Resolves a unique client `id` from `clients` by case-insensitive `name`.
  Raises ValueError if the name is empty, not found, or ambiguous.
  """
  print("Introduzca el nombre del cliente, para iniciar el proceso de Baja:")
  name = cli_app.prompt_user()

  normalized_name = name.strip() if isinstance(name, str) else ""

  if not normalized_name:
    raise ValueError("El nombre no puede estar vacio")
  
  if connection is None:
    raise RuntimeError("No hay conexión a la BD activa.")

  results = db_ops.read_query(connection, sql_strings.get_id, (normalized_name,))

  if not results:
    raise ValueError(f"No se encontró ningún cliente con nombre {normalized_name}")

  matched_ids = [row[0] for row in results if row]
  if len(matched_ids) > 1:
    raise ValueError(
      f"Se encontraron multiples clientes para {normalized_name!r}: "
      f"ids={matched_ids}."
    )

  return matched_ids[0], normalized_name

def update_client_from_id(client_id):
  """
  Descripción corta de la función.
  """
  if not isinstance(client_id, int) or isinstance(client_id, bool) or client_id <= 0:
    raise ValueError("El id de cliente debe ser un entero positivo.")

  return (sql_strings.api_status, (client_id,))

def update_alta_client_from_id(client_id):
  """
  Descripción corta de la función.
  """
  if not isinstance(client_id, int) or isinstance(client_id, bool) or client_id <= 0:
    raise ValueError("El id de cliente debe ser un entero positivo.")

  return (sql_strings.api_baja, (client_id,))

def retrieve_onboarding_data(client_id):
  """
  Descripción corta de la función.
  """
  if not isinstance(client_id, int) or isinstance(client_id, bool) or client_id <= 0:
    raise ValueError("El id de cliente debe ser un entero positivo.")

  return (sql_strings.api_doc, (client_id,))

def collect_offboarding_data(connection, client_id, client_name):
  """
  Obtiene datos de alta, edita la plantilla de baja y devuelve los campos validados.
  """
  sql, params =  retrieve_onboarding_data(client_id)
  results = db_ops.read_query(connection, sql, params)
  
  if not results:
    raise ValueError(f"No se encontraron datos de alta para client_id={client_id}.")

  row = results[0]
  if isinstance(row, dict):
    raw_doc = row.get("num_documento")
    raw_obs = row.get("observaciones")
  else:
    if len(row) < 2:
      raise ValueError(
        f"Fila inesperada en retrieve_onboarding_data para client_id={client_id}."
      )
    raw_doc, raw_obs = row[0], row[1]

  num_documento = "" if raw_doc is None else str(raw_doc).strip()
  if not num_documento:
    raise ValueError(f"Nº documento vacio par {client_id}.")

  buf = []
  if raw_obs is not None:
    if isinstance(raw_obs, (list, tuple)):
      buf.extend(item for item in raw_obs if item is not None and str(item).strip())
    elif str(raw_obs).strip():
      buf.append(str(raw_obs).strip())

  filepath = 'SQLeasy/Tuplas/pymes.py'
  io_ops.write_offboarding_template(filepath, client_name, buf)
  io_ops.open_in_editor(filepath)
  edited = io_ops.read_offboarding_template(filepath)

  return num_documento, edited["motivo"], edited["observaciones"]

def do_transaction_query():
  """
  Ejecuta el lote atómico de baja sobre `clients` y `alta_cliente`.
  Delega el manejo de errores al llamador.
  """
  connection = db_session.active_connection
  if connection is None:
    raise RuntimeError("No hay conexión a la BD activa.")

  client_id, client_name = id_resolution(connection)
  num_documento, motivo, observaciones = collect_offboarding_data(
    connection, client_id, client_name
  )
  cli_updated = update_client_from_id(client_id)
  alta_updated = update_alta_client_from_id(client_id)
  baja_inserted = (
    sql_strings.api_off, (client_id,
    num_documento, motivo, observaciones),
  )

  operations = [cli_updated, alta_updated, baja_inserted]
  result = db_ops.execute_atomic_queries(connection, operations)

  if not result or len(result) != len(operations) or any(count <=0 for count in result):
    print(f"Impresion del error {result}")
    raise RuntimeError(f"Actualización incompleta en proceso de baja: {result}")

  return result

# TODO: desacoplar psycopg2 hacia una capa neutra y revisar acoplamiento a FreeCC / knownQueries y contrato de filas/transacciones
def launch_client_offboarding():
  """
  Ejecuta el caso base de baja de cliente y gestiona errores de consola.
  """
  try:    
    affected_rows =  do_transaction_query()
    print(f"Proceso de Baja completado (filas afectadas: {affected_rows}).")
  except (KeyboardInterrupt, EOFError):
    print("\nOperación de baja cancelada por el usuario.")
    return
  except (ValueError, RuntimeError) as exc:
    print(f"Error en la baja del cliente {exc}")
    return
  except (error_handlers.DatabaseError) as err:
    print(f"Dababase Error, operación cancelada {err}")
    return
