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

  if isinstance(registro, (list, tuple)) and len(registro) == 1 and isinstance(registro[0], (list, tuple)):
    tupla = registro[0]
  else:
    tupla = registro
  
  if not isinstance(tupla, (list, tuple)):
    raise ValueError("El registro de entrada debe ser una tupla o lista de 14 elementos.")

  if len(tupla) != LONGITUD_TUPLA_ALTA:
    raise ValueError(
      f"Se esperaban {LONGITUD_TUPLA_ALTA} elementos en la tupla y se recibieron {len(tupla)}."
      )
  
  params_cliente = tuple(tupla[:INDICE_CORTE_ALTA])
  params_alta = tuple(tupla[INDICE_CORTE_ALTA:])
  return params_cliente, params_alta

def registrar_alta_cliente(connection, datos_cliente, datos_alta, client_id=None):
    """
    Formaliza el alta de un cliente (nuevo o existente) y registra la entrada
    en alta_cliente dentro de una misma transacción.
    """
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

