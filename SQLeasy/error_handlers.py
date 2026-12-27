# -*- coding: utf-8 -*-
# Copyright (c) 2026 Raúl Vílchez Ruiz <raulmicrosistemas@gmail.com>
# Distributed under the terms of the MIT License.
# See LICENSE file in the project root for full license information.

import re, psycopg2


def _safe_rollback(connection):
  """Safely roll back an aborted or failed transaction on the active connection.

    Args:
        connection: A psycopg2 connection object, None, or an already closed
            connection without an active transaction.
    """
  if connection is not None:
    try:
      connection.rollback()
    except Exception:
      pass

def _extract_max_length(err):
  """Extract the maximum allowed length N from a character varying(N) or varchar(N) error.

  Args:
      err: Exception instance or error message containing the length limit.

  Returns:
      int | None: The extracted length limit as an integer, or None if not found.
  """
  if err is None:
    return None

  match = re.search(r"\b(?:character varying|varchar)\s*\(\s*(\d+)\s*\)", str(err), re.IGNORECASE)
  if match:
    return int(match.group(1))

  return None

def _find_length_overflow(sql, val, max_length):
  if not sql or val is None or max_length is None:
    return None

  match = re.search(r"\bINSERT\s+INTO\s+\S+\s*\(([^)]+)\)", sql, re.IGNORECASE)
  if not match:
    return None

  columns = [col.strip().strip('"') for col in match.group(1).split(",")]
  name_idx = next(
      (idx for idx, col in enumerate(columns) if col.lower() == "name"),
      None,
  )

  if isinstance(val, (list, tuple)) and val and isinstance(val[0], (list, tuple)):
    rows = val
  elif isinstance(val, (list, tuple)):
    rows = [val]
  else:
    return None

  for row_idx, row in enumerate(rows, start=1):
    row_name = row[name_idx] if name_idx is not None and name_idx < len(row) else None
    for col_name, value in zip(columns, row):
      if isinstance(value, str) and len(value) > max_length:
        return {
            "column": col_name,
            "row": row_idx,
            "name": row_name,
            "length": len(value),
            "max_length": max_length,
        }

  return None

def _format_data_error(err, sql=None, val=None):
  base_msg = str(err).strip()
  max_length = _extract_max_length(base_msg)
  first = _find_length_overflow(sql, val, max_length) if max_length is not None else None

  if not first:
    if max_length is not None:
      return f"DataError (max length {max_length})\nOriginal error: {base_msg}"
    return base_msg

  row_label = f"row {first['row']}"
  if first.get("name"):
    row_label += f" [name='{first['name']}']"

  detail = (
      f"{row_label} - column '{first['column']}': "
      f"length {first['length']} > max {first['max_length']}"
  )
  return f"DataError length overflow:\n{detail}\nOriginal error: {base_msg}"

def handle_pg_error(err, connection=None, sql=None, val=None, rollback=True):
  """Handle psycopg2 exceptions centrally and return a clear diagnostic message.

  Classifies psycopg2 exceptions from most specific to most general:
  - psycopg2.DataError: Delegates to _format_data_error() for length overflow diagnostics.
  - psycopg2.IntegrityError: Reports constraint violations (unique, foreign key, NOT NULL, etc.).
  - psycopg2.ProgrammingError: Reports SQL syntax, missing object, or parameter mismatches.
  - psycopg2.OperationalError: Reports connection, network, or server-level issues.
  - psycopg2.InterfaceError: Reports misuse of the connection or cursor interface.
  - psycopg2.DatabaseError / psycopg2.Error: Reports general database or PostgreSQL errors.

  Args:
      err: The raised exception instance.
      connection: Optional psycopg2 connection used for transaction rollback.
      sql: Optional SQL statement for diagnostic context.
      val: Optional parameter values for diagnostic context.
      rollback: Whether to roll back the transaction safely before formatting the error.

  Returns:
      str: Clear diagnostic summary for logging or error reporting.
    """
  if rollback:
    _safe_rollback(connection)

  detail = str(err).strip() if err is not None else ""

  if isinstance(err, psycopg2.DataError):
    return _format_data_error(err, sql=sql, val=val)
  if isinstance(err, psycopg2.IntegrityError):
    return f"IntegrityError (constraint overflow): {detail}"
  if isinstance(err, psycopg2.ProgrammingError):
    return f"ProgrammingError (SQL or schema issue): {detail}"
  if isinstance(err, psycopg2.OperationalError):
    return f"OperationalError (connection or server issue): {detail}"
  if isinstance(err, psycopg2.InterfaceError):
    return f"InterfaceError (connection or cursor usage): {detail}"
  if isinstance(err, psycopg2.DatabaseError):
    return f"DatabaseError: {detail}"
  if isinstance(err, psycopg2.Error):
    return f"PostgreSQL Error: {detail}"

  return f"Unexpected Error ({type(err).__name__}): {detail}"


# TODO: desacoplar psycopg2 y extraer helpers por motor (clasificación de errores, rollback y detección de longitud máxima / soporte MySQL).

# TODO: revisar en client_offboarding launch_client_offboarding()
  class DatabaseError(Exception): pass