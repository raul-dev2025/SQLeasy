# -*- coding: utf-8 -*-
# Copyright (c) 2026 Raúl Vílchez Ruiz <raulmicrosistemas@gmail.com>
# Distributed under the terms of the MIT License.
# See LICENSE file in the project root for full license information.
import re
import FreeCC_psg as FreeCC, knownQueries_psg as sql_strings
import db_session

def _extract_table_name(query):
  """Extract the table name from a simple SELECT * query on a single table."""
  if not query or not isinstance(query, str):
    return None

  normalized = " ".join(query.strip().lower().split())

  if " join " in f" {normalized} ":
    return None

  match = re.match(
    r"^select\s+\*\s+from\s+([a-zA-Z0-9_.\"]+)(?:\s+(?:where|group\s+by|order\s+by|limit)\b.*)?$",
    normalized,
  )
  if not match:
    return None

  raw_target = match.group(1).strip().rstrip(";")
  if "," in raw_target:
    return None

  table_part = raw_target.split(".")[-1].strip('"')
  return table_part or None

def _fetch_table_column_name(table_name):
  """Fetch column names for a table in positional order."""
  if not table_name or not isinstance(table_name, str):
    return None

  try:
    rows = FreeCC.read_query(db_session.active_connection, (table_name,))
  except Exception:
    return None

  if not rows:
    return None

  columns = [row[0] for row in rows if row]
  return columns or None

def _expand_wildcard_columns(connection, table_name):
  """
  Expand SELECT * column names from schema metadata for a single table.
  """
  if connection is None or not table_name or not isinstance(table_name, str):
    return None

  cleaned_table = table_name.strip()
  if not re.match(r"^[a-zA-Z_][a-zA-Z0-9_]*$", cleaned_table):
    return None

  safe_literal = cleaned_table.replace("'", "''")
  schema_query = sql_strings.get_fields.replace("%s", f"'{safe_literal}'", 1)

  try:
    results = FreeCC.read_query(connection, schema_query)
  except Exception:
    return None

  if not results:
    return None

  extracted_fields = [row[0] for row in results if row]
  return extracted_fields or None

def _extract_qualified_wildcard_target(query):
  """
  Resolve the real table name for a single-table `prefix.*` SELECT query.
  """
  if not query or not isinstance(query, str):
    return None

  normalized = " ".join(query.strip().split())
  lowered = normalized.lower()

  if re.search(r"\bjoin\b", lowered):
    return None

  match = re.match(
    r"^select\s+([a-zA-Z_][a-zA-Z0-9_]*)\.\*\s+from\s+(.+?)(?:\s+(?:where|group\s+by|order\s+by|limit)\b.*)?$",
    normalized,
    flags=re.IGNORECASE,
  )
  if not match:
    return None

  prefix = match.group(1).strip().lower()
  from_clause = match.group(2).strip().rstrip(";").strip()

  if "," in from_clause:
    return None

  from_match = re.match(
    r'^"?([a-zA-Z_][a-zA-Z0-9_]*(?:\."?[a-zA-Z_][a-zA-Z0-9_]*)?)"?(?:\s+(?:as\s+)?"?([a-zA-Z_][a-zA-Z0-9_]*)"?)?$',
    from_clause,
    flags=re.IGNORECASE,
  )
  if not from_match:
    return None

  raw_table = from_match.group(1)
  raw_alias = from_match.group(2)

  table_name = raw_table.split(".")[-1].strip('"')
  if not table_name:
    return None

  table_lower = table_name.lower()
  alias_lower = raw_alias.strip('"').lower() if raw_alias else None

  if alias_lower:
    return table_name if prefix == alias_lower or prefix == table_lower else None

  return table_name if prefix == table_lower else None

def _extract_final_select_projection(normalized):
  """
  PENDIENTE DE REFACTORIZAR. Dividir la función en bloques mas manejables!
  """
  if not normalized or not isinstance(normalized, str):
    return None

  lowered = normalized.lower()
  if not lowered.startswith(("select ", "with ")):
    return None

  depth = 0
  in_quotes = False
  last_select_end = None
  tokens = []

  i = 0
  n = len(normalized)
  while i < n:
    ch = normalized[i]

    if ch == "'":
      if in_quotes and i + 1 < n and normalized[i + 1] == "'":
        i += 2
        continue
      in_quotes = not in_quotes
      i += 1
      continue

    if in_quotes:
      i += 1
      continue

    if ch == "(":
      depth += 1
      i += 1
      continue
    if ch == ")":
      depth = max(0, depth - 1)
      i += 1
      continue

    if ch.isalpha() or ch == "_":
      start = i
      while i < n and (normalized[i].isalnum() or normalized[i] == "_"):
        i += 1
      word = normalized[start:i].lower()
      tokens.append((word, start, i, depth))
      continue

    i += 1

  if lowered.startswith("select "):
    for word, start, end, tok_depth in tokens:
      if word == "select" and tok_depth == 0 and start == 0:
        last_select_end = end
        break
    if last_select_end is None:
      return None
    for word, start, _, tok_depth in tokens:
      if word == "from" and tok_depth == 0 and start > last_select_end:
        proj = normalized[last_select_end:start].strip()
        return proj or None
    return None

  for word, _, end, tok_depth in tokens:
    if word == "select" and tok_depth == 0:
      last_select_end = end

  if last_select_end is None:
    return None

  for word, start, _, tok_depth in tokens:
    if word == "from" and tok_depth == 0 and start > last_select_end:
      proj = normalized[last_select_end:start].strip()
      return proj or None

  return None

def _extract_column_names(query):
  """
  Extract simple explicit column names from a SELECT ... FROM query.
  """
  if not query or not isinstance(query, str):
    return None

  normalized = " ".join(query.strip().split())
  projection = _extract_final_select_projection(normalized)
  if not projection:
    return None

  raw_items = _split_projection_items(projection)
  if not raw_items:
    return None

  resolved = []
  for item in raw_items:
    name = _resolve_projection_name(item)
    if not name:
      return None
    resolved.append(name)

  return resolved

def _resolve_projection_name(expr):
  """
  Resolve the output column name for a single SELECT projection item.
  """
  if not expr or not isinstance(expr, str):
    return None

  cleaned = " ".join(expr.strip().split())
  if not cleaned or "*" in cleaned:
    return None

  alias_match = re.search(
    r'^(?:.+?)\s+as\s+"?([a-zA-Z_][a-zA-Z0-9_]*)"?$',
    cleaned,
    flags=re.IGNORECASE,
  )
  if alias_match:
    return alias_match.group(1)

  if "(" in cleaned or ")" in cleaned or " " in cleaned:
    return None

  col_match = re.match(
    r'^(?:"?[a-zA-Z_][a-zA-Z0-9_]*"?\.)?"?([a-zA-Z_][a-zA-Z0-9_]*)"?$',
    cleaned,
  )
  if col_match:
    return col_match.group(1)

  return None

def _split_projection_items(select_clause):
  """
  Split a SELECT projection list by top-level commas outside parentheses.
  """
  if not select_clause or not isinstance(select_clause, str):
    return None

  items = []
  current = []
  depth = 0

  for char in select_clause:
    if char == "(":
      depth += 1
      current.append(char)
    elif char == ")":
      depth -= 1
      if depth < 0:
        return None
      current.append(char)
    elif char == "," and depth == 0:
      part = "".join(current).strip()
      if not part:
        return None
      items.append(part)
      current = []
    else:
      current.append(char)

  if depth != 0:
    return None

  last_part = "".join(current).strip()
  if not last_part:
    return None

  items.append(last_part)
  return items

def _extract_joined_tables(query):
  """
  Extract main FROM table and JOINed tables with optional aliases.
  """
  if not query or not isinstance(query, str):
    return None

  normalized = " ".join(query.strip().split())
  from_match = re.search(
    r"\bfrom\s+(.+?)(?:\bwhere\b|\bgroup\s+by\b|\border\s+by\b|\blimit\b|$)",
    normalized,
    flags=re.IGNORECASE,
  )
  if not from_match:
    return None

  chain = from_match.group(1).strip()
  clauses = re.split(
    r"\s+(?:(?:inner|left|right|full)(?:\s+outer)?\s+)?join\s+",
    chain,
    flags=re.IGNORECASE,
  )

  stop_tokens = {
    "on",
    "using",
    "where",
    "group",
    "order",
    "limit",
    "inner",
    "left",
    "right",
    "full",
    "outer",
    "join",
  }
  tables = []

  for raw_clause in clauses:
    clause = re.split(r"\s+(?:on|using)\b", raw_clause.strip(), maxsplit=1, flags=re.IGNORECASE)[0]
    tokens = clause.strip().split()
    if not tokens:
      return None

    table_raw = tokens[0].strip('"')
    table_name = table_raw.split(".")[-1] if "." in table_raw else table_raw
    if not re.match(r"^[a-zA-Z_][a-zA-Z0-9_]*$", table_name):
      return None

    alias = None
    if len(tokens) >= 3 and tokens[1].lower() == "as":
      cand = tokens[2].strip('"')
      if re.match(r"^[a-zA-Z_][a-zA-Z0-9_]*$", cand) and cand.lower() not in stop_tokens:
        alias = cand
    elif len(tokens) >= 2:
      cand = tokens[1].strip('"')
      if re.match(r"^[a-zA-Z_][a-zA-Z0-9_]*$", cand) and cand.lower() not in stop_tokens:
        alias = cand

    tables.append({"table": table_name, "alias": alias})

  return tables if tables else None

def _resolve_wildcard_tables(query, target=None):
  """
  Resolve real table names for '*' or 'alias.*' using _extract_joined_tables.
  """
  tables = _extract_joined_tables(query)
  if not tables:
    return None

  if target:
    clean_target = target.strip().strip('"').lower()
    for entry in tables:
      alias = (entry.get("alias") or "").lower()
      table_name = (entry.get("table") or "").lower()
      if clean_target == alias or clean_target == table_name:
        return[entry["table"]]
    return None

  return [entry["table"] for entry in tables]

def _expand_join_wildcard_columns(query, connection, target=None):
  """
  Expand wildcard columns ('*' or 'alias.*') across tables in a JOIN query.
  """
  if connection is None:
    return None

  table_names = _resolve_wildcard_tables(query, target=target)
  if not table_names:
    return None

  expanded_columns = []
  for table_name in table_names:
    table_columns = _expand_wildcard_columns(connection, table_name)
    if not table_columns:
      return None
    expanded_columns.extend(table_columns)

  return expanded_columns or None

def _resolve_p_list(query, rows):
  """
  Resolve and validate pandas column names for supported queries.
  """
  if not rows:
    return None

  if not query or not isinstance(query, str):
    return None

  explicit_columns = _extract_column_names(query)
  if explicit_columns and len(explicit_columns) == len(rows[0]):
    return explicit_columns

  connection = db_session.active_connection
  normalized = " ".join(query.strip().split())

  if re.search(r"\bjoin\b", normalized, flags=re.IGNORECASE):
    join_match = re.match(
      r"^select\s+(?:([a-zA-Z_][a-zA-Z0-9_]*)\.)?\*\s+from\b",
      normalized,
      flags=re.IGNORECASE,
    )
    if not join_match:
      return None

    wildcard_target = join_match.group(1)
    columns = _expand_join_wildcard_columns(
      query,
      connection,
      target=wildcard_target,
    )
  else:
    table_name = _extract_table_name(query)
    target_table = table_name or _extract_qualified_wildcard_target(query)
    if not target_table:
      return None
  
    columns = _expand_wildcard_columns(connection, target_table)

  if not columns or len(columns) != len(rows[0]):
    return None

  return columns

def _set_last_query(query, rows):
  """Store or clear the last valid read query state in session memory."""
  if not rows:    
    sql_strings.mem_st["last_query"] = None
    return None

  p_list = _resolve_p_list(query, rows)
  last_query = {
    "sql": query,
    "rows": rows,
    "p_list": p_list,
  }
  sql_strings.mem_st["last_query"] = last_query
  return last_query

def _handle_continue_or_export(last_query, export_fn):
  """
  Continue on Enter or trigger HTML export when the user presses p.
  """
  if not last_query or not last_query.get("rows"):
    input("\nPresione Enter para continuar...\n")
    return

  active_db_label = db_session.get_active_db_label(db_session.active_connection)
  print(sql_strings.printing.format(active_db=active_db_label))
  choice = input(">>> ").strip().lower()
  if choice == "p":
    export_fn(last_query.get("sql"), last_query.get("p_list"))

def register_query_results(query, rows):
  """
  Register query results in session state for optional export.
  """
  return _set_last_query(query, rows)
