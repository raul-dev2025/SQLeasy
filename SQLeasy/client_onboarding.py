from pg_errors import handle_pg_error
import query_alta_cliente as onboarding_query

ONBOARDING_TUPLE_LENGTH = 14
ONBOARDING_SPLIT_INDEX = 10


def find_existing_client_id(cursor, client_params):
  """
  Searches `clients` by `name` or `email` from `client_params` and resolves
  whether the client is new (`None`), uniquely matched (`int`), or ambiguous.
  """
  client_name = client_params[0]
  client_email = client_params[5]

  cursor.execute(onboarding_query.existing_client, (client_name, client_email))
  matched_rows = cursor.fetchall()
  matched_ids = [row[0] for row in matched_rows]

  if not matched_ids:
    return None

  if len(matched_ids) > 1:
    raise ValueError(
      f"Multiple matching clients found for name={client_name!r} or "
      f"email={client_email!r}: matching ids={matched_ids}."
    )

  return matched_ids[0]  

def prepare_onboarding_data(record):
  """
  Extracts and validates a 14-element tuple and splits it into the
  corresponding parameters for `clients` (10) and `alta_cliente` (4).
  """
  if (
      isinstance(record, (list, tuple))
      and len(record) == 1
      and isinstance(record[0], (list, tuple))
  ):
      record_tuple = record[0]
  else:
      record_tuple = record

  if not isinstance(record_tuple, (list, tuple)):
      raise ValueError("Input record must be a 14-element tuple or list.")

  if len(record_tuple) != ONBOARDING_TUPLE_LENGTH:
      raise ValueError(
          f"Expected {ONBOARDING_TUPLE_LENGTH} elements in tuple, got {len(record_tuple)}."
      )

  client_params = tuple(record_tuple[:ONBOARDING_SPLIT_INDEX])
  onboarding_params = tuple(record_tuple[ONBOARDING_SPLIT_INDEX:])
  return client_params, onboarding_params

def insert_client(cursor, client_params):
  """
  Inserts a new client into `clients` using `query_client` and returns
  the generated `client_id`.
  """
  cursor.execute(onboarding_query.query_client, client_params)
  row = cursor.fetchone()
  if not row:
      raise RuntimeError("No `id` was returned when inserting the client.")
  return row[0]

def insert_client_onboarding_record(cursor, client_id, onboarding_params):
  """
  Inserts the service onboarding record into `alta_cliente` using
  `insert_client_onboarding` and returns the generated `alta_id`.
  """
  params = (client_id, *tuple(onboarding_params))
  cursor.execute(onboarding_query.insert_client_onboarding, params)
  row = cursor.fetchone()
  if not row:
      raise RuntimeError("No `id` was returned when inserting the client onboarding record.")
  return row[0]

def register_client_onboarding(connection, record):
    """
    Registers a new or existing client and records the service onboarding entry
    in `alta_cliente` within a single atomic transaction.
    """
    client_params, onboarding_params = prepare_onboarding_data(record)
    cursor = connection.cursor()
    last_sql = None
    last_params = None

    try:
        parametros_cliente = (
            datos_cliente["name"],
            datos_cliente["address"],
            datos_cliente.get("industry"),
            datos_cliente.get("location"),
            datos_cliente.get("postal_code"),
            datos_cliente.get("email"),
            datos_cliente.get("notes"),
            datos_cliente.get("telephone"),
            datos_cliente.get("client_type"),
            datos_cliente.get("status", True),
        )

        if client_id is not None:
            last_sql = update_client
            last_params = (*parametros_cliente, client_id)
            cursor.execute(last_sql, last_params)
            fila_cliente = cursor.fetchone()
            if not fila_cliente:
                raise ValueError(f"No existe un cliente con id={client_id}")
            resolved_client_id = fila_cliente[0]
        else:
            last_sql = query_client
            last_params = parametros_cliente
            cursor.execute(last_sql, last_params)
            resolved_client_id = cursor.fetchone()[0]

        last_sql = insert_client_onboarding
        last_params = (
            resolved_client_id,
            datos_alta["tipo_servicio"],
            datos_alta["referencia"],
            datos_alta.get("estado", "activo"),
            datos_alta.get("observaciones"),
        )
        cursor.execute(last_sql, last_params)
        alta_id = cursor.fetchone()[0]

        connection.commit()
        return {
            "success": True,
            "client_id": resolved_client_id,
            "alta_id": alta_id,
        }

    except Exception as e:
        diagnostico = handle_pg_error(
            e,
            connection=connection,
            sql=last_sql,
            val=last_params,
            rollback=True,
        )
        raise RuntimeError(f"Error en el alta de cliente -> {diagnostico}") from e

    finally:
        cursor.close()

