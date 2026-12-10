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

  nomrmalized = " ".join(query.strip().lower().split())

  if " join " in f" {nomrmalized} ":
    return None

  match = re.match(
    r"^select\s+\*\s+from\s+([a-zA-Z0-9_.\"]+)(?:\s+(?:where|group\s+by|order\s+by|limit)\b.*)?$",
    nomrmalized,
  )
  if not match:
    return None

  raw_target = match.group(1).strip().rstrip(";")
  if "," in raw_target:
    return None

  table_part = raw_target.split(".")[-1].strip('"')
  return table_part or None

