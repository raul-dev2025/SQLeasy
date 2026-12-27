# -*- coding: utf-8 -*-
# Copyright (c) 2026 Raúl Vílchez Ruiz <raulmicrosistemas@gmail.com>
# Distributed under the terms of the MIT License.
# See LICENSE file in the project root for full license information.
import re
from error_handlers import handle_pg_error
from Queries.postgres import api_queries as onboarding_query
import knownQueries as sql_strings

ONBOARDING_TUPLE_LENGTH = 14
ONBOARDING_SPLIT_INDEX = 10
POSTAL_CODE_RE = re.compile(r"^\d{5}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_SEPARATOR_RE = re.compile(r"[.\-]+")
MULTI_SPACE_RE = re.compile(r"\s+")

ONBOARDING_TEMPLATE_KEYS = (
    "name",
    "address",
    "industry",
    "location",
    "postal_code",
    "email",
    "notes",
    "telephone",
    "client_type",
    "tipo_servicio",
    "num_documento",
    "observaciones",
)


# TODO: auditar acoplamientos a Queries.api_queries / onboarding_query y knownQueries; definir contrato de RETURNING/ID en INSERT y UPDATE.

def build_onboarding_template():
  """
  Builds and returns the onboarding template string with empty fields
  and lightweight help comments from `query_messages`.
  """
  lines =  [sql_strings.onboarding.strip(), "{"]
  for key in ONBOARDING_TEMPLATE_KEYS:
    lines.append(f'    "{key}": "",')
  lines.append("}")
  return "\n".join(lines) + "\n"

def parse_onboarding_input(raw_data):
  """
  Validates a raw onboarding dictionary against the required 12 template keys
  and enforces strict non-empty values for every field.
  """
  if not isinstance(raw_data, dict):
    raise ValueError(
      f"Onboarding input must be a dict, got {type(raw_data).__name__},"
    )
  expected_keys = set (ONBOARDING_TEMPLATE_KEYS)
  actual_keys = set(raw_data.keys())

  missing_keys = sorted(expected_keys -actual_keys)
  extra_keys = sorted(actual_keys - expected_keys)
  if missing_keys or extra_keys:
    details = []
    if missing_keys:
      details.append(f"missing={missing_keys}")
    if extra_keys:
      details.append(f"unexpected={extra_keys}")
    raise ValueError(
      f"Onboarding input keys mismatch ({', '.join(details)})."
    )

  for key in ONBOARDING_TEMPLATE_KEYS:
    value = raw_data[key]
    if value is None:
      raise ValueError(f"Field {key!r} cannot be None.")
    if isinstance(value, str) and not value.strip():
      raise ValueError(f"Field {key!r} cannot be Empty.")

  return dict(raw_data)

def normalize_onboarding_data(data):
  """
  Normalizes and validates a parsed onboarding dictionary and returns
  the 14-element tuple expected by `prepare_onboarding_data`.
  """
  name = str(data["name"]).strip()
  address = str(data["address"]).strip()
  industry = str(data["industry"]).strip().lower()
  location = str(data["location"]).strip().lower()

  postal_code = str(data["postal_code"]).strip()
  if not POSTAL_CODE_RE.match(postal_code):
    raise ValueError(
      f"Field 'postal_code' must be a 5-digit string, got {postal_code!r}."
    )

  email = str(data["email"]).strip().lower()
  if not EMAIL_RE.match(email):
    raise ValueError(
      f"Field 'email' has an invalid format: {email!r}."
    )

  notes = str(data["notes"]).strip()

  cleaned_phone = PHONE_SEPARATOR_RE.sub(" ", str(data["telephone"]).strip())
  telephone = MULTI_SPACE_RE.sub(" ", cleaned_phone).strip()
  phone_digits = [part for part in telephone.split(" ") if part]
  if not phone_digits or not all(part.isdigit() for part in phone_digits):
    raise ValueError(
      f"Field 'telephone' must contain valid digits, got {data['telephone']!r}."
    )
  if len(telephone) > 20:
    raise ValueError(
      f"Field 'telephone' exceeds 20 characters ({len(telephone)})."
    )

  client_type = str(data["client_type"]).strip().lower()
  status = True

  tipo_servicio = str(data["tipo_servicio"]).strip()
  num_documento = str(data["num_documento"]).strip()
  estado = str(data.get("estado", "activo")).strip().lower()
  observaciones = str(data["observaciones"]).strip()

  return (
      name,
      address,
      industry,
      location,
      postal_code,
      email,
      notes,
      telephone,
      client_type,
      status,
      tipo_servicio,
      num_documento,
      estado,
      observaciones,
  )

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
          f"Expected {ONBOARDING_TUPLE_LENGTH} elements in record, got {len(record_tuple)}."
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
        existing_client_id = find_existing_client_id(cursor, client_params)

        if existing_client_id is not None:
            last_sql = onboarding_query.update_client
            last_params = (*client_params, existing_client_id)
            cursor.execute(last_sql, last_params)
            client_row = cursor.fetchone()
            if not client_row:
                raise ValueError(f"No client found with id={existing_client_id}.")
            resolved_client_id = client_row[0]
        else:
            last_sql = getattr(
              onboarding_query, "insert_client", onboarding_query.query_client
            )
            last_params = client_params
            resolved_client_id = insert_client(cursor, client_params)

        last_sql = onboarding_query.insert_client_onboarding
        last_params = (resolved_client_id, *tuple(onboarding_params))
        onboarding_id = insert_client_onboarding_record(
            cursor, resolved_client_id, onboarding_params
        )

        connection.commit()
        return {
            "success": True,
            "client_id": resolved_client_id,
            "onboarding_id": onboarding_id,
        }
    except ValueError:
      connection.rollback()
      raise
    except Exception as exc:
        diagnostics = handle_pg_error(
            exc,
            connection=connection,
            sql=last_sql,
            val=last_params,
            rollback=True,
        )
        raise RuntimeError(f"Client onboarding failed -> {diagnostics}") from exc

    finally:
        cursor.close()

