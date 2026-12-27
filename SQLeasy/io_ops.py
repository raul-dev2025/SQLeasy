# -*- coding: utf-8 -*-
# Copyright (c) 2026 Raúl Vílchez Ruiz <raulmicrosistemas@gmail.com>
# Distributed under the terms of the MIT License.
# See LICENSE file in the project root for full license information.
import os, ast, re, subprocess
from pathlib import Path
import knownQueries as sql_strings
import client_onboarding as singup

def persist_tuples(tuples_data, filepath):
  """
  Recreates the target Python module defining ``val``, writing ``val = ()`` when
  ``tuples_data`` is empty or serializing arbitrary tuple/sequence records.
  """
  target_path = Path(filepath)
  target_path.parent.mkdir(parents=True, exist_ok=True)

  records = list(tuples_data) if tuples_data else []

  with open(target_path, mode="w", encoding="utf-8") as f:
    if not records:
      f.write("val = ()\n")
    else:
      f.write("val = (\n")
      for item in records:
        row_tuple = item if isinstance(item, tuple) else (
          tuple(item) if isinstance(item, list) else (item,)
        )
        formatted_items = ", ".join(repr(value) for value in row_tuple)
        if len(row_tuple) == 1:
          f.write(f"   ({formatted_items},),\n")
        else:
          f.write(f"   ({formatted_items}),\n")
      f.write(")\n")

  print(f"Integridad consolidada: Archivo recreado en {target_path} con" 
        f" {len(records)} registros."
  )

def _extract_val_items(content: str):
  """
  Extracts items assigned to `val` using AST when possible, falling back to
  non-empty stripped lines if the file content is not a literal sequence assignment.
  """
  try:
    tree = ast.parse(content)
    for node in tree.body:
      if isinstance(node, ast.Assign):
        for target in node.targets:
          if isinstance(target, ast.Name) and target.id == "val":
            value = ast.literal_eval(node.value)
            if isinstance(value, (list, tuple)):
              return list(value)
            return [value]
  except (SyntaxError,  ValueError):
    pass

  return [line.strip() for line in content.splitlines() if line.strip()]

def clear_residual_tuples(filepath):
  """
  Checks `filepath` for residual `val` data, previews up to the first three
  entries plus any remaining count, asks for confirmation, and resets to
  `val = ()` via `persist_tuples` if confirmed.
  """
  CONFIRM_PATTERN = re.compile(r"^(s|sí|si|y|yes)$", re.IGNORECASE)
  target_path = Path(filepath)

  if not target_path.exists():
    persist_tuples((), target_path)
    return True

  content = target_path.read_text(encoding="utf-8")
  normalized = content.strip()

  if not normalized or normalized == "val = ()":
    return True

  items = _extract_val_items(content)
  if not items:
    return True

  print(f"\nContenido residual detectado en {target_path}:")
  for item in items[:3]:
    print(f"  - {item}")

  remaining = len(items) - 3
  if remaining > 0:
    print(f"... y {remaining} elementos más en la lista.")

  confirm = input("¿Desea limpiar el contenido [s/N]?").strip().lower()
  if CONFIRM_PATTERN.fullmatch(confirm):
    persist_tuples((), target_path)
    return True

  print("Limpieza cancelada: se conserva el contenido actual.")
  return False

def write_onboarding_template(filepath ,template_dict=None):
  target_path = Path(filepath)
  header = sql_strings.onboarding.strip()

  if template_dict is None:
    entries = "\n".join(f'   "{key}": "",' for key in singup.ONBOARDING_TEMPLATE_KEYS)
    dict_block = f"val = {{\n{entries}\n}}"
  else:
    entries = "\n".join(
      f'   "{key}": {repr(template_dict.get(key, ""))},'
      for key in singup.ONBOARDING_TEMPLATE_KEYS
    )
    dict_block = f"val = {{\n{entries}\n}}"
  
  content = f"{header}\n{dict_block}\n" if header else f"{dict_block}\n"
  target_path.write_text(content, encoding="utf-8")
  return target_path

def open_in_editor(filepath):
  target_path = Path(filepath)
  editor = os.environ.get("EDITOR") or "vi"
  result = subprocess.run([editor, str(target_path)], check=False)
  return result.returncode

def read_onboarding_dict(filepath):
  target_path = Path(filepath)
  content = target_path.read_text(encoding="utf-8")

  tree = ast.parse(content, filename=str(target_path))
  for node in tree.body:
    if isinstance(node, ast.Assign):
      for target in node.targets:
        if isinstance(target, ast.Name) and target.id == "val":
          value = ast.literal_eval(node.value)
          if not isinstance(value, dict):
            raise ValueError(
              f"Expected 'val' to be a dict in {target_path}, got"
              f" {type(value).__name__}."
            )
          return value

  raise ValueError(f"Assignment to 'val' not found in {target_path}.")

def write_offboarding_template(filepath, name, buf=None):
  """
  Escribe la plantilla editable de baja con el encabezado y las observaciones previas.
  """
  target_path = Path(filepath)
  target_path.parent.mkdir(parents=True, exist_ok=True)

  client_label = name.strip() if isinstance(name, str) and name.strip() else "cliente"
  reason_msg = sql_strings.reason.format(client=client_label).strip()
  note_lines = [line.strip() for line in sql_strings.notes.format(client=client_label).splitlines() if line.strip()]
  note_msg = "\n#    ".join(note_lines)
  header = f"# {reason_msg}\n# {note_msg}"

  obs_items = []
  if buf:
    for item in buf:
      if item is None:
        continue
      text = str(item).strip()
      if text:
        obs_items.append(text)

  initial_obs = "\n".join(obs_items)
  dict_block = (
    "val = {\n"
    '   "Motivo": "",\n'
    f'   "Observaciones": {repr(initial_obs)}, \n'
    "}"
  )
  content = f"{header}\n{dict_block}\n"
  target_path.write_text(content, encoding="utf-8")
  return target_path

def read_offboarding_template(filepath):
  """
  Read a UTF-8 template file, extract the literal dictionary assigned to `val` via AST, and return normalized `{"motivo": ..., "observaciones": ...}` entries. Raises ValueError if `val` has invalid syntax or structure, is not a dict, or leaves `motivo` empty.
  """
  target_path = Path(filepath)
  content = target_path.read_text(encoding="utf-8")

  try:
    tree = ast.parse(content, filename=str(target_path))
    value = None; found = False
    for node in tree.body:
      if isinstance(node, ast.Assign):
        for target in node.targets:
          if isinstance(target, ast.Name) and target.id == "val":
            value = ast.literal_eval(node.value)
            found = True
      if found:
        break

  except (SyntaxError,  ValueError) as err:
    raise ValueError(f"Estructura 'val' inválida en {target_path}.") from err

  if not found or not isinstance(value, dict):
    raise ValueError(f"Se esperaba dict en {target_path}.")

  raw_reason = value.get("Motivo", value.get("motivo", ""))
  raw_notes = value.get("Observaciones", value.get("observaciones", ""))

  motivo = "" if raw_reason is None else str(raw_reason).strip()
  observaciones = "" if raw_notes is None else str(raw_notes).strip()

  if not motivo:
    raise ValueError(f"El campo 'Motivo' no puede estar vacio en {target_path}.")

  return {
    "motivo": motivo,
    "observaciones": observaciones,
  }

